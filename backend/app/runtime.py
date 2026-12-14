from io import StringIO
import os
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]


def get_data_dir() -> Path:
    path = Path(os.environ.get("REACTION_TIMESTAMPS_DATA") or BACKEND_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_work_dir(name: str) -> Path:
    if os.environ.get("REACTION_TIMESTAMPS_DATA"):
        return get_data_dir() / name
    return BACKEND_DIR / "audio-test" / name


def get_media_tool(name: str) -> str:
    resources = os.environ.get("REACTION_TIMESTAMPS_RESOURCES")
    return str(Path(resources) / "bin" / name) if resources else name


def youtube_options() -> dict:
    options = {"quiet": True, "no_warnings": True, "noplaylist": True}
    if node := os.environ.get("REACTION_TIMESTAMPS_NODE"):
        options["js_runtimes"] = {"node": {"path": node}}
    if resources := os.environ.get("REACTION_TIMESTAMPS_RESOURCES"):
        options["ffmpeg_location"] = str(Path(resources) / "bin")
    if cookie_path := os.environ.get("YOUTUBE_COOKIES_FILE"):
        try:
            cookies = Path(cookie_path).expanduser().read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as error:
            raise ValueError("Could not read the YouTube cookies file. Check YOUTUBE_COOKIES_FILE.") from error
        if cookies.partition("\n")[0] not in ("# Netscape HTTP Cookie File", "# HTTP Cookie File"):
            raise ValueError("The YouTube cookies file must use Netscape cookie format.")
        # yt-dlp saves cookies after each request. Keep those writes off the source file.
        options["cookiefile"] = StringIO(cookies)
    elif browser := os.environ.get("YOUTUBE_COOKIES_BROWSER"):
        options["cookiesfrombrowser"] = (browser, os.environ.get("YOUTUBE_COOKIES_PROFILE") or None)
    return options
