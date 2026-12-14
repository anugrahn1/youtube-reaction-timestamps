# YouTube Reaction Timestamps

Find where songs start in a YouTube album reaction. Paste the reaction URL, confirm the suggested album or supply a YouTube Music album link, then jump to a track or copy the timestamps. Audio matching runs locally.

## Download for macOS

Download the `.dmg` under **Assets** on the [latest GitHub release](https://github.com/anugrahn1/youtube-reaction-timestamps/releases/latest). Open it and drag YouTube Reaction Timestamps into Applications. The app requires an Apple Silicon Mac running macOS 14 Sonoma or later.

## Run from source on macOS

Install Node.js 22.13 or later, uv, FFmpeg, and ffprobe.

```bash
npm --prefix frontend ci
npm --prefix electron ci
uv venv --python 3.14 backend/.venv
uv pip install --python backend/.venv/bin/python -r backend/requirements.txt
npm --prefix electron start
```

Open **Settings** (⌘,) to add an optional Gemini key. Album links and clear titles are checked first. For age-restricted videos, confirm the video plays in your signed-in YouTube account, then choose **Use a browser session** or **Use a cookies file**. Save and restart to apply changes.

To build a DMG, install the Xcode Command Line Tools and run `npm --prefix electron run make`. The output is in `electron/out/make/`. For distribution signing and notarization, set `MACOS_SIGN_IDENTITY` and `MACOS_NOTARY_PROFILE`. [Electron code signing](https://www.electronjs.org/docs/latest/tutorial/code-signing)

## Run in a browser

```bash
docker compose up --build
```

Open [localhost:8000](http://localhost:8000). Set `REACTION_TIMESTAMPS_PORT` in a root `.env` to use a different port, or set `GEMINI_API_KEY` to enable the Gemini fallback. For hot reload, run `npm --prefix frontend run dev` while Compose is running. Set `VITE_API_URL` if you changed the backend port.

### Age-restricted videos in Docker

Keep your Netscape-format YouTube cookies file outside the repo. Set `YOUTUBE_COOKIES_FILE=/data/youtube-cookies.txt` in `.env`, start Compose, then copy the file into the persistent volume. [yt-dlp cookie guidance](https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies)

```bash
docker compose exec -T backend sh -c 'umask 077; cat > /data/youtube-cookies.tmp && mv /data/youtube-cookies.tmp /data/youtube-cookies.txt' < /path/to/youtube-cookies.txt
```

## How it works

yt-dlp fetches the album tracklist and audio. FFmpeg cuts the reaction into overlapping windows, and [audfprint](https://github.com/dpwe/audfprint) matches those windows to the album tracks. The app caches reference audio and album fingerprint indexes.
