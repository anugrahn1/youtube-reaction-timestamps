import os
from pathlib import Path
from secrets import compare_digest
from threading import Lock

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from yt_dlp.cookies import CookieLoadError
from yt_dlp.utils import DownloadError

from app.pipeline import generate_timestamps, identify_album
from app.youtube import requires_age_confirmation


desktop_frontend = os.environ.get("REACTION_TIMESTAMPS_FRONTEND")
frontend = desktop_frontend or os.environ.get("REACTION_TIMESTAMPS_WEB_ROOT")
desktop_token = os.environ.get("REACTION_TIMESTAMPS_TOKEN")
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None) if desktop_frontend else FastAPI()
timestamp_job = Lock()
development_origins = ["http://localhost:5173", "http://127.0.0.1:5173"]

if not desktop_frontend:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=development_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

if desktop_frontend:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1"])

    @app.middleware("http")
    async def authorize_desktop_request(request: Request, call_next):
        if request.method == "POST" and (
            not desktop_token
            or not compare_digest(
                request.cookies.get("desktop_session", "").encode(), desktop_token.encode()
            )
            or request.headers.get("origin") != f"http://{request.headers.get('host')}"
        ):
            return JSONResponse({"detail": "This request must come from the desktop app."}, 403)
        return await call_next(request)
elif frontend:
    @app.middleware("http")
    async def check_browser_origin(request: Request, call_next):
        origin = request.headers.get("origin")
        if (
            request.method == "POST"
            and origin is not None
            and origin not in development_origins
            and origin != f"{request.url.scheme}://{request.headers.get('host')}"
        ):
            return JSONResponse({"detail": "Use the app from its own address."}, 403)
        return await call_next(request)

if not frontend:
    @app.get("/")
    def root():
        return {"message": "Reaction timestamps API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.exception_handler(ValueError)
async def invalid_input(request: Request, error: ValueError):
    return JSONResponse({"detail": str(error)}, 400)


@app.exception_handler(DownloadError)
async def download_failed(request: Request, error: DownloadError):
    if requires_age_confirmation(error):
        if os.environ.get("YOUTUBE_COOKIES_FILE"):
            setup = "Refresh the configured YouTube cookies file from that account and retry."
        elif os.environ.get("YOUTUBE_COOKIES_BROWSER"):
            setup = "Check that the configured browser profile is signed in to that account, then retry."
        elif desktop_frontend:
            setup = "Open Settings, choose Use a browser session, select your signed-in browser, and save and restart."
        elif frontend:
            setup = "Configure YOUTUBE_COOKIES_FILE for the Docker backend using the README."
        else:
            setup = "Set YOUTUBE_COOKIES_BROWSER=chrome on the backend and restart it."
        detail = (
            "YouTube requires an account that can play this age-restricted video. "
            "Sign in and confirm it plays in YouTube first. " + setup
        )
        return JSONResponse({"detail": detail}, 403)
    return JSONResponse({"detail": str(error)}, 502)


@app.exception_handler(CookieLoadError)
async def cookie_load_failed(request: Request, error: CookieLoadError):
    return JSONResponse({
        "detail": "Could not load the YouTube session. Check the configured browser profile or cookies file."
    }, 502)


@app.post("/album")
def album(url: str, album_url: str | None = None):
    return identify_album(url, album_url)


@app.post("/timestamps")
def timestamps(url: str, album_url: str | None = None):
    if not timestamp_job.acquire(blocking=False):
        raise HTTPException(409, detail="A timestamp job is already running.")
    try:
        return generate_timestamps(url, album_url)
    finally:
        timestamp_job.release()


if frontend:
    app.mount("/", StaticFiles(directory=Path(frontend), html=True))
