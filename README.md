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

## UI poin, admin panel & top up QRIS (tahap 3)
- Bot: menu 🪙 POIN SAYA / perintah `/poin` — saldo poin, tukar poin ke
  kredit 1:1, ajukan cair rupiah (min Rp50.000), riwayat poin &
  pencairan. Profil kredit dan afiliasi menaut ke layar poin.
- Web: tab **Poin & Top Up** di Studio Web (saldo poin di header,
  tukar, cair, riwayat, tombol nominal top up bila QRIS aktif) lewat
  API `/api/web/points`, `/api/web/points/exchange`,
  `/api/web/points/payout`, `/api/web/topup`.
- Admin panel dasar: bot `/admin` dan tab **Admin** di web (khusus
  `ADMIN_IDS` Telegram atau email di env `ADMIN_EMAILS`) — ringkasan
  saldo beredar, saldo teratas, order terbaru, pencairan menunggu
  (putuskan dibayar/ditolak, user dikabari), harga katalog tertahan
  >20% (setujui semua).
- Top up QRIS (`pembayaran.py`, Duitku v2): **nonaktif secara bawaan**
  dan klaim QRIS di landing/bot ditandai "segera hadir". Aktif hanya
  bila env server terisi `QRIS_AKTIF=1`, `DUITKU_MERCHANT_CODE`,
  `DUITKU_API_KEY` (opsional `DUITKU_SANDBOX=1`,
  `DUITKU_PAYMENT_METHOD`, `QRIS_CALLBACK_URL`, `QRIS_RETURN_URL`).
  Invoice dicatat dulu di DB; webhook `/webhook/duitku` memverifikasi
  tanda tangan HMAC-SHA256 + jumlah persis, kredit masuk tepat sekali
  (idempotent, callback ganda aman) plus poin referral pengajak.
  Sebelum mengaktifkan produksi: cocokkan skema tanda tangan & kode
  metode QRIS ke dokumentasi resmi Duitku terbaru dan uji sandbox.
