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

## Katalog & harga (katalog.py)
Satu sumber katalog+harga untuk web & bot. Biaya dasar auto-update dari
katalog publik Muller (`/api/open/v1/pricing`), harga jual = biaya x1,65
(dibulatkan ke kelipatan 10, lantai x1,30), 1 kredit = Rp1. Cache lokal
`katalog_cache.json` (TTL env `KATALOG_TTL_DETIK`, default 3600).
Perubahan biaya >20% ditahan; setujui dengan `python3 katalog.py --setujui`.
Cek tabel harga: `python3 katalog.py --cek`.

## Dompet: kredit atomik + ledger poin (dompet.py)
- Kredit khusus generate (1 kredit = Rp1); poin terpisah (1 poin = Rp1).
- Potong kredit/poin atomik (UPDATE bersyarat + BEGIN IMMEDIATE, WAL),
  anti race & double-submit; tiap mutasi ledger ber-`ref` unik (idempotent).
- Order dibuat di DB dan kredit dipotong sebelum generate Muller dimulai;
  gagal/timeout (env `ORDER_TIMEOUT_DETIK`, default 7200) refund tepat
  sekali; order belum tuntas dipulihkan saat restart.
- Referral: pengajak dapat poin 10% nilai top up rujukan; top up di-refund
  -> poin di-clawback. Kreator: poin per generate berhasil
  (video 25 / gambar 10 / musik 15).
- Tukar poin -> kredit 1:1. Cair rupiah minimal Rp50.000,
  status menunggu -> dibayar/ditolak (ditolak = poin kembali).
