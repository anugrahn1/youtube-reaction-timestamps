import re
from urllib.parse import parse_qs, urlparse

from yt_dlp.utils import DownloadError

from app.llm import find_album_metadata
from app.references import album_title_matches, get_album_tracks, search_album


YOUTUBE_LINK = re.compile(r"""https://(?:music\.|www\.)?youtube\.com/[^\s<>"')\]]+""", re.I)
ALBUM_MARKER = re.compile(r"\b(?:(?:full|first)\s+)?album\s+(?:reaction|review|first\s+listen)\b", re.I)


def _linked_album(description: str) -> str | None:
    albums = set()
    for link in YOUTUBE_LINK.findall(description):
        parsed = urlparse(link.rstrip(".,;!?"))
        if re.fullmatch(r"/browse/MPREb_[A-Za-z0-9_-]+", parsed.path):
            albums.add(f"https://music.youtube.com{parsed.path}")
        elif parsed.path == "/playlist":
            playlist_id = parse_qs(parsed.query).get("list", [""])[0]
            if re.fullmatch(r"OLAK5uy_[A-Za-z0-9_-]+", playlist_id):
                albums.add(f"https://music.youtube.com/playlist?list={playlist_id}")

    return next(iter(albums)) if len(albums) == 1 else None


def _title_album(title: str) -> tuple[str, str] | None:
    marker = ALBUM_MARKER.search(title)
    if marker is None:
        return None

    separators = " \t-|:()[]–—"
    subject = title[:marker.start()].strip(separators) or title[marker.end():].strip(separators)
    parts = re.split(r"\s+[-–—]\s+", subject)
    if len(parts) != 2:
        return None

    artist, album = (part.strip(' "“”') for part in parts)
    return (artist, album) if artist and album else None


def suggest_album(title: str, description: str) -> tuple[str, str, list[tuple[str, str]]]:
    hint = _title_album(title)
    if linked := _linked_album(description):
        try:
            artist, album, tracks = get_album_tracks(linked)
            if hint is None or album_title_matches(album, hint[1]):
                if hint and artist == "Unknown":
                    artist = hint[0]
                print("Identified the album from a link in the video description.")
                return artist, album.removeprefix("Album - "), tracks
        except (DownloadError, ValueError) as error:
            print(f"Linked album lookup failed: {error}")

    if hint:
        artist, album = hint
        try:
            tracks = search_album(artist, album, verify=True)
            print("Verified the artist and album from the video title.")
            return artist, album, tracks
        except (DownloadError, ValueError) as error:
            print(f"Could not verify the album from the video title: {error}")

    metadata = find_album_metadata(title, description)
    if metadata is None:
        return "Unknown", "Unknown", []

    artist, album = metadata.artist, metadata.album
    if any(name.strip().casefold() in ("", "unknown") for name in (artist, album)):
        return artist, album, []

    try:
        return artist, album, search_album(artist, album)
    except (DownloadError, ValueError) as error:
        print(f"Automatic album lookup failed: {error}")
        return artist, album, []
