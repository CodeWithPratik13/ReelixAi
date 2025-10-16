from google import genai
from config2 import Gemini_API_KEY

# Initialize Gemini client
client = genai.Client(api_key=Gemini_API_KEY)

def generate_reel_script(topic, tone="motivational"):
    """
    Generate a short, natural-sounding 20–30 sec script using Gemini AI.
    Tone options: motivational, funny, emotional, educational, inspirational, romantic
    """
    prompt = (
        f"Write a {tone} 20 to 30 second short video script about '{topic}'. "
        "Use natural, conversational language suitable for voice-over. "
        "Avoid stage directions, timestamps, or camera cues. "
        "Make it engaging, clear, and fit the selected tone."
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )

    return response.text.strip()
