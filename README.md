# PIN MEDIA AI

Studio video & gambar AI PIN MEDIA (pinmedia.biz.id) — web landing/dashboard + bot Telegram dalam satu aplikasi Python, generate lewat API Muller.

## Menjalankan

```bash
pip install -r requirements.txt
python main.py
```

## Konfigurasi

Semua rahasia lewat environment variable / file `.env` (tidak ikut repo):

- `TELEGRAM_BOT_TOKEN`
- `MULLER_API_KEY`
- `FAL_KEY`
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`
- `ADMIN_IDS`, `AFFILIATE_URL`, `PORT`

Database SQLite lokal (`*.db`) juga tidak ikut repo.

## Deploy

Hosting Altare (app `pinmedia-ai`), domain pinmedia.biz.id lewat Cloudflare.
