from pathlib import Path


PROMPT_PATH = (
    Path(__file__).resolve().parents[2]
    / "prompts"
    / "track_announcements.txt"
)


def load_track_announcement_prompt() -> str:
    return PROMPT_PATH.read_text()


def build_track_announcement_prompt(
    tracklist: list[str],
) -> str:
    prompt = load_track_announcement_prompt()

    formatted_tracklist = "\n".join(
        f"{i}. {track}"
        for i, track in enumerate(tracklist, start=1)
    )

    return (
        f"{prompt}\n\n"
        f"Official tracklist:\n"
        f"{formatted_tracklist}\n"
    )
