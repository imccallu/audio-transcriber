# Audio Transcriber (Free, Local Model)

A simple web app: upload a call recording (mp3, m4a, wav, webm), get back a text transcript — using a free, open-source speech-to-text model (`faster-whisper`) that runs on the server itself. No API key, no per-use cost, no signup with a third party required.

---

## 1. Push this code to GitHub

If you don't already have a GitHub account, create one at github.com (free).

From this folder, run:

```bash
git init
git add .
git commit -m "Initial commit: audio transcriber app"
```

Then create a new empty repository on GitHub (click the "+" in the top right → New repository, name it e.g. `audio-transcriber`, don't initialize with a README), and run the commands GitHub shows you, which will look like:

```bash
git remote add origin https://github.com/YOUR-USERNAME/audio-transcriber.git
git branch -M main
git push -u origin main
```

## 2. Deploy to Render (free tier)

1. Go to https://render.com and sign up (you can sign up with your GitHub account directly — no credit card needed for the free tier).
2. Click **New +** → **Blueprint**.
3. Connect your GitHub account if prompted, then select the `audio-transcriber` repo you just pushed.
4. Render will detect `render.yaml` automatically and show you the service it's about to create. Click **Apply**.
5. Click **Create Web Service** / **Deploy**. Wait 2-4 minutes for the first build (it has to install the model library).
6. Once it's live, Render gives you a URL like `https://audio-transcriber-xxxx.onrender.com` — open that in your browser. That's your app.

**Important on first use:** The very first transcription request after a deploy (or after the server wakes from sleep) needs to download the model itself (~150MB) — that adds 30-60 seconds the very first time. After that, it's cached and fast for the life of that running instance.

**Note on the free tier:** Render's free web services "spin down" after 15 minutes of no traffic, and the next request wakes it back up (taking ~30-50 seconds, plus the model re-download noted above since the disk resets on each spin-down/wake on the free tier). Totally fine for occasional use. If you want it always-on and skip the wake-up delay, Render's paid Starter plan ($7/mo) keeps it running and keeps the cached model on disk.

## 3. Using the app

1. Open your Render URL.
2. Choose an audio file (up to 100MB).
3. Click **Transcribe**. Wait — typically 30 seconds to a couple minutes depending on length and whether the model needs to warm up.
4. Copy the text or download it as a `.txt` file.

## Running it locally first (optional, to test before deploying)

```bash
pip install -r requirements.txt
python app.py
```

Then open http://localhost:5000 in your browser. The model downloads automatically on first use and is cached in `~/.cache/huggingface` after that.

## Accuracy notes

This uses the `base` Whisper model by default — good for clear single/two-speaker phone or Zoom calls. If you want noticeably better accuracy on harder audio (background noise, accents, overlapping speakers) at the cost of being slower on a free CPU server, change the `WHISPER_MODEL_SIZE` environment variable in Render's dashboard (under your service → Environment) to `small` or `medium`. Bigger models need more RAM — `small` should still fit Render's free 512MB tier; `medium` likely won't.

## Notes

- This app doesn't store any uploaded audio or transcripts; each file is processed and immediately deleted from the server after transcription.
- Everything runs on the server you deployed — no third-party API ever sees your audio.
