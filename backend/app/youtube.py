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


