from youtube_transcript_api import YouTubeTranscriptApi

from app.models import TranscriptSegment

from app.prompts import build_track_announcement_prompt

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


def format_for_model(transcript: list[TranscriptSegment]) -> str:
    lines = []
    for segment in transcript:
        lines.append(f"[{segment.id}] {segment.start:.2f}s: {segment.text}")

    return "\n".join(lines)

def get_segment_windows(transcript: list[TranscriptSegment], window_size: int = 20, step: int = 10) -> list[list[TranscriptSegment]]:
    windows = []

    for i in range(0, len(transcript), step):
        window = transcript[i: i+window_size]

        if not window:
            break

        windows.append(window)

    return windows


def build_model_input(transcript: list[TranscriptSegment], tracklist: list[str]) -> str:
    prompt = build_track_announcement_prompt(tracklist)
    transcript_text = format_for_model(transcript)

    return f"{prompt}\n{transcript_text}"
