from google import genai
from google.genai import types
from app.models import TrackAnnouncements
from dotenv import load_dotenv
import os

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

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
