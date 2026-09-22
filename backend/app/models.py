from dataclasses import dataclass

@dataclass
class TranscriptSegment:
    start: float
    duration: float
    text: str
