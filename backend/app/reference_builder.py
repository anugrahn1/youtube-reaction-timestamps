from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yt_dlp

from app.references import download_reference, reference_path
from app.youtube import requires_age_confirmation


MAX_RETRIES = 5
MAX_WORKERS = 8


def build_reference(track_name: str, youtube_url: str) -> Path:
    cached_path = reference_path(track_name, youtube_url)
    if cached_path.exists():
        return cached_path

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return download_reference(track_name, youtube_url)
        except yt_dlp.utils.DownloadError as error:
            if requires_age_confirmation(error):
                raise
            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    f"Failed to download {track_name} after {MAX_RETRIES} attempts."
                ) from error

    raise RuntimeError(f"Failed to build reference for {track_name}")


def build_references(album_tracks: list[tuple[str, str]]) -> list[Path]:
    total = len(album_tracks)
    print(f"Preparing {total} references...")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            track: executor.submit(build_reference, *track)
            for track in dict.fromkeys(album_tracks)
        }

        references = []

        for index, track in enumerate(album_tracks, start=1):
            path = futures[track].result()
            print(f"[{index}/{total}] {track[0]}: {path.name}")
            references.append(path)

        return references
