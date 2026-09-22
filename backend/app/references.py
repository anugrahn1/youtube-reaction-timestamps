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


def search_album(
    artist: str,
    album: str,
    tracklist: list[str],
) -> dict[str, str]:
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

    album_entries = []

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

        album_entries.append(
            {
                "id": video_id,
                "title": title,
            }
        )

    print(
        f"Found {len(album_entries)} album tracks"
    )

    if not album_entries:
        raise ValueError(
            f"Could not extract tracks from "
            f"{artist} - {album}"
        )

    normalized_tracklist = {
        normalize_text(track): track
        for track in tracklist
    }

    matched = {}

    for entry in album_entries:
        normalized_title = normalize_text(
            entry["title"]
        )

        if normalized_title in normalized_tracklist:
            track_name = normalized_tracklist[
                normalized_title
            ]

            matched[track_name] = (
                f"https://www.youtube.com/watch?v="
                f"{entry['id']}"
            )

    print(
        f"Matched "
        f"{len(matched)}/{len(tracklist)} "
        f"tracks"
    )

    if not matched:
        raise ValueError(
            f"Could not match any tracks from "
            f"{artist} - {album}"
        )

    print()
    print("Matched tracks:")

    for track_name in tracklist:
        if track_name in matched:
            print(
                f"  {track_name} -> "
                f"{matched[track_name]}"
            )

    return matched


def download_reference(
    track_name: str,
    youtube_url: str,
) -> Path:
    REFERENCE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        REFERENCE_DIR
        / f"{track_name}.%(ext)s"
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
        / f"{track_name}.{info['ext']}"
    )

    wav_path = (
        REFERENCE_DIR
        / f"{track_name}.wav"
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
