from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.pipeline import (
    generate_timestamps,
    identify_album,
)


app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "Reaction timestamps API"
    }


@app.post("/album")
def album(
    url: str,
    album_url: str | None = None,
):
    return identify_album(
        url,
        album_url,
    )


@app.post("/timestamps")
def timestamps(
    url: str,
    album_url: str | None = None,
):
    return generate_timestamps(
        url,
        album_url,
    )
