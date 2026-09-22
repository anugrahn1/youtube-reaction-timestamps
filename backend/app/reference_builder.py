from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yt_dlp

from app.music import get_tracklist
from app.references import (
    search_reference,
    download_reference,
)


REFERENCE_DIR = (
    Path(__file__).resolve().parents[1]
    / "audio-test"
    / "references"
)

MAX_RETRIES = 5
MAX_WORKERS = 8


def build_reference(
    artist: str,
    album: str,
    track_name: str,
) -> Path:
    reference_path = (
        REFERENCE_DIR / f"{track_name}.wav"
    )

    if reference_path.exists():
        return reference_path

    youtube_url = search_reference(
        artist,
        album,
        track_name,
    )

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
    artist: str,
    album: str,
) -> list[Path]:
    print(
        f"Finding tracklist for "
        f"{artist} - {album}..."
    )

    tracks = get_tracklist(
        artist,
        album,
    )

    print(
        f"Found {len(tracks)} tracks.\n"
    )

    total = len(tracks)

    with ThreadPoolExecutor(
        max_workers=MAX_WORKERS,
    ) as executor:
        futures = [
            executor.submit(
                build_reference,
                artist,
                album,
                track_name,
            )
            for track_name in tracks
        ]

        references = []

        for index, (track_name, future) in enumerate(
            zip(tracks, futures),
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
