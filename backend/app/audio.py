from pathlib import Path

import yt_dlp

from app.runtime import get_data_dir, youtube_options


AUDIO_DIR = get_data_dir() / "audio"


def download_audio(video_id: str, directory: Path = AUDIO_DIR) -> Path:
    directory.mkdir(parents=True, exist_ok=True)

    options = {
        **youtube_options(),
        "format": "140/bestaudio",
        "outtmpl": str(directory / f"{video_id}.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
    }

    url = f"https://www.youtube.com/watch?v={video_id}"
    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(url, download=True)

    return directory / f"{video_id}.{info['ext']}"
