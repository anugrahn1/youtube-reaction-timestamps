from app.audio import download_audio
from app.database import build_database
from app.fingerprinting import find_track_timestamps
from app.llm import find_album_metadata
from app.references import (
    get_album_tracks,
    normalize_text,
    search_album,
)
from app.reference_builder import build_references
from app.youtube import extract_video_id, get_video_metadata


def get_thumbnail_url(youtube_url: str) -> str:
    video_id = youtube_url.split("v=")[1].split("&")[0]
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"


def is_unknown(value: str | None) -> bool:
    if not value:
        return True

    return value.strip().lower() == "unknown"


def identify_album(
    youtube_url: str,
    album_url: str | None = None,
) -> dict:
    video_id = extract_video_id(youtube_url)

    print(f"Video ID: {video_id}")

    metadata = get_video_metadata(video_id)

    title = metadata["title"] or ""
    description = metadata["description"] or ""

    print(f"Video: {title}")

    album_metadata = find_album_metadata(
        title,
        description,
    )

    artist = album_metadata.artist
    album = album_metadata.album

    print(f"Album: {artist} - {album}")

    # If Gemini could not identify the artist or
    # album, do not search YouTube Music using
    # "unknown".
    if (
        not album_url
        and (
            is_unknown(artist)
            or is_unknown(album)
        )
    ):
        print(
            "Could not identify album. "
            "Waiting for manual album selection."
        )

        return {
            "video_id": video_id,
            "video_title": title,
            "artist": (
                "Unknown"
                if is_unknown(artist)
                else artist
            ),
            "album": (
                "Unknown"
                if is_unknown(album)
                else album
            ),
            "album_art_url": None,
            "track_count": 0,
            "album_url": None,
            "tracks": [],
            "needs_manual_album": True,
        }

    if album_url:
        album_tracks = get_album_tracks(
            album_url,
        )
    else:
        album_tracks = search_album(
            artist,
            album,
        )

    print(
        f"Tracklist: {len(album_tracks)} tracks"
    )

    return {
        "video_id": video_id,
        "video_title": title,
        "artist": artist,
        "album": album,
        "album_art_url": (
            get_thumbnail_url(
                album_tracks[0][1]
            )
            if album_tracks
            else None
        ),
        "track_count": len(album_tracks),
        "album_url": album_url,
        "tracks": [
            {
                "track_number": track_number,
                "track": track_name,
            }
            for track_number, (
                track_name,
                _,
            ) in enumerate(
                album_tracks,
                start=1,
            )
        ],
        "needs_manual_album": False,
    }


def generate_timestamps(
    youtube_url: str,
    album_url: str | None = None,
) -> dict:
    album_result = identify_album(
        youtube_url,
        album_url,
    )

    if album_result.get(
        "needs_manual_album",
        False,
    ):
        raise ValueError(
            "The album could not be identified. "
            "Please provide a YouTube Music album URL."
        )

    album_tracks = [
        (
            track["track"],
            "",
        )
        for track in album_result["tracks"]
    ]

    video_id = album_result["video_id"]

    audio_path = download_audio(video_id)

    # Reconstruct the YouTube URLs for the selected
    # album so the reference builder can download them.
    if album_url:
        album_tracks = get_album_tracks(
            album_url,
        )
    else:
        album_tracks = search_album(
            album_result["artist"],
            album_result["album"],
        )

    build_references(album_tracks)

    build_database()

    detected_tracks = find_track_timestamps(
        audio_path
    )

    print("Detected tracks:")
    for track in detected_tracks.items():
        print(repr(track))

    timestamps = []

    for track_number, (
        track_name,
        _,
    ) in enumerate(
        album_tracks,
        start=1,
    ):
        normalized_track_name = normalize_text(
            track_name
        )

        detected_track = None

        for detected_name, timestamp in (
            detected_tracks.items()
        ):
            if (
                normalize_text(detected_name)
                == normalized_track_name
            ):
                detected_track = timestamp
                break

        if detected_track is None:
            continue

        timestamps.append(
            {
                "track_number": track_number,
                "track": track_name,
                "timestamp": detected_track,
            }
        )

    return {
        "video_id": video_id,
        "video_title": album_result["video_title"],
        "artist": album_result["artist"],
        "album": album_result["album"],
        "album_art_url": album_result[
            "album_art_url"
        ],
        "timestamps": timestamps,
    }
