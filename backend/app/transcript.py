from youtube_transcript_api import YouTubeTranscriptApi

from app.models import TranscriptSegment

def get_transcript(video_id: str) -> list[TranscriptSegment]:
    api = YouTubeTranscriptApi()

    transcript = api.fetch(video_id)

    return [
        TranscriptSegment(
            id=i,
            start=segment.start,
            duration=segment.duration,
            text=segment.text,
        )
        for i, segment in enumerate(transcript)
    ]


def format_timestamp(seconds: float) -> str:
    minutes = int(seconds // 60)
    seconds = int(seconds % 60)

    return f"{minutes:02d}:{seconds:02d}"


def format_transcript(transcript: list[TranscriptSegment]) -> str:
    lines = []

    for segment in transcript:
        timestamp = format_timestamp(segment.start)
        lines.append(f"[{segment.id}] [{timestamp}] {segment.text}")

    return "\n".join(lines)
