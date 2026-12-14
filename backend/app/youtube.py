import re
from urllib.parse import parse_qs, urlparse

import yt_dlp

from app.runtime import youtube_options


def requires_age_confirmation(error: Exception) -> bool:
    message = str(error).casefold()
    return "confirm your age" in message or "verify your age" in message or "age-restricted" in message


def extract_video_id(url: str) -> str:
    parsed = urlparse(url)
    video_id = ""
    if parsed.hostname in {"www.youtube.com", "youtube.com", "m.youtube.com"}:
        video_id = parse_qs(parsed.query).get("v", [""])[0]
    elif parsed.hostname == "youtu.be":
        video_id = parsed.path.lstrip("/")

    if parsed.scheme not in {"http", "https"} or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Enter a valid YouTube video URL.")
    return video_id


def get_video_metadata(video_id: str) -> dict:
    url = f"https://www.youtube.com/watch?v={video_id}"

    options = {**youtube_options(), "skip_download": True}

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(
            url,
            download=False,
        )

    return {
        "title": info.get("title"),
        "description": info.get("description"),
        "uploader": info.get("uploader"),
    }
