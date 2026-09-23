
# YouTube Reaction Timestamps

Automatically generate timestamps for songs in YouTube reaction videos.

## Overview

YouTube reaction videos often contain an entire album or playlist, but finding where each song starts can be tedious. This project identifies the album being reacted to, fingerprints the reaction video's audio, and generates timestamps for each detected track.

The result is a simple list of timestamps that can be used to jump directly to each song in the reaction video.

## How It Works

```text
YouTube Reaction URL
        │
        ▼
┌─────────────────────┐
│ Extract Video Info  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Identify Album      │
│ Artist + Album      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Get Album Tracklist │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Download Reaction   │
│ Audio               │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Audio Fingerprinting│
│      audfprint      │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Match Tracks +      │
│ Calculate Timestamps│
└──────────┬──────────┘
           │
           ▼
      Timestamps
```

### Album Identification

The backend extracts the reaction video's title and description and uses an LLM to identify the artist and album.

If the album cannot be confidently identified, the user can provide a YouTube Music album URL manually.

### Audio Fingerprinting

The reaction video's audio is split into overlapping windows and compared against fingerprints generated from the album's tracks.

The project uses [audfprint](https://github.com/dpwe/audfprint) for audio fingerprinting.

For each detected track, the system estimates its starting timestamp by comparing the matched position in the reaction video with the corresponding position in the reference track.

## Tech Stack

### Frontend

* React
* TypeScript
* Vite
* React Router

### Backend

* Python
* FastAPI
* yt-dlp
* audfprint
* FFmpeg
* Google Gemini API

### Infrastructure

* Docker
* Docker Compose
* AWS EC2

## Project Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── audio.py
│   │   ├── database.py
│   │   ├── fingerprinting.py
│   │   ├── llm.py
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── pipeline.py
│   │   ├── reference_builder.py
│   │   ├── references.py
│   │   └── youtube.py
│   ├── audio-test/
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   └── src/
│
├── docker-compose.yml
└── README.md
```

## API

### `POST /album`

Identifies the album associated with a reaction video and returns its tracklist.

### `POST /timestamps`

Downloads and fingerprints the reaction video, matches its audio against the album tracks, and returns detected timestamps.

Example response:

```json
{
  "artist": "Artist",
  "album": "Album",
  "timestamps": [
    {
      "track_number": 1,
      "track": "Track One",
      "timestamp": 42.3
    },
    {
      "track_number": 2,
      "track": "Track Two",
      "timestamp": 238.7
    }
  ]
}
```

## Running Locally

### Prerequisites

* Docker
* Docker Compose
* A Google Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key
```

Then build and start the backend:

```bash
docker compose build
docker compose up
```

The API will be available at:

```text
http://localhost:8000
```

The frontend can be started separately with:

```bash
cd frontend
npm install
npm run dev
```

For local development, the frontend uses:

```text
http://127.0.0.1:8000
```

unless `VITE_API_URL` is configured.

## Deployment

The backend is containerized so the same environment can be run locally and on a Linux server.

The current deployment target is AWS EC2. Docker packages the Python environment and system dependencies, including FFmpeg and the audio fingerprinting code, into a reproducible image.

Sensitive credentials such as API keys and YouTube authentication cookies are kept outside the Docker image and repository.

## YouTube Authentication

Some YouTube videos require an authenticated account, including certain age-restricted content.

For those cases, the application uses a dedicated YouTube account rather than a personal account. Authentication credentials are stored on the server and are never committed to the repository.

## Current Status

🚧 **In development**

* [x] Album identification
* [x] Manual album selection
* [x] Album tracklist retrieval
* [x] Audio downloading
* [x] Audio fingerprinting
* [x] Track timestamp detection
* [x] FastAPI backend
* [x] Dockerized backend
* [x] Local Docker testing
* [ ] Production backend deployment
* [ ] Production frontend deployment
* [ ] Public web interface
* [ ] Improved timestamp matching and edge-case handling

## Why I Built This

Reaction videos make it surprisingly difficult to find where individual songs begin, especially when a creator reacts to an entire album in one video.

This project combines web APIs, audio processing, fingerprinting, and containerized deployment to automate that process.
