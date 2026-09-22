from pathlib import Path

PROMPT_PATH = (
    Path(__file__).resolve().parents[2]
    / "prompts"
    / "track_announcements.txt"
)


def load_track_announcements_prompt() -> str:
    return PROMPT_PATH.read_text()
