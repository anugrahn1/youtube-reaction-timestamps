from dataclasses import dataclass
from pathlib import Path
import re
import subprocess


AUDFPRINT_PATH = (
    Path(__file__).resolve().parents[1]
    / "audio-test"
    / "audfprint"
    / "audfprint.py"
)

DATABASE_PATH = (
    Path(__file__).resolve().parents[1]
    / "audio-test"
    / "audfprint-db"
    / "fpdbase.pklz"
)

WINDOW_SIZE = 30
STEP = 15

MIN_MATCH_DURATION = 2.0


@dataclass
class AudioMatch:
    query_start: float
    reference_start: float
    match_duration: float
    common_hashes: int
    total_hashes: int
    track: str
    window_start: float


def get_audio_duration(
    audio_path: Path,
) -> float:
    command = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(audio_path),
    ]

    return float(
        subprocess.check_output(
            command,
            text=True,
        )
    )


def create_windows(
    audio_path: Path,
    duration: float,
    window_dir: Path,
) -> list[Path]:
    window_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    windows = []

    for start in range(
        0,
        int(duration),
        STEP,
    ):
        window_path = (
            window_dir
            / f"window_{start}.wav"
        )

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                str(start),
                "-i",
                str(audio_path),
                "-t",
                str(WINDOW_SIZE),
                str(window_path),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )

        windows.append(window_path)

    return windows


def match_windows(
    windows: list[Path],
) -> str:
    command = [
        "python",
        str(AUDFPRINT_PATH),
        "match",
        "--dbase",
        str(DATABASE_PATH),
        "--find-time-range",
    ]

    command.extend(
        str(window)
        for window in windows
    )

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )

    return result.stdout


def parse_matches(
    output: str,
) -> list[AudioMatch]:
    pattern = (
        r"Matched\s+"
        r"([\d.]+)\s+s starting at\s+"
        r"([\d.]+)\s+s in "
        r".*?/window_(\d+)\.wav\s+"
        r"to time\s+"
        r"([\d.]+)\s+s in .*?/"
        r"(.+?)\.wav\s+"
        r"with\s+"
        r"(\d+)\s+of\s+"
        r"(\d+)\s+common hashes"
    )

    matches = []

    for match in re.finditer(
        pattern,
        output,
    ):
        matches.append(
            AudioMatch(
                match_duration=float(
                    match.group(1)
                ),
                query_start=float(
                    match.group(2)
                ),
                window_start=float(
                    match.group(3)
                ),
                reference_start=float(
                    match.group(4)
                ),
                track=Path(
                    match.group(5)
                ).stem,
                common_hashes=int(
                    match.group(6)
                ),
                total_hashes=int(
                    match.group(7)
                ),
            )
        )

    return matches


def find_track_timestamps(
    audio_path: Path,
) -> dict[str, float]:
    duration = get_audio_duration(
        audio_path
    )

    window_dir = (
        audio_path.parent
        / "fingerprint-windows"
    )

    print(
        f"Reaction duration: "
        f"{duration:.1f}s"
    )

    print("Creating windows...")

    windows = create_windows(
        audio_path,
        duration,
        window_dir,
    )

    print(
        f"Created {len(windows)} windows."
    )

    print("Running audfprint...")

    output = match_windows(
        windows
    )

    matches = parse_matches(
        output
    )

    print(
        f"Found {len(matches)} raw matches."
    )

    detected_tracks: dict[
        str,
        float,
    ] = {}

    # Audfprint processes the windows
    # chronologically. Keep the first
    # valid match for each track.
    for match in matches:
        if (
            match.match_duration
            < MIN_MATCH_DURATION
        ):
            continue

        if match.track in detected_tracks:
            continue

        detection_time = (
            match.window_start
            + match.query_start
        )

        estimated_start = (
            detection_time
            - match.reference_start
        )

        detected_tracks[
            match.track
        ] = estimated_start

    return detected_tracks
