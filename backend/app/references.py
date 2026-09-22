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


class QuietLogger:
    def debug(self, message):
        pass

    def warning(self, message):
        pass

    def error(self, message):
        pass


def normalize_text(text: str) -> str:
    text = text.lower()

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


def search_reference(
    artist: str,
    album: str,
    track_name: str,
) -> str:
    query = f"{artist} {album} {track_name}"

    search_url = (
        "https://music.youtube.com/search"
        f"?q={quote_plus(query)}"
        "#songs"
    )

    options = {
        "quiet": True,
        "no_warnings": True,
        "logger": QuietLogger(),
        "extract_flat": True,
        "cookiesfrombrowser": ("chrome",),
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        results = ydl.extract_info(
            search_url,
            download=False,
        )

    entries = results.get("entries", [])

    if not entries:
        raise ValueError(
            f"No YouTube Music results found for {query}"
        )

    normalized_track = normalize_text(
        track_name
    )
    normalized_artist = normalize_text(
        artist
    )
    normalized_album = normalize_text(
        album
    )

    bad_words = {
        "remix",
        "live",
        "cover",
        "instrumental",
        "sped up",
        "slowed",
        "nightcore",
        "karaoke",
        "reaction",
        "transition",
        "mix",
        "mashup",
        "edit",
        "type beat",
        "sample",
        "free",
    }

    scored = []

    for entry in entries:
        title = entry.get("title", "")
        normalized_title = normalize_text(
            title
        )

        score = 0

        # Exact track title.
        if normalized_title == normalized_track:
            score += 150
        elif normalized_track in normalized_title:
            score += 100

        # Artist appears in the title.
        if normalized_artist in normalized_title:
            score += 20

        # Album appears in the title.
        if normalized_album in normalized_title:
            score += 10

        # Penalize alternate versions and
        # unreliable reference sources.
        for word in bad_words:
            if word in normalized_title:
                if word in normalized_track:
                    continue

                score -= 100

        # Penalize numbered versions such as
        # "Boom Bap 2" when searching for "Boom Bap".
        if re.search(
            rf"\b{re.escape(normalized_track)}\s+\d+\b",
            normalized_title,
        ):
            score -= 80

        scored.append(
            {
                "score": score,
                "title": title,
                "url": entry.get("url"),
            }
        )

    scored.sort(
        key=lambda entry: entry["score"],
        reverse=True,
    )

    best = scored[0]

    if best["score"] < 100:
        raise ValueError(
            f"Could not confidently identify "
            f"{artist} - {track_name}. "
            f"Best result: {best['title']}"
        )

    print(
        f"Selected reference: "
        f"{best['title']} "
        f"(score={best['score']})"
    )

    return best["url"]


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
        "logger": QuietLogger(),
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
