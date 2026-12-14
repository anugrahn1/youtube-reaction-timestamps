from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yt_dlp

from app.references import (
    download_reference,
    reference_path,
)
from app.youtube import requires_age_confirmation


MAX_RETRIES = 5
MAX_WORKERS = 8


def build_reference(
    track_name: str,
    youtube_url: str,
) -> Path:
    cached_path = reference_path(track_name, youtube_url)
    if cached_path.exists():
        return cached_path

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return download_reference(
                track_name,
                youtube_url,
            )

        except yt_dlp.utils.DownloadError as error:
            if requires_age_confirmation(error):
                raise
            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    f"Failed to download "
                    f"{track_name} after "
                    f"{MAX_RETRIES} attempts."
                ) from error

    raise RuntimeError(
        f"Failed to build reference "
        f"for {track_name}"
    )


def build_references(
    album_tracks: list[tuple[str, str]],
) -> list[Path]:
    print()
    print(
        f"Downloading "
        f"{len(album_tracks)} references..."
    )

    total = len(album_tracks)

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS,
    ) as executor:
        futures = {
            track: executor.submit(build_reference, *track)
            for track in dict.fromkeys(album_tracks)
        }

        references = []

        for index, track in enumerate(album_tracks, start=1):
            track_name, _ = track
            reference_path = futures[track].result()

            print(
                f"[{index}/{total}] "
                f"{track_name}: "
                f"{reference_path.name}"
            )

            references.append(reference_path)

    return references
