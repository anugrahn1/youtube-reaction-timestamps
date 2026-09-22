from app.models import TranscriptSegment, TrackAnnouncement, TrackAnnouncements

def validate_announcement(announcement: TrackAnnouncement, transcript: list[TranscriptSegment]) -> TranscriptSegment:
    for segment in transcript:
        if segment.id == announcement.segment_id:
            return segment

    raise ValueError(
        f"Invalid segment ID: {announcement.segment_id}"
    )


def validate_announcements(announcements: TrackAnnouncements, transcript: list[TranscriptSegment]) -> list[TranscriptSegment]:
    validated = []

    for announcement in announcements.announcements:
        segment = validate_announcement(announcement, transcript)

        validated.append(segment)

    return validated
