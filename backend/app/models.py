from dataclasses import dataclass

from pydantic import BaseModel


class AlbumMetadata(BaseModel):
    artist: str
    album: str
