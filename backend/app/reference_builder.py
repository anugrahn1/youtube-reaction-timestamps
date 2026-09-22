from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yt_dlp

from app.references import (
    search_album,
    download_reference,
    sanitize_filename,
)


REFERENCE_DIR = (
    Path(__file__).resolve().parents[1]
    / "audio-test"
    / "references"
)

MAX_RETRIES = 5
MAX_WORKERS = 8


def build_reference(
    track_name: str,
    youtube_url: str,
) -> Path:
    safe_track_name = sanitize_filename(
        track_name
    )

    reference_path = (
        REFERENCE_DIR
        / f"{safe_track_name}.wav"
    )

    if reference_path.exists():
        return reference_path

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return download_reference(
                track_name,
                youtube_url,
            )

        except yt_dlp.utils.DownloadError as error:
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
        futures = [
            executor.submit(
                build_reference,
                track_name,
                youtube_url,
            )
            for track_name, youtube_url
            in album_tracks
        ]

        references = []

        for index, (
            track_name,
            future,
        ) in enumerate(
            zip(album_tracks, futures),
            start=1,
        ):
            reference_path = future.result()

            print(
                f"[{index}/{total}] "
                f"{track_name}: "
                f"{reference_path.name}"
            )

            references.append(reference_path)

    return references
