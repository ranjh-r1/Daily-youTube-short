# Daily YouTube Shorts Bot (Gemini version)

Roz ek Short: Gemini script likhta hai -> edge-tts voice -> ffmpeg video -> YouTube API upload.
GitHub Actions free me roz chalata hai. Fail hone pe 3 baar retry, phir GitHub email bhejta hai.

## Setup (ek baar)

1. **GitHub**: naya **private** repo banao aur is folder ki saari files upload karo.
   Dot wala folder (`.github`) upload me chhoot jaye to repo me "Add file > Create new file" se
   naam `.github/workflows/daily.yml` likho aur `WORKFLOW_daily.yml` ka content paste karo.
2. **Gemini key**: aistudio.google.com/apikey se key banao.
3. **YouTube access**: console.cloud.google.com -> naya project -> "YouTube Data API v3" Enable
   -> OAuth consent screen (External, apna email Test user me add karo) -> Credentials ->
   OAuth client ID -> **Desktop app** -> JSON download -> naam `client_secret.json`.
4. Computer pe, is folder me (`client_secret.json` rakh ke): `pip install -r requirements.txt`
   phir `python auth_setup.py`. Browser me allow karo. 3 values print hongi.
5. GitHub repo -> Settings -> Secrets and variables -> Actions -> 4 secrets banao:
   `GEMINI_API_KEY`, `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
6. Actions tab -> "Daily YouTube Short" -> **Run workflow**.

Keys aur `client_secret.json` kabhi chat ya GitHub code me mat daalo.

## Customize (`config.json`)

- `niche`, `language`, `voice`, `scenes`
- `model`: agar "model not found" aaye to AI Studio me dikhne wala naya Flash model naam daalo
- `privacy`: `private` se shuru karo, videos check karke `public` karo

## Local test (upload ke bina)

    export GEMINI_API_KEY=...
    DRY_RUN=1 python main.py     # build/final.mp4 banega

## Zaroori baatein

- Nayi API project ke uploads Google ke API audit tak forcefully private rehte hain.
- Sirf text-card + AI voice wale videos pe YouTube monetization mushkil hai; apne clips/images
  aur personal angle daalo.
- Instagram Reels ke liye alag Meta Graph API chahiye.
