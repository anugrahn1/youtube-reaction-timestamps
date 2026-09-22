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


@dataclass
class AudioMatch:
    query_start: float
    reference_start: float
    match_duration: float
    common_hashes: int
    total_hashes: int


def match_audio(audio_path: Path) -> AudioMatch | None:
    command = [
        "python",
        str(AUDFPRINT_PATH),
        "match",
        "--dbase",
        str(DATABASE_PATH),
        str(audio_path),
        "--find-time-range",
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )

    pattern = (
        r"Matched\s+"
        r"([\d.]+)\s+s starting at\s+"
        r"([\d.]+)\s+s in .*?"
        r"to time\s+"
        r"([\d.]+)\s+s in .*?"
        r"with\s+"
        r"(\d+)\s+of\s+"
        r"(\d+)\s+common hashes"
    )

    match = re.search(pattern, result.stdout)

    if not match:
        return None

    return AudioMatch(
        match_duration=float(match.group(1)),
        query_start=float(match.group(2)),
        reference_start=float(match.group(3)),
        common_hashes=int(match.group(4)),
        total_hashes=int(match.group(5)),
    )

def build_database(reference_audio: list[Path]) -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "python",
        str(AUDFPRINT_PATH),
        "new",
        "--dbase",
        str(DATABASE_PATH),
    ]

    command.extend(str(path) for path in reference_audio)

    subprocess.run(
        command,
        check=True,
    )
