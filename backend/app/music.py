import requests


MUSICBRAINZ_URL = "https://musicbrainz.org/ws/2"


def get_tracklist(artist: str, album: str) -> list[str]:
    params = {
        "query": f'artist:"{artist}" AND release:"{album}"',
        "fmt": "json",
        "limit": 5,
    }

    response = requests.get(
        f"{MUSICBRAINZ_URL}/release",
        params=params,
        headers={
            "User-Agent": "youtube-reaction-timestamps/0.1",
        },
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

    release_id = releases[0]["id"]

    response = requests.get(
        f"{MUSICBRAINZ_URL}/release/{release_id}",
        params={
            "fmt": "json",
            "inc": "media+recordings",
        },
        headers={
            "User-Agent": "youtube-reaction-timestamps/0.1",
        },
        timeout=10,
    )

    response.raise_for_status()

    release = response.json()

    tracks = []

    for medium in release.get("media", []):
        for track in medium.get("tracks", []):
            tracks.append(track["title"])

    return tracks
