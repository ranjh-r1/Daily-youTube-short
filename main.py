import json
import os
import sys
import time
import traceback
from datetime import datetime, timezone

from generate_script import generate
from make_video import build_video
from upload_youtube import upload

HISTORY = "history.json"
MAX_TRIES = 3


def load_history():
    if os.path.exists(HISTORY):
        with open(HISTORY) as f:
            return json.load(f)
    return []


def save_history(h):
    with open(HISTORY, "w") as f:
        json.dump(h, f, indent=2, ensure_ascii=False)


def main():
    with open("config.json") as f:
        cfg = json.load(f)
    history = load_history()
    dry = os.environ.get("DRY_RUN") == "1"

    for attempt in range(1, MAX_TRIES + 1):
        try:
            meta = generate(cfg, [h["title"] for h in history])
            video = build_video(meta["scenes"], cfg)
            if dry:
                print("DRY RUN ok:", meta["title"], "->", video)
                return 0
            video_id = upload(video, meta, cfg["privacy"])
            history.append({"title": meta["title"], "id": video_id,
                            "date": datetime.now(timezone.utc).isoformat()})
            save_history(history)
            print("Uploaded:", f"https://youtube.com/shorts/{video_id}")
            return 0
        except Exception:
            print(f"Attempt {attempt}/{MAX_TRIES} failed:")
            traceback.print_exc()
            time.sleep(30 * attempt)
    return 1  # non-zero -> GitHub Actions run fail dikhata hai aur email aata hai


if __name__ == "__main__":
    sys.exit(main())
