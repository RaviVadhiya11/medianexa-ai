# MediaNexa AI — Creator Media Studio

Version 1.0 — self-hostable starter. Responsive dashboard, dark/light themes, file upload and preview, authorized direct HTTPS imports, social-platform detection and official export guidance, 12 FFmpeg tools and four optional Groq AI tools.

## Run locally

Requires Python 3.11+ and FFmpeg/ffprobe on PATH.

```sh
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000.

## Docker

```sh
docker build -t medianexa-ai .
docker run --rm -p 8000:8000 --memory=2g --cpus=2 medianexa-ai
```

AI tools require a server-side GROQ_API_KEY secret and optional GROQ_CHAT_MODEL. Pass the key via the hosting provider's secrets or Docker environment; never commit it. Audio is sent to Groq only after consent. AI requires provider quota and valid models; live API tests are pending.

Use a Docker-compatible server with FFmpeg, sufficient CPU/RAM, request size and timeouts. Vercel static hosting alone cannot support this backend. No production deployment has been performed.

## Features and limits

- Convert MP4/MOV/WebM, compress, resize to 2160p (Lanczos, not neural upscaling), trim, extract MP3/WAV, mute, denoise, sharpen, thumbnail JPG, rotate/mirror, GIF and audio normalize.
- AI transcription, SRT captions, transcript summaries and social copy.
- Authorized direct HTTPS file downloads depend on source CORS/access permissions. YouTube, Instagram, Facebook, TikTok, X, Vimeo, Pinterest and Dailymotion links lead to official export/download guidance, not arbitrary extraction.
- 100 MB upload, ten-minute input, 4K input pixel limit, 300 MB output, two concurrent processing jobs per process.
- Browser preview depends on supported codecs.

## Before public release

Add authentication, per-account quotas, abuse prevention, per-IP rate limits, CSRF/origin controls where needed, upstream request limits, isolated untrusted-media processing workers, regular FFmpeg security updates, monitoring and cleanup of stale temporary files. Protect AI access until auth and quotas are in place. Add operator identity, support and copyright contact and applicable privacy/retention disclosures. Configure HTTPS, domain and production testing. Supabase, payments, subscriptions, ads, neural restoration and 8K are not included. Advertising approval is not guaranteed.

## Tests

Install test dependency `httpx` alongside requirements and run `python tests/smoke.py`. The original local smoke tests passed for all twelve non-AI tools; see tests/results.txt. Browser end-to-end and live Groq tests remain pending. 
