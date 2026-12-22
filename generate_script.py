import json
import time

from google import genai
from google.genai import types


def _call(client, model, prompt):
    resp = client.models.generate_content(
        model=model,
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


def generate(cfg, past_titles):
    client = genai.Client()  # GEMINI_API_KEY env se
    prompt = f"""Write a YouTube Short (under 55 seconds) for a channel about: {cfg['niche']}.
Language: {cfg['language']}.
Make exactly {cfg['scenes']} scenes. Scene 1 must be a strong hook. The last scene is a short call to action (like/subscribe).
Each scene's "text" is one or two short sentences, spoken aloud and shown on screen.
Do NOT repeat these earlier titles: {past_titles[-30:]}.
Everything must be original, accurate and not copied from anyone.

Reply with ONLY valid JSON:
{{"title": "max 80 chars", "description": "2-3 lines", "tags": ["tag1", "tag2"], "scenes": [{{"text": "..."}}]}}"""

    models = [cfg["model"]] + cfg.get("fallback_models", [])
    last_err = None
    for model in models:
        for attempt in range(1, 3):
            try:
                print(f"Trying {model} (attempt {attempt})")
                return _call(client, model, prompt)
            except Exception as e:
                last_err = e
                print(f"{model} failed: {str(e)[:150]}")
                time.sleep(10 * attempt)
    raise last_err
