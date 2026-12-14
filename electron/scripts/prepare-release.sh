#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."
if [[ "$(uname -s)" != Darwin ]]; then
    echo "Build the desktop release on a Mac."
    exit 1
fi

release_python="$PWD/build/python/bin/python"
uv venv --allow-existing --managed-python --python 3.14 build/python
uv pip install --python "$release_python" -r ../backend/requirements.txt pyinstaller==6.22.3

npm --prefix ../frontend run build -- --mode desktop
(
    cd ../backend
    "$release_python" -m PyInstaller --clean --noconfirm backend.spec \
        --distpath ../electron/build/release --workpath ../electron/build/pyinstaller
)
build/release/reaction-timestamps-backend/reaction-timestamps-backend --audfprint --version
bash scripts/build-ffmpeg.sh
