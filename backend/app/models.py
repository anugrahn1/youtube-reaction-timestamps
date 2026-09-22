from dataclasses import dataclass
from pydantic import BaseModel

@dataclass
class TranscriptSegment:
    id: int
    start: float
    duration: float
    text: str


class TrackAnnouncement(BaseModel):
    track_number: int
    segment_id: int

class TrackAnnouncements(BaseModel):
    announcements: list[TrackAnnouncement]


class AlbumMetadata(BaseModel):
    artist: str
    album: str
