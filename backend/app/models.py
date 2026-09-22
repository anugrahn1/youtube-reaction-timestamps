from dataclasses import dataclass

@dataclass
class TranscriptSegment:
    id: int
    start: float
    duration: float
    text: str
