import requests


MUSICBRAINZ_URL = "https://musicbrainz.org/ws/2"

HEADERS = {
    "User-Agent": "youtube-reaction-timestamps/0.1",
}


def get_tracklist(
    artist: str,
    album: str,
) -> list[str]:
    params = {
        "query": (
            f'artist:"{artist}" '
            f'AND release:"{album}"'
        ),
        "fmt": "json",
        "limit": 25,
    }

    response = requests.get(
        f"{MUSICBRAINZ_URL}/release",
        params=params,
        headers=HEADERS,
        timeout=10,
    )

    response.raise_for_status()

    data = response.json()
    releases = data.get("releases", [])

    if not releases:
        raise ValueError(
            f"No MusicBrainz release found for "
            f"{artist} - {album}"
        )

    # Prefer an exact title match.
    matching_releases = [
        release
        for release in releases
        if release.get("title", "").strip().lower()
        == album.strip().lower()
    ]

    if matching_releases:
        release = matching_releases[0]
    else:
        release = releases[0]

    release_id = release["id"]

    print(
        f"MusicBrainz release: "
        f"{release.get('title')} "
        f"({release_id})"
    )

    # Fetch the complete release including media/tracks.
    response = requests.get(
        f"{MUSICBRAINZ_URL}/release/{release_id}",
        params={
            "fmt": "json",
            "inc": "media+recordings",
        },
        headers=HEADERS,
        timeout=10,
    )

    response.raise_for_status()

    release_data = response.json()

    media = release_data.get("media", [])

    if not media:
        raise ValueError(
            f"MusicBrainz release "
            f"{release_id} contains no media."
        )

    tracks = []

    for medium in media:
        for track in medium.get("tracks", []):
            title = track.get("title")

            if title:
                tracks.append(title)

    if not tracks:
        raise ValueError(
            f"MusicBrainz release "
            f"{release_id} contains no tracks."
        )

    return tracks
