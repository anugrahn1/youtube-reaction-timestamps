from pathlib import Path

import yt_dlp

from app.runtime import get_data_dir, youtube_options


AUDIO_DIR = get_data_dir() / "audio"


def download_audio(video_id: str, directory: Path = AUDIO_DIR) -> Path:
    url = f"https://www.youtube.com/watch?v={video_id}"
    return download_audio_file(url, directory, video_id)


def download_audio_file(url: str, directory: Path, filename: str) -> Path:
    directory.mkdir(parents=True, exist_ok=True)

    options = {
        **youtube_options(),
        "format": "140/bestaudio",
        "outtmpl": str(directory / f"{filename}.%(ext)s"),
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)

    return directory / f"{filename}.{info['ext']}"
