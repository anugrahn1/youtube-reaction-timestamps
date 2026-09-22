from pathlib import Path

from app.audio import download_audio
from app.database import build_database
from app.fingerprinting import find_track_timestamps
from app.llm import find_album_metadata
from app.music import get_tracklist
from app.reference_builder import build_references
from app.youtube import extract_video_id, get_video_metadata


def generate_timestamps(
    youtube_url: str,
) -> dict:
    # --------------------------------------------------
    # 1. Identify the YouTube video
    # --------------------------------------------------

    video_id = extract_video_id(
        youtube_url
    )

    print(
        f"Video ID: {video_id}"
    )

    # --------------------------------------------------
    # 2. Get video metadata
    # --------------------------------------------------

    metadata = get_video_metadata(
        video_id
    )

    title = metadata["title"] or ""
    description = (
        metadata["description"] or ""
    )

    print(
        f"Video: {title}"
    )

    # --------------------------------------------------
    # 3. Identify the album
    # --------------------------------------------------

    album_metadata = find_album_metadata(
        title,
        description,
    )

    artist = album_metadata.artist
    album = album_metadata.album

    print(
        f"Album: {artist} - {album}"
    )

    # --------------------------------------------------
    # 4. Get the official tracklist
    # --------------------------------------------------

    tracklist = get_tracklist(
        artist,
        album,
    )

    print(
        f"Tracklist: {len(tracklist)} tracks"
    )

    # --------------------------------------------------
    # 5. Download reaction audio
    # --------------------------------------------------

    audio_path = download_audio(
        video_id
    )

    # --------------------------------------------------
    # 6. Build reference recordings
    # --------------------------------------------------

    build_references(
        artist,
        album,
    )

    # --------------------------------------------------
    # 7. Build fingerprint database
    # --------------------------------------------------

    build_database()

    # --------------------------------------------------
    # 8. Find track occurrences
    # --------------------------------------------------

    detected_tracks = find_track_timestamps(
        audio_path
    )

    # --------------------------------------------------
    # 9. Keep only tracks from the official
    #    album tracklist
    # --------------------------------------------------

    timestamps = []

    for track_number, track_name in enumerate(
        tracklist,
        start=1,
    ):
        if track_name not in detected_tracks:
            continue

        timestamps.append(
            {
                "track_number": track_number,
                "track": track_name,
                "timestamp": detected_tracks[
                    track_name
                ],
            }
        )

    return {
        "video_id": video_id,
        "artist": artist,
        "album": album,
        "timestamps": timestamps,
    }
