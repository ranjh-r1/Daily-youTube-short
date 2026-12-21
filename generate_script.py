import json

from google import genai
from google.genai import types


def generate(cfg, past_titles):
    """Gemini se ek nayi Short ki script lo. Returns dict: title, description, tags, scenes."""
    client = genai.Client()  # GEMINI_API_KEY env variable se key leta hai
    prompt = f"""Write a YouTube Short (under 55 seconds) for a channel about: {cfg['niche']}.
Language: {cfg['language']}.
Make exactly {cfg['scenes']} scenes. Scene 1 must be a strong hook. The last scene is a short call to action (like/subscribe).
Each scene's "text" is one or two short sentences, spoken aloud and shown on screen.
Do NOT repeat these earlier titles: {past_titles[-30:]}.
Everything must be original, accurate and not copied from anyone.

Reply with ONLY valid JSON:
{{"title": "max 80 chars", "description": "2-3 lines", "tags": ["tag1", "tag2"], "scenes": [{{"text": "..."}}]}}"""
    resp = client.models.generate_content(
        model=cfg["model"],
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    text = resp.text
    data = json.loads(text[text.index("{"): text.rindex("}") + 1])
    for key in ("title", "description", "tags", "scenes"):
        if key not in data:
            raise ValueError(f"Missing key in model output: {key}")
    if len(data["scenes"]) < 3:
        raise ValueError("Too few scenes")
    return data
