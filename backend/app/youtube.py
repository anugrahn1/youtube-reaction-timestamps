import yt_dlp
from urllib.parse import urlparse, parse_qs

def extract_video_id(url: str) -> str:
    parsed = urlparse(url)

    if parsed.hostname in {"www.youtube.com", "youtube.com"}:
        query = parse_qs(parsed.query)

        if "v" not in query:
            raise ValueError("YouTube URL does not contain a video ID")

        return query["v"][0]

    if parsed.hostname == "youtu.be":
        video_id = parsed.path.lstrip("/")

        if not video_id:
            raise ValueError("YouTube URL does not contain a video ID")

        return video_id

    raise ValueError("Invalid YouTube URL")


def get_video_metadata(video_id: str) -> dict:
    url = f"https://www.youtube.com/watch?v={video_id}"

    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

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
