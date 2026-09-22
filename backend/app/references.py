from pathlib import Path
import re
import subprocess
from urllib.parse import quote_plus

import yt_dlp


REFERENCE_DIR = (
    Path(__file__).resolve().parents[1]
    / "audio-test"
    / "references"
)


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


def get_album_tracks(
    album_url: str,
) -> list[tuple[str, str]]:
    command = [
        "yt-dlp",
        "--flat-playlist",
        "--print",
        "%(id)s\t%(title)s",
        "--cookies-from-browser",
        "chrome",
        album_url,
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )

    album_tracks = []

    for line in result.stdout.splitlines():
        line = line.strip()

        if not line:
            continue

        parts = line.split("\t", maxsplit=1)

        if len(parts) != 2:
            continue

        video_id, title = parts

        album_tracks.append(
            (
                title,
                f"https://www.youtube.com/watch?v={video_id}",
            )
        )

    if not album_tracks:
        raise ValueError(
            f"Could not extract tracks from {album_url}"
        )

    return album_tracks

def search_album(
    artist: str,
    album: str,
) -> list[tuple[str, str]]:
    query = f"{artist} {album}"

    search_url = (
        "https://music.youtube.com/search"
        f"?q={quote_plus(query)}"
        "#albums"
    )

    search_options = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
        "cookiesfrombrowser": ("chrome",),
    }

    print(
        f"Searching YouTube Music for: {query}"
    )

    with yt_dlp.YoutubeDL(search_options) as ydl:
        results = ydl.extract_info(
            search_url,
            download=False,
        )

    entries = results.get("entries", [])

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
        candidate_id = entry.get("id")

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

    print(
        "Extracting album tracks..."
    )

    command = [
        "yt-dlp",
        "--flat-playlist",
        "--print",
        "%(id)s\t%(title)s",
        "--cookies-from-browser",
        "chrome",
        album_url,
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )

    album_tracks = []

    for line in result.stdout.splitlines():
        line = line.strip()

        if not line:
            continue

        parts = line.split(
            "\t",
            maxsplit=1,
        )

        if len(parts) != 2:
            continue

        video_id, title = parts

        album_tracks.append(
            (
                title,
                f"https://www.youtube.com/watch?v="
                f"{video_id}",
            )
        )

    print(
        f"Found {len(album_tracks)} album tracks"
    )

    if not album_tracks:
        raise ValueError(
            f"Could not extract tracks from "
            f"{artist} - {album}"
        )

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


def download_reference(
    track_name: str,
    youtube_url: str,
) -> Path:
    REFERENCE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    safe_track_name = sanitize_filename(
        track_name
    )

    output_path = (
        REFERENCE_DIR
        / f"{safe_track_name}.%(ext)s"
    )

    options = {
        "format": "140",
        "cookiesfrombrowser": ("chrome",),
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
        REFERENCE_DIR
        / f"{safe_track_name}.{info['ext']}"
    )

    wav_path = (
        REFERENCE_DIR
        / f"{safe_track_name}.wav"
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(downloaded_path),
            "-ac",
            "1",
            "-ar",
            "16000",
            str(wav_path),
        ],
        check=True,
        capture_output=True,
    )

    downloaded_path.unlink()

    return wav_path
