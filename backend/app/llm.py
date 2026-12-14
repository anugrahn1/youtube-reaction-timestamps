from dotenv import load_dotenv
from google import genai
from google.genai import errors, types
import os

from app.models import AlbumMetadata


load_dotenv()

def find_album_metadata(
    title: str,
    description: str,
) -> AlbumMetadata | None:
    if not (api_key := os.environ.get("GEMINI_API_KEY")):
        return None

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

    try:
        with genai.Client(api_key=api_key) as client:
            response = client.models.generate_content(
                model=os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
                contents=model_input,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=AlbumMetadata,
                ),
            )
        return AlbumMetadata.model_validate_json(response.text)
    except (errors.APIError, ValueError):
        return None
