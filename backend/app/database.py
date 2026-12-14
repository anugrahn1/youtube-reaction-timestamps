from hashlib import sha256
import json
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

from app.runtime import BACKEND_DIR, get_media_tool, get_work_dir


DATABASE_PATH = get_work_dir("audfprint-db") / "fpdbase.pklz"
FINGERPRINT_SAMPLE_RATE = 11025
DATABASE_CACHE_SIZE = 8
# Bump when the reference fingerprint settings change.
DATABASE_CACHE_VERSION = 1


def run_audfprint(*args: str) -> str:
    if getattr(sys, "frozen", False):
        command = [sys.executable, "--audfprint"]
    else:
        command = [
            sys.executable,
            str(BACKEND_DIR / "audio-test" / "audfprint" / "audfprint.py"),
        ]

    environment = None
    ffmpeg_path = get_media_tool("ffmpeg")
    if ffmpeg_path != "ffmpeg":
        environment = os.environ.copy()
        environment["PATH"] = os.pathsep.join(
            (str(Path(ffmpeg_path).parent), environment.get("PATH", os.defpath))
        )

    result = subprocess.run(
        [*command, *args],
        env=environment,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise RuntimeError(f"Audio fingerprinting failed: {result.stderr.strip()}")
    return result.stdout


def build_database(references: list[Path], database_path: Path = DATABASE_PATH) -> Path:
    if not references:
        raise ValueError("No reference audio files found.")

    database_path.parent.mkdir(parents=True, exist_ok=True)
    run_audfprint(
        "new", "--dbase", str(database_path), "--samplerate", str(FINGERPRINT_SAMPLE_RATE),
        *map(str, references),
    )
    return database_path


def prepare_database(references: list[Path], database_path: Path) -> Path:
    """Copy a reusable album index into the job's private directory."""
    files = []
    for reference in references:
        stat = reference.stat()
        files.append((str(reference.resolve()), stat.st_size, stat.st_mtime_ns))

    fingerprint_inputs = [DATABASE_CACHE_VERSION, FINGERPRINT_SAMPLE_RATE, files]
    key = sha256(json.dumps(fingerprint_inputs).encode()).hexdigest()
    cache_dir = DATABASE_PATH.parent / "cache"
    cached = cache_dir / f"{key}.pklz"

    try:
        copyfile(cached, database_path)
    except OSError:
        build_database(references, database_path)
        try:
            cache_dir.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=cache_dir) as directory:
                staged = Path(directory) / cached.name
                copyfile(database_path, staged)
                staged.replace(cached)

            newest_first = sorted(
                cache_dir.glob("*.pklz"), key=lambda path: path.stat().st_mtime_ns, reverse=True
            )
            for stale in newest_first[DATABASE_CACHE_SIZE:]:
                stale.unlink(missing_ok=True)
        except OSError as error:
            print(f"Could not update the fingerprint cache: {error}")
    else:
        try:
            os.utime(cached)
        except OSError:
            pass
        print("Reused the album fingerprint index.")

    return database_path
