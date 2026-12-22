import asyncio
import os
import subprocess
import textwrap

import edge_tts
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
COLORS = [(20, 24, 82), (88, 24, 69), (10, 80, 80), (60, 40, 10), (30, 30, 30), (70, 20, 20)]


def render_card(text, path, idx, font_path):
    img = Image.new("RGB", (W, H), COLORS[idx % len(COLORS)])
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype(font_path, 80)
    except OSError:
        font = ImageFont.load_default()
    wrapped = "\n".join(textwrap.wrap(text, width=20))
    draw.multiline_text((W // 2, H // 2), wrapped, font=font, fill="white",
                        anchor="mm", align="center", spacing=20)
    img.save(path)


async def _edge(text, voice, path):
    await edge_tts.Communicate(text, voice).save(path)


def make_voice(text, voice, path):
    """Pehle edge-tts, fail ho to gTTS."""
    try:
        asyncio.run(_edge(text, voice, path))
        if os.path.getsize(path) > 0:
            return
    except Exception as e:
        print("edge-tts failed, gTTS use kar raha hoon:", str(e)[:120])
    gTTS(text=text, lang="en", tld="co.in").save(path)


def _run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def build_video(scenes, cfg, workdir="build"):
    os.makedirs(workdir, exist_ok=True)
    clips = []
    for i, scene in enumerate(scenes):
        img = f"{workdir}/card{i}.png"
        aud = f"{workdir}/voice{i}.mp3"
        clip = f"{workdir}/clip{i}.mp4"
        render_card(scene["text"], img, i, cfg["font_path"])
        make_voice(scene["text"], cfg["voice"], aud)
        _run(["ffmpeg", "-y", "-loop", "1", "-i", img, "-i", aud,
              "-c:v", "libx264", "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k",
              "-ar", "44100", "-ac", "2", "-pix_fmt", "yuv420p", "-r", "30", "-shortest", clip])
        clips.append(clip)
    listfile = f"{workdir}/list.txt"
    with open(listfile, "w") as f:
        for c in clips:
            f.write(f"file '{os.path.basename(c)}'\n")
    out = f"{workdir}/final.mp4"
    _run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listfile, "-c", "copy", out])
    return out
