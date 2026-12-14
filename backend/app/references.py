from pathlib import Path
import re
import subprocess
from unicodedata import normalize
from urllib.parse import quote_plus, urlparse

import yt_dlp

from app.runtime import get_media_tool, get_work_dir, youtube_options
from app.youtube import extract_video_id


REFERENCE_DIR = get_work_dir("references")


def normalize_text(text: str) -> str:
    text = text.lower()

    # Remove featured artist information.
    text = re.sub(
        r"\s*\(feat\..*?\)",
        "",
        text,
    )

    text = re.sub(
        r"\s*\[feat\..*?\]",
        "",
        text,
    )

    # Remove punctuation.
    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text,
    )

    # Collapse whitespace.
    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


def sanitize_filename(
    track_name: str,
) -> str:
    return re.sub(
        r'[\\/:*?"<>|]',
        " - ",
        track_name,
    ).strip()


def _load_album(album_url: str) -> dict:
    parsed = urlparse(album_url)
    if (
        parsed.scheme != "https"
        or parsed.netloc != "music.youtube.com"
        or not (parsed.path == "/playlist" or parsed.path.startswith("/browse/MPREb_"))
    ):
        raise ValueError("Enter a YouTube Music album or playlist URL.")

    options = {**youtube_options(), "extract_flat": "in_playlist", "noplaylist": False}
    with yt_dlp.YoutubeDL(options) as ydl:
        return ydl.extract_info(album_url, download=False)


def _album_tracklist(album: dict) -> list[tuple[str, str]]:
    tracks = [
        (entry["title"], f"https://www.youtube.com/watch?v={entry['id']}")
        for entry in (album.get("entries") or [])
        if entry and entry.get("id") and entry.get("title")
    ]
    if not tracks:
        raise ValueError("No tracks were found in that YouTube Music album.")
    return tracks


def get_album_tracks(album_url: str) -> tuple[str, str, list[tuple[str, str]]]:
    album = _load_album(album_url)
    return album.get("uploader") or "Unknown", album.get("title") or "Unknown", _album_tracklist(album)


def _catalog_key(name: str) -> str:
    return re.sub(r"[\W_]+", " ", normalize("NFKC", name).casefold()).strip()


def album_title_matches(catalog_title: str, expected_title: str) -> bool:
    expected = _catalog_key(expected_title)
    return bool(expected) and expected in (
        _catalog_key(catalog_title), _catalog_key(catalog_title.removeprefix("Album - ")),
    )


def _album_artist_matches(album: dict, expected_artist: str) -> bool:
    expected = _catalog_key(expected_artist)
    if not expected:
        return False

    owner = album.get("artist") or album.get("uploader") or album.get("channel") or ""
    if _catalog_key(owner.removesuffix(" - Topic")) == expected:
        return True

    # YouTube's generated album playlists often give the artist on each track only.
    track_artists = []
    for entry in (album.get("entries") or []):
        if entry and (artist := entry.get("artist") or entry.get("uploader") or entry.get("channel")):
            track_artists.append(_catalog_key(artist.removesuffix(" - Topic")))
    matches = track_artists.count(expected)
    return matches >= 2 and matches * 2 > len(track_artists)


def search_album(
    artist: str,
    album: str,
    *,
    verify: bool = False,
) -> list[tuple[str, str]]:
    query = f"{artist} {album}"

    search_url = (
        "https://music.youtube.com/search"
        f"?q={quote_plus(query)}"
        "#albums"
    )

    search_options = {**youtube_options(), "extract_flat": True}

    print(
        f"Searching YouTube Music for: {query}"
    )

    with yt_dlp.YoutubeDL(search_options) as ydl:
        results = ydl.extract_info(
            search_url,
            download=False,
        )

    entries = results.get("entries") or []

    print(
        f"Found {len(entries)} album candidates"
    )

    if not entries:
        raise ValueError(
            f"No YouTube Music album results "
            f"found for {query}"
        )

    album_id = None

    for entry in entries:
        candidate_id = entry and entry.get("id")

        if candidate_id and candidate_id.startswith(
            "MPREb_"
        ):
            album_id = candidate_id
            break

    if not album_id:
        raise ValueError(
            f"Could not find a YouTube Music "
            f"album for {artist} - {album}"
        )

    album_url = (
        f"https://music.youtube.com/browse/"
        f"{album_id}"
    )

    print(
        f"Selected album: {album_id}"
    )

    release = _load_album(album_url)
    if verify and not (
        album_title_matches(release.get("title") or "", album) and _album_artist_matches(release, artist)
    ):
        raise ValueError("The catalog result did not match the artist and album in the video title.")

    album_tracks = _album_tracklist(release)

    # Remove duplicate normalized titles while
    # preserving the album's original order.
    seen = set()
    tracks = []

    for title, youtube_url in album_tracks:
        normalized_title = normalize_text(title)

        if normalized_title in seen:
            continue

        seen.add(normalized_title)

        tracks.append(
            (
                title,
                youtube_url,
            )
        )

    return tracks


def reference_path(track_name: str, youtube_url: str) -> Path:
    video_id = extract_video_id(youtube_url)
    return REFERENCE_DIR / video_id / f"{sanitize_filename(track_name)}.wav"


def download_reference(
    track_name: str,
    youtube_url: str,
) -> Path:
    reference_dir = reference_path(track_name, youtube_url).parent
    reference_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    safe_track_name = sanitize_filename(
        track_name
    )

    output_path = (
        reference_dir
        / f"{safe_track_name}.%(ext)s"
    )

    options = {
        **youtube_options(),
        "format": "140/bestaudio",
        "outtmpl": str(output_path),
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(
            youtube_url,
            download=True,
        )

    downloaded_path = (
        reference_dir
        / f"{safe_track_name}.{info['ext']}"
    )

    wav_path = (
        reference_dir
        / f"{safe_track_name}.wav"
    )

    temporary_wav = wav_path.with_suffix(".tmp.wav")
    subprocess.run(
        [
            get_media_tool("ffmpeg"),
            "-y",
            "-i",
            str(downloaded_path),
            "-ac",
            "1",
            "-ar",
            "16000",
            str(temporary_wav),
        ],
        check=True,
        capture_output=True,
    )

    temporary_wav.replace(wav_path)
    downloaded_path.unlink()

    return wav_path
