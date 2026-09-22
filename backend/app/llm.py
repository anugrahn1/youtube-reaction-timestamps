from google import genai
from google.genai import types
from app.models import TrackAnnouncements, AlbumMetadata
from dotenv import load_dotenv
import os

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def find_album_metadata(
    title: str,
    description: str,
) -> AlbumMetadata:
    model_input = f"""
Identify the artist and album being reacted to in this YouTube video.

Use the video title and description as evidence.

Do not guess if the information is not present.
Return the artist and album name only.

Video title:
{title}

Video description:
{description}
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=model_input,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AlbumMetadata,
        ),
    )

    return AlbumMetadata.model_validate_json(response.text)

def find_track_announcements(model_input: str) -> TrackAnnouncements:
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=model_input,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TrackAnnouncements
        )
    )

    return TrackAnnouncements.model_validate_json(response.text)
