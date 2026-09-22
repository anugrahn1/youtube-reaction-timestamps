from pathlib import Path

import yt_dlp


AUDIO_DIR = (
    Path(__file__).resolve().parents[1]
    / "audio"
)


def download_audio(video_id: str) -> Path:
    AUDIO_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = (
        AUDIO_DIR
        / f"{video_id}.%(ext)s"
    )

    options = {
        "format": "140",
        "cookiesfrombrowser": ("chrome",),
        "outtmpl": str(output_path),
        "quiet": True,
        "no_warnings": True,
    }

    url = (
        f"https://www.youtube.com/watch?v={video_id}"
    )

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(
            url,
            download=True,
        )

    return AUDIO_DIR / f"{video_id}.{info['ext']}"
