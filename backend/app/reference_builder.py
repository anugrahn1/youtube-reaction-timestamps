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

    print(f"Found {len(tracks)} tracks.")
    print()

    references = []

    for index, track_name in enumerate(
        tracks,
        start=1,
    ):
        print(
            f"[{index}/{len(tracks)}] "
            f"{track_name}"
        )

        reference_path = (
            REFERENCE_DIR
            / f"{track_name}.wav"
        )

        if reference_path.exists():
            print(
                f"Reference already exists: "
                f"{reference_path}"
            )
            print()

            references.append(
                reference_path
            )

            continue

        youtube_url = search_reference(
            artist,
            album,
            track_name,
        )

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                reference_path = download_reference(
                    track_name,
                    youtube_url,
                )

                references.append(
                    reference_path
                )

                print(
                    f"Saved reference: "
                    f"{reference_path}"
                )
                print()

                break

            except yt_dlp.utils.DownloadError as error:
                print(
                    f"Download failed "
                    f"(attempt {attempt}/{MAX_RETRIES})."
                )
                print(error)

                if attempt == MAX_RETRIES:
                    raise RuntimeError(
                        f"Failed to download "
                        f"{track_name} after "
                        f"{MAX_RETRIES} attempts."
                    ) from error

                print("Retrying...")
                print()

    return references
