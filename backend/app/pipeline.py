from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from time import monotonic

from app.album_lookup import suggest_album
from app.audio import download_audio
from app.database import prepare_database
from app.fingerprinting import find_track_timestamps
from app.references import (
    get_album_tracks,
    normalize_text,
    sanitize_filename,
)
from app.reference_builder import build_references
from app.runtime import get_data_dir
from app.youtube import extract_video_id, get_video_metadata


ALBUM_CACHE_TTL = 600
ALBUM_CACHE_SIZE = 32
AlbumResolution = tuple[dict, list[tuple[str, str]]]
_album_cache: OrderedDict[tuple[str, str | None], tuple[float, AlbumResolution]] = OrderedDict()
_album_cache_lock = Lock()


def get_thumbnail_url(youtube_url: str) -> str:
    video_id = youtube_url.split("v=")[1].split("&")[0]
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"


def resolve_album(
    youtube_url: str,
    album_url: str | None = None,
) -> AlbumResolution:
    video_id = extract_video_id(youtube_url)
    cache_key = (video_id, album_url)

    with _album_cache_lock:
        cached = _album_cache.pop(cache_key, None)
        if cached and cached[0] > monotonic():
            _album_cache[cache_key] = cached
            return deepcopy(cached[1])

    result = _resolve_album(video_id, album_url)
    if not result[0]["needs_manual_album"]:
        with _album_cache_lock:
            _album_cache[cache_key] = (monotonic() + ALBUM_CACHE_TTL, deepcopy(result))
            _album_cache.move_to_end(cache_key)
            if len(_album_cache) > ALBUM_CACHE_SIZE:
                _album_cache.popitem(last=False)
    return result


def _resolve_album(video_id: str, album_url: str | None) -> AlbumResolution:
    print(f"Video ID: {video_id}")

    metadata = get_video_metadata(video_id)

    title = metadata["title"] or ""
    description = metadata["description"] or ""

    print(f"Video: {title}")

    if album_url:
        artist, album, album_tracks = get_album_tracks(album_url)
    else:
        artist, album, album_tracks = suggest_album(title, description)

    print(f"Album: {artist} - {album}")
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
        "needs_manual_album": not album_tracks,
    }, album_tracks


def identify_album(youtube_url: str, album_url: str | None = None) -> dict:
    album, _ = resolve_album(youtube_url, album_url)
    return album


def generate_timestamps(
    youtube_url: str,
    album_url: str | None = None,
) -> dict:
    album_result, album_tracks = resolve_album(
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

    video_id = album_result["video_id"]

    with TemporaryDirectory(prefix="timestamps-", dir=get_data_dir()) as directory:
        job_dir = Path(directory)
        with ThreadPoolExecutor(max_workers=1) as executor:
            reaction = executor.submit(download_audio, video_id, job_dir)
            references = build_references(album_tracks)
            database_path = prepare_database(references, job_dir / "fpdbase.pklz")
            detected_tracks = find_track_timestamps(reaction.result(), database_path)

    print("Detected tracks:")
    for track in detected_tracks.items():
        print(repr(track))

    by_normalized_name: dict[str, float] = {}
    for name, timestamp in detected_tracks.items():
        by_normalized_name.setdefault(normalize_text(name), timestamp)

    timestamps = []
    for track_number, (
        track_name,
        _,
    ) in enumerate(
        album_tracks,
        start=1,
    ):
        normalized_track_name = normalize_text(
            sanitize_filename(track_name)
        )

        detected_track = by_normalized_name.get(normalized_track_name)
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
