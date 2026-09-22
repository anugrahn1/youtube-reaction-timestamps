from pathlib import Path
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

REFERENCE_DIR = (
    Path(__file__).resolve().parents[1]
    / "audio-test"
    / "references"
)


def build_database() -> Path:
    REFERENCE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    references = sorted(
        REFERENCE_DIR.glob("*.wav")
    )

    if not references:
        raise ValueError(
            "No reference audio files found."
        )

    command = [
        "python",
        str(AUDFPRINT_PATH),
        "new",
        "--dbase",
        str(DATABASE_PATH),
    ]

    command.extend(
        str(reference)
        for reference in references
    )

    subprocess.run(
        command,
        check=True,
    )

    return DATABASE_PATH
