from pathlib import Path
import subprocess

import yt_dlp


REFERENCE_DIR = (
    Path(__file__).resolve().parents[1]
    / "audio-test"
    / "references"
)


def download_reference(
    track_name: str,
    youtube_url: str,
) -> Path:
    REFERENCE_DIR.mkdir(parents=True, exist_ok=True)

    output_path = REFERENCE_DIR / f"{track_name}.%(ext)s"

    options = {
        "format": "bestaudio/best",
        "outtmpl": str(output_path),
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(
            youtube_url,
            download=True,
        )

    downloaded_path = REFERENCE_DIR / f"{track_name}.{info['ext']}"
    wav_path = REFERENCE_DIR / f"{track_name}.wav"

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

def search_reference(
    artist: str,
    track_name: str,
) -> str:
    query = f"{artist} {track_name}"

    options = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        results = ydl.extract_info(
            f"ytsearch5:{query}",
            download=False,
        )

    entries = results.get("entries", [])

    if not entries:
        raise ValueError(
            f"No YouTube results found for {query}"
        )

    return entries[0]["url"]
