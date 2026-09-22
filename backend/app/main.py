from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.pipeline import generate_timestamps
from app.references import search_albums

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "YouTube Reaction Timestamps API"}


@app.post("/timestamps")
def timestamps(
    url: str,
    album_url: str | None = None,
):
    return generate_timestamps(
        url,
        album_url,
    )


@app.get("/albums")
def albums(
    artist: str,
    album: str,
):
    return search_albums(
        artist,
        album,
    )
