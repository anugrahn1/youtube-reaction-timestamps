from app.audio import download_audio
from app.database import build_database
from app.fingerprinting import find_track_timestamps
from app.llm import find_album_metadata
from app.references import search_album, normalize_text, get_album_tracks
from app.reference_builder import build_references
from app.youtube import extract_video_id, get_video_metadata

def get_thumbnail_url(youtube_url: str) -> str:
    video_id = youtube_url.split("v=")[1].split("&")[0]
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"

def generate_timestamps(
    youtube_url: str,
    album_url: str | None = None,
) -> dict:
    video_id = extract_video_id(youtube_url)

    print(
        f"Video ID: {video_id}"
    )

    metadata = get_video_metadata(
        video_id
    )

    title = metadata["title"] or ""
    description = metadata["description"] or ""

    print(
        f"Video: {title}"
    )

    album_metadata = find_album_metadata(
        title,
        description,
    )

    artist = album_metadata.artist
    album = album_metadata.album

    print(
        f"Album: {artist} - {album}"
    )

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

    audio_path = download_audio(
        video_id
    )

    build_references(
        album_tracks
    )

    build_database()

    detected_tracks = find_track_timestamps(
        audio_path
    )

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
            if normalize_text(
                detected_name
            ) == normalized_track_name:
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
        "video_title": title,
        "artist": artist,
        "album": album,
        "album_art_url": (
            get_thumbnail_url(album_tracks[0][1])
            if album_tracks
            else None
        ),
        "timestamps": timestamps,
    }
