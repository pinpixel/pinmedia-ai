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
- OTP email (`email_otp.py`, template HTML mewah + teks): `SMTP_HOST`,
  `SMTP_PORT` (587 STARTTLS / 465 SSL), `SMTP_USERNAME`, `SMTP_PASSWORD`,
  `SMTP_FROM` (bawaan `noreply@pinmedia.biz.id`), opsional
  `SMTP_REPLY_TO`, `SMTP_SSL=1`, `SMTP_TLS=0`. Kode 6 angka berlaku
  10 menit, sekali pakai, maks 5x salah, jeda kirim ulang 60 detik,
  rate limit persisten per email/IP. Tanpa SMTP, OTP email menjawab
  belum aktif dan login Google/kode bot tetap jalan. Panduan pasang
  SMTP + SPF/DKIM/DMARC: `PANDUAN-OTP-EMAIL.md` (password hanya diisi
  pemilik di `.env` server, tidak pernah lewat chat).
- Anti temp mail (`email_guard.py`) aktif bawaan di daftar/masuk OTP,
  daftar email+password, verifikasi OTP, dan login Google: validasi
  format/IDNA, blocklist 700+ domain disposable (subdomain ikut
  terblokir), pola nama layanan temp mail, dan cek MX domain
  (MX disposable ditolak; daftar baru wajib MX terverifikasi).
  Tambahan tanpa ubah kode: `EMAIL_DOMAIN_BLOCKLIST` /
  `EMAIL_DOMAIN_ALLOWLIST` (pisah koma, allowlist menang),
  `EMAIL_MX_CHECK=0` mematikan cek MX (tidak disarankan).
- CAPTCHA opsional Cloudflare Turnstile: isi `TURNSTILE_SITE_KEY` +
  `TURNSTILE_SECRET_KEY` di `.env` server untuk mewajibkan CAPTCHA
  di permintaan OTP dan daftar password. Tanpa key, perlindungan
  tetap jalan (anti temp mail + honeypot + rate limit per IP/email/
  domain). Secret tidak pernah lewat chat/browser.
- Jira support opsional (`jira_support.py`, **nonaktif bawaan**):
  `JIRA_ENABLED=1`, `JIRA_BASE_URL=https://<situs>.atlassian.net`,
  `JIRA_EMAIL`, `JIRA_API_TOKEN`, `JIRA_PROJECT_KEY`, opsional
  `JIRA_CLOUD_ID` (wajib untuk token scoped/gateway Atlassian),
  `JIRA_ISSUE_TYPE_BUG=Bug`, `JIRA_ISSUE_TYPE_SUPPORT=Task`,
  `JIRA_LABELS`, `JIRA_INCLUDE_EMAIL=0`. Token hanya diisi pemilik di
  `.env` server, tidak pernah lewat chat/browser. Panduan:
  `PANDUAN-JIRA-SUPPORT.md`.
- Admin web: `ADMIN_EMAILS` (email Google/OTP terverifikasi, pisah
  koma bila lebih dari satu; alias `ADMIN_EMAIL`) dan/atau `ADMIN_IDS`
  (uid Telegram). Login email yang sama dengan layanan lain tidak
  otomatis admin sampai didaftarkan pemilik di `.env` server lalu
  restart. Indikator **Profil Saya > Status Admin** menjelaskan aktif /
  belum dikonfigurasi / email belum terdaftar / belum terverifikasi
  tanpa mengirim daftar admin ke browser. Panduan: `PANDUAN-ADMIN.md`.
- `AFFILIATE_URL`, `PORT`

Database SQLite lokal (`*.db`) juga tidak ikut repo.

## Deploy

Hosting Altare (app `pinmedia-ai`), domain pinmedia.biz.id lewat Cloudflare.

## Katalog & harga (katalog.py)
Satu sumber katalog+harga untuk web & bot. Biaya dasar auto-update dari
katalog publik Muller (`/api/open/v1/pricing`), harga jual dua tingkat: standar biaya x1,40, premium x1,30
(dibulatkan ke kelipatan 10, lantai x1,30), 1 kredit = Rp1. Cache lokal
`katalog_cache.json` (TTL env `KATALOG_TTL_DETIK`, default 3600).
Perubahan biaya >20% ditahan; setujui dengan `python3 katalog.py --setujui`.
Cek tabel harga: `python3 katalog.py --cek`.
Lima model video acuan (HappyWan, HappyWan Prime, PixVerse V7,
Wan 3.0 15 Detik, Wan 3.0 Prime 15 Detik) menagih tarif per detik
untuk detik hasil + detik video acuan terpakai. Harga varian katalog
adalah harga detik hasil saja; total dihitung server
(`katalog.harga_total_video_acuan`) dari durasi file yang diukur
server saat upload/impor (`web_media_uploads.duration_seconds`),
dibulatkan ke detik utuh, dan estimasi Studio/Remake memakai rumus
yang sama. Media lama tanpa durasi tercatat wajib diupload ulang
untuk model ini agar tidak kurang tagih.

## Motion Grafis web
Alur disamakan dengan layanan Motion Grafis supplier: pilih 1 dari 15
gaya (Otomatis, Flat Teknologi, Isometrik 3D, Grafik & Angka, Kapur,
Spidol, Berita, Neon, Piksel, Kartun/Cewek/Cowok/Hijab, Kartun Cerita,
Stickman), tulis tema, durasi 30/60/120 detik, penulis naskah, suara
narasi, Konteks Terbaru, dan media sendiri sesuai batas durasi
(3/5/8 media, maks 1/2/3 video 10 detik; foto maks 20 MB, video maks
100 MB). Gaya kartun/cerita/stickman belum memakai media sendiri;
Stickman juga belum mendukung Konteks Terbaru; Kartun Cerita hanya
suara Budi/Ayu, Budi tidak dipakai gaya lain. Naskah dibuat gratis,
revisi gratis terbatas, kredit baru dipotong saat render disetujui,
render gagal kredit kembali, hasil MP4 + caption + hashtag masuk
Riwayat/Aset Saya. Harga jual PIN MEDIA standar biaya supplier x1,40
dibulatkan ke 10 kredit; rincian durasi+penulis, tambahan gaya, dan
Konteks Terbaru tampil sebelum naskah dibuat. Bila opsi supplier
menyediakan contoh video gaya / contoh suara, contoh diproksi lewat
`/api/web/motion/sample` agar URL supplier tidak tampil di browser.
Draft/render terakhir bisa dilanjutkan dari halaman Motion Grafis
setelah reload. Bot Telegram Motion Grafis masih placeholder dan
belum disamakan dengan web.

## Video Faceless web
Alur disamakan dengan layanan Video Faceless supplier resmi
(`/faceless/...`, bukan scrape aset): pilih jenis konten (mengikuti
`GET /faceless/options`, cadangan Otomatis/Kata Motivasi/Fakta
Unik/Daftar/Tips & Cara/Cerita Singkat/Edukasi/Sejarah/Renungan),
tulis tema, durasi 30/60/120 detik, penulis naskah, suara narasi
Arnold/Hendra/Dewi/Ayu, dan mode visual Campur Stok (`mix`) atau
Hanya Media Saya (`only_mine`, wajib upload). Media sendiri maks
5/8/13 sesuai durasi (video maks 10 detik; foto maks 20 MB, video
maks 100 MB) dan kepemilikannya diverifikasi server. Naskah dibuat
gratis, revisi gratis terbatas, kredit baru dipotong saat render
disetujui, render gagal kredit kembali tepat sekali, hasil MP4
(stok visual per kalimat + suara narasi + teks per kata + musik
latar) + caption + hashtag masuk Riwayat/Aset Saya. Generate tidak memberi poin. Harga jual PIN MEDIA standar biaya supplier x1,40
dibulatkan ke 10 kredit (mulai 1.400/2.100/3.500 untuk penulis
standar; penulis Detail/Premium dan tambahan jenis bila ada tampil
sebelum naskah dibuat; harga final dikunci dari draft supplier).
Contoh jenis/suara bila disediakan opsi supplier diproksi lewat
`/api/web/faceless/sample` agar URL supplier tidak tampil. Draft/
render terakhir bisa dilanjutkan setelah reload; penggabungan akun
ikut memindah draft. Bot Telegram Faceless mengarahkan ke web
(saldo sama) dan belum menjalankan alur naskah/render di bot.

## Dompet: kredit atomik + ledger poin (dompet.py)
- Kredit khusus generate (1 kredit = Rp1); poin terpisah (1 poin = Rp1).
- Potong kredit/poin atomik (UPDATE bersyarat + BEGIN IMMEDIATE, WAL),
  anti race & double-submit; tiap mutasi ledger ber-`ref` unik (idempotent).
- Order dibuat di DB dan kredit dipotong sebelum generate Muller dimulai;
  gagal/timeout (env `ORDER_TIMEOUT_DETIK`, default 7200) refund tepat
  sekali; order belum tuntas dipulihkan saat restart.
- Referral: pengajak dapat poin 10% nilai top up rujukan; top up di-refund
  -> poin di-clawback. Royalti marketplace formula 80% sebagai poin.
  Generate video/gambar/musik/motion/faceless/remake/karakter tidak
  memberi poin; saldo poin lama tidak diubah.
- Tukar poin -> kredit 1:1. Cair rupiah minimal Rp50.000,
  status menunggu -> dibayar/ditolak (ditolak = poin kembali).

## UI poin, admin panel & top up QRIS (tahap 3)
- Bot: menu 🪙 POIN SAYA / perintah `/poin` — saldo poin, tukar poin ke
  kredit 1:1, ajukan cair rupiah (min Rp50.000), riwayat poin &
  pencairan. Profil kredit dan afiliasi menaut ke layar poin.
- Web: tab **Poin & Top Up** di Studio Web (saldo poin di header,
  tukar, cair, riwayat, tombol nominal top up bila QRIS aktif) lewat
  API `/api/web/points`, `/api/web/points/exchange`,
  `/api/web/points/payout`, `/api/web/topup`. `/api/web/points` juga
  memberi `link_referral_web` (`https://pinmedia.biz.id/?ref=<uid>`),
  `total_bawaan`, dan `pengajak_saya` (bool). Klaim referral web:
  `POST /api/web/referral/claim {ref}` (sesi + CSRF, rate limit) —
  hanya akun web baru ≤7 hari yang belum punya pengajak; akun bot
  tanpa `web_accounts` ditolak, self/siklus ditolak, klaim ulang
  idempotent tanpa ubah.
- Admin panel dasar: bot `/admin` dan tab **Admin** di web (khusus
  `ADMIN_IDS` Telegram atau email terverifikasi di env `ADMIN_EMAILS`;
  semua identitas pada uid gabungan diperiksa) — ringkasan
  saldo beredar, saldo teratas, order terbaru, pencairan menunggu
  (putuskan dibayar/ditolak, user dikabari), harga katalog tertahan
  >20% (setujui semua).
- Panel Admin web dirapikan: navigasi berkelompok Operasional
  (Ringkasan, Stok Supplier, Order & Pembayaran, Pengguna, Tiket
  Support) dan Keuangan (Harga & Margin, Pencairan Poin) dengan
  badge antrean; di mobile tampil chip navigasi horizontal yang bisa
  digeser (drawer burger tetap ada). Ringkasan menampilkan daftar
  **Perlu tindakan** (stok rendah/kritis, invoice menunggu/perlu cek,
  pencairan, tiket terbuka, harga tertahan, laporan moderasi) yang
  bisa diklik ke menunya, kartu KPI yang bisa diklik, status sistem
  (QRIS/OTP/Google/Jira/Turnstile/anti temp-mail), dan order per
  status sebagai chip. Toolbar **Muat ulang data** + waktu terakhir
  dimuat; pencarian lokal di Pengguna (nama/email/uid) dan Harga &
  Margin (model/tier); konfirmasi sebelum keputusan pencairan dan
  persetujuan harga tertahan.
- Stok supplier khusus admin (`stok_supplier.py`, web **Admin > Stok
  Supplier** + ringkasan bot `/admin`): saldo stok kredit generate di
  akun supplier internal, level aman/rendah (<5.000)/kritis (<1.000,
  ambang via env `SUPPLIER_STOCK_LOW_CREDITS` /
  `SUPPLIER_STOCK_CRITICAL_CREDITS`), peringatan + badge, tombol Cek
  Ulang, pemakaian 7/30 hari, dan riwayat snapshot (delta negatif =
  pemakaian, positif = top-up stok; dicatat saat panel admin dibuka
  dan setiap cek stok sebelum generate). Data stok hanya keluar lewat
  `GET /api/web/admin` (401 guest / 403 non-admin) — tidak pernah
  tampil ke user/guest.
- Penyesuaian kredit manual admin di web **Admin > Pengguna**
  (`POST /api/web/admin/credit-adjust`, khusus admin): tombol
  **Kredit…** per akun web/saldo teratas atau form berdasarkan uid
  (uid web negatif, uid bot positif) untuk tambah/kurangi kredit
  (jumlah negatif = kurangi, maks 10.000.000 per penyesuaian, alasan
  wajib). Ini bonus/koreksi/refund manual, **bukan top up berbayar**:
  tidak membuat invoice/baris topup dan tidak memicu poin referral
  10%. Tercatat di ledger kredit sebagai `Penyesuaian admin:
  <alasan> (admin uid <pelaku>)`, idempotent per `idempotency_key`
  (kirim ulang tidak menggandakan), pengurangan ditolak bila melebihi
  saldo (saldo tidak bisa negatif), dan uid yang tidak ada ditolak
  404 tanpa membuat user baru.
- Top up & paket QRIS otomatis (`pembayaran.py`): **nonaktif secara
  bawaan** sampai kredensial gateway diisi pemilik di `.env` server;
  selama belum aktif landing/dashboard/bot jujur menampilkan invoice
  manual. Provider utama **iPaymu** (QRIS 0,5% s.d. Rp100 ribu,
  0,7% di atasnya, settlement H+2 saat riset 17 Des 2026), cadangan
  **Duitku** (QRIS 0,7%, signatureVersion 2). QRIS mulai Rp10.000;
  Rp5.000 dan fallback lain memakai invoice manual 24 jam.
  Invoice QRIS berlaku 60 menit (env `QRIS_EXPIRY_MINUTES`), dicatat
  dulu dengan nominal/kredit/bonus paket terkunci + idempotency key,
  QR ditampilkan di web/bot, webhook `/webhook/ipaymu` atau
  `/webhook/duitku` diverifikasi tanda tangannya lalu status sukses
  dikonfirmasi server-to-server ke cek transaksi gateway sebelum
  kredit/paket/storage + poin referral 10% masuk tepat sekali dalam
  satu transaksi. Callback ganda aman; pembayaran terkonfirmasi
  setelah expiry lokal tetap diaktifkan; refund gateway ditandai
  untuk admin, tidak menarik kredit otomatis. Admin melihat status
  provider/mode/kredensial terisi (tanpa nilai), callback URL,
  menunggu/lunas/fee/perlu cek, dan tombol Cek Status Gateway;
  invoice QRIS tidak bisa disetujui manual dari tombol biasa.
  Panduan pendaftaran/aktivasi/tes: `PANDUAN-QRIS-OTOMATIS.md`.

## Tiket support + Jira opsional

- User login membuat tiket dari **Bantuan & Tiket**
  (`GET/POST /api/web/support-tickets`): kategori bug/generate/
  pembayaran/akun/poin/lainnya, judul, pesan, halaman internal, dan
  referensi order/invoice opsional yang diverifikasi milik user.
  Sesi + CSRF + honeypot + rate limit 5 tiket/jam/user dan
  idempotency key; password/OTP/API key yang tertulis disamarkan.
- Tiket lokal SQLite (`support_tickets`) adalah sumber utama. Admin
  mengelola status baru/diproses/selesai/ditutup dari
  **Admin > Tiket Support** (`POST /api/web/admin/support-ticket-update`).
  Penggabungan akun ikut memindah tiket.
- Jira Cloud hanya sinkronisasi internal opsional dan nonaktif sampai
  pemilik mengisi kredensial + `JIRA_ENABLED=1`. Tiket baru dibuatkan
  issue lewat `POST /rest/api/3/issue` (deskripsi ADF, Bug untuk
  kategori bug dan Task untuk support secara bawaan) di latar belakang;
  klaim atomik + key tersimpan mencegah issue dobel, kegagalan tampil
  sebagai kode aman di Admin dan bisa di-retry. Email pengguna tidak
  dikirim ke Jira kecuali `JIRA_INCLUDE_EMAIL=1`. Status Jira tidak
  disinkronkan dua arah; WhatsApp tetap jalur mendesak/guest.
- Deploy fitur ini wajib menyertakan file baru `jira_support.py`
  bersama `main.py` + `dashboard.py`; jangan timpa
  `.env`/`bot.db`/`storage/`.

## Dashboard sidebar semua menu (tahap 4, dashboard.py)
- Web dashboard sidebar seperti Muller, 22 menu: Dashboard, Studio
  Kreasi, Studio Karakter, Riwayat, Aset Saya, Posting Karya, Auto
  Post, AI Editing, Buat Prompt AI, Video Faceless, Remake Video,
  Motion Grafis, Gudang Prompt, Galeri Kreator, Kreator & Afiliasi,
  Top up & Langganan, Daftar Harga Model, Video Downloader,
  Kalodata (Coming Soon), Bantuan & Tiket, Developer API, Admin. Di HP sidebar jadi
  baris menu geser horizontal.
- Tema hitam hangat + gading + emas champagne, judul serif Fraunces,
  simple elegan mewah pro untuk pemula (landing + dashboard).
- Jalan di web: Dashboard ringkasan, Studio Kreasi (generate Muller),
  Studio Karakter/Video Faceless/Buat Prompt AI/Gudang Prompt
  (penyusun prompt -> Studio; Gudang Prompt berisi 320 prompt siap
  pakai dwibahasa Indonesia/Inggris di `gudang_prompt.py` — 40 per
  kategori Gambar/Video/Motion/Karakter/Produk/Iklan/Faceless/Musik,
  cari + filter kategori/jenis/bahasa + salin + pakai di Studio,
  endpoint guest `GET /api/web/gudang-prompt`), Riwayat, Aset Saya, Kreator &
  Afiliasi (poin/tukar/cair), Top up (QRIS bila gateway aktif),
  Daftar Harga Model (katalog Muller standar x1,40 /
  premium x1,30 auto-update,
  API `/api/web/catalog`), Admin (khusus admin).
- Segera hadir (jujur, belum aktif): Posting Karya, Auto Post,
  AI Editing, Remake Video, Motion Grafis web, Galeri Kreator,
  Kalodata (Coming Soon), Developer API,
  langganan bulanan.

## Landing awal seperti studio AI (header + hero + katalog)
- Tampilan awal mengikuti pola landing studio AI: header lengket
  logo + menu **Model AI / Fitur / Harga / Info** + tombol
  **Masuk** dan **Mulai Gratis** (menu disembunyikan di HP).
- Hero besar + prompt box contoh (chip Video sinematik / Konten
  jualan / Motion karakter / Gambar poster mengganti contoh prompt;
  tombol Generate di Web membuka daftar). Harga per model TIDAK
  ditampilkan di landing — tertulis harga terlihat di Studio
  sebelum generate.
- Katalog kartu model dengan badge brand (Kling, Omni Flash,
  Seedance, Wan, Veo, Grok, Motion Control, Nano Banana, GPT
  Image, Seedream) — tanpa harga per model di kartu; harga persis
  tampil di Studio/Daftar Harga Model setelah masuk. Teks/logo
  Muller tidak ditiru; tema
  tetap hitam hangat + gading + emas champagne.
- Seksi Fitur, Cara mulai 3 langkah, Harga top up
  Rp10.000/20.000/50.000 (Populer)/100.000/200.000/500.000
  (1 kredit = Rp1, aktif 180 hari), Paket bulanan Basic Gratis /
  Standar Rp75.000 (75.750 kredit, bonus 750, 5 GB) / Pro
  Rp299.000 Paling Dipilih (308.000 kredit, bonus 9.000, 20 GB) /
  Ultra Rp500.000 (530.000 kredit, bonus 30.000, 50 GB), kredit
  paket aktif 30 hari. QRIS otomatis siap kredensial gateway
  (iPaymu utama); sebelum kredensial/tes selesai, top up & paket
  lewat invoice manual admin. Poin referral
  10% tetap keunggulan. FAQ ringkas, footer dengan menu.
- Dashboard sidebar hanya tampil setelah masuk.

## SEO & indeks Google
- `GET /robots.txt` — izinkan halaman publik, blokir `/api/`, `/auth/`,
  `/webhook/`, `/health`; menunjuk ke sitemap.
- `GET /sitemap.xml` — URL kanonis `https://pinmedia.biz.id/` plus
  halaman legal publik `/syarat`, `/privasi`, `/refund`, `/kontak`
  (HTML mandiri hitam hangat/emas, tertaut dari footer landing;
  anchor/dashboard bukan URL terpisah, tidak dimasukkan). Isi legal
  mengikuti sistem nyata (1 kredit = Rp1, poin referral 10%, cair
  mulai Rp50.000, top up manual, QRIS dinyatakan belum aktif sampai
  gateway aktif — teksnya mengikuti `pembayaran.aktif()`, kontak
  WhatsApp 0856-4030-0109; noreply@pinmedia.biz.id bukan untuk
  balasan) tanpa nama pihak pemroses di balik layar.
- Landing: meta title/description, `robots index,follow`, canonical
  `https://pinmedia.biz.id/`, Open Graph + Twitter Card
  (`/og-image.svg` 1200x630), JSON-LD Organization + WebSite.
- `HEAD` didukung untuk crawler. Setelah deploy: daftarkan properti
  Domain `pinmedia.biz.id` di Google Search Console (verifikasi DNS
  TXT di Cloudflare), kirim sitemap `sitemap.xml`, minta indeks URL
  beranda lewat Inspeksi URL. Panduan lengkap:
  `zyawir-jasa/PANDUAN-SEARCH-CONSOLE.md`.

## Simulasi final diterapkan (landing clean + OTP + admin terpisah)
- Landing bersih clean seperti screenshot mobile: header logo +
  **Buka Studio** + burger menu, hero penuh beranimasi CSS (zoom,
  cahaya emas, partikel; tombol jeda/putar; mati saat reduced
  motion), prompt box (chip Video/Gambar/Musik), tombol besar
  **Mulai Buat** (prompt terbawa ke Studio), tiga keunggulan.
- Login seperti Muller: tombol **Lanjutkan dengan Google** di atas,
  pemisah "atau", **Pakai email / OTP** membuka tab **Masuk** /
  **Daftar Akun** (nama+email). OTP 6 angka dari
  `noreply@pinmedia.biz.id`, berlaku 10 menit, sekali pakai,
  maks 5x salah. API: `POST /api/web/otp/request`,
  `POST /api/web/otp/verify`. Kode bot Telegram tetap tersedia.
- Dashboard sidebar Muller untuk pengguna; konsol **Admin**
  terpisah lewat pengalih Pengguna/Admin (khusus admin): Ringkasan,
  Order & Pembayaran, Pencairan Poin, Harga & Margin (biaya Muller,
  markup, harga jual per model + harga tertahan), Stok Supplier
  (saldo stok, peringatan rendah/kritis, riwayat pemakaian),
  Tiket Support, Pengguna.
- Harga: standar x1,40, premium x1,30 dari biaya Muller,
  auto-update katalog; poin referral 10% + royalti marketplace 80%; generate tanpa poin.

## Isi lengkap seperti studio acuan (belum deploy per 2026-12-17)
- `fitur.py`: Posting Karya + jadwal Auto Post ke Galeri Kreator,
  profil sosial nyata (pengikut/mengikuti/like/komentar/simpan/
  laporan/moderasi), avatar/cover, AI Editing preset, downloader
  TikTok/Instagram Reels/Facebook Reels publik milik
  pengguna/berizin + file media langsung legal (YouTube sementara
  tidak tersedia, lihat bagian bawah; pernyataan hak wajib;
  tanpa cookies/login, konten privat, DRM/paywall, live, playlist, atau
  penghapusan watermark; maks 20 menit/1080p/100 MB web, 50 MB bot,
  10 video platform/jam; hasil masuk Riwayat & Aset Saya), Developer API PIN MEDIA
  (`/api/v1/models|balance|generate|status`, OpenAPI, kunci hash),
  invoice manual top up/paket + persetujuan admin, storage salinan
  hasil dengan kuota Basic 1 GB/Standar 5 GB/Pro 20 GB/Ultra 50 GB.
- Katalog web 81 model (26 gambar / 44 video / 9 motion / 2 musik,
  350 varian): semua slug supplier yang statusnya available di
  endpoint publik models+pricing, kecuali 3 model per-detik video
  acuan (total biaya bergantung panjang video acuan, harga jual
  tidak bisa dikunci; termasuk motion bermerek supplier). Suno &
  Qwen Voice Clone tidak ada slug-nya di endpoint, tidak dikarang.
  Harga jual tetap standar x1,40 / premium x1,30; nama/biaya
  supplier tidak tampil ke pengguna.
- Jujur belum aktif sebelum kredensial/tes gateway: QRIS otomatis; auto-post TikTok/Instagram/
  YouTube (butuh OAuth/API resmi), Kalodata (Coming Soon; API dan
  impor data belum dibuka), marketplace Dibeli.
- Deploy file berubah saja (termasuk `pembayaran.py`, `dompet.py`,
  `requirements.txt` untuk renderer QR `segno` bila QRIS diaktifkan).
  Jangan timpa `.env`/`bot.db`/`storage/`.

## Studio Karakter penuh
- Buat karakter dari upload foto (JPG/PNG/WEBP maks 20 MB, disimpan di
  storage PIN MEDIA sesuai kuota paket) atau prompt identitas saja:
  nama, peran, ciri wajib konsisten, gaya, outfit, latar, prompt.
  Karakter tersimpan per akun (maks 50) di `web_characters`; hasil
  sheet/variasi adalah order generate biasa yang ditautkan di
  `web_character_assets`, jadi Riwayat/Aset/storage/posting/refund/poin
  memakai jalur yang sama.
- Aksi: Character Sheet, Potret Utama, Variasi Pose, Variasi Ekspresi,
  Variasi Outfit, Ganti Latar, Face Swap, Background Swap, Outfit Swap,
  Swap Position & Pose. Swap wajib foto kedua. Model gambar katalog
  yang mendukung foto acuan (Nano Banana/GPT Image/Seedream), pilihan
  rasio/resolusi/jumlah 1-4, estimasi kredit sebelum generate.
- Harga dari katalog yang sama (standar x1,40 / premium x1,30,
  auto-update); seksi Studio Karakter juga tampil di Daftar Harga
  Model dengan harga mulai per aksi. Nama/biaya supplier tidak tampil.
- Karakter tersimpan bisa dipakai langsung ke Studio Gambar, Video
  (Omni Flash mode racik foto), dan Motion Control; foto lokal
  diunggah ulang sebagai acuan segar agar tidak bergantung media id
  lama. Hasil terbaik bisa dijadikan cover karakter.
- API: `GET /api/web/characters`, `POST /api/web/characters`,
  `POST /api/web/characters/upload|photo|update|delete|cover|generate|use`.
  Deploy file: `main.py`, `dashboard.py`, `fitur.py` (jangan timpa
  `.env`/`bot.db`/`storage/`).

## Studio Kreasi ala video studio (belum deploy)
- Tata letak satu kolom: tab **Gambar / Video / Motion / Audio**
  dengan jumlah model katalog nyata (saat ini 26/44/9/2 = 81),
  tombol **Model AI** membuka popup pilihan model kelas
  **Ekonomis** (standar x1,40) / **Premium** (x1,30) + cari model,
  ikon brand asli, harga mulai, tanda model terpilih.
- **3 slot referensi foto** selalu tampil; slot di luar batas mode
  nonaktif. Upload per slot (ketuk/drag-drop), preview, hapus,
  ganti; slot video/audio tampil sesuai mode. Urutan slot =
  urutan foto yang dikirim ke supplier.
- Toggle **Kirim hasil ke Telegram**: aktif hanya bila akun web
  sudah tersambung ke bot (uid Telegram). Pilihan disimpan per
  order (`orders.kirim_telegram`); hasil sukses dikirim bot
  @pinmediaai_bot tepat sekali (`telegram_terkirim`, klaim atomik,
  gagal kirim melepas klaim untuk dicoba lagi). Akun belum
  tersambung: toggle nonaktif + petunjuk sambung kode /web.
- Menu bawah HP: Beranda, Studio, Galeri, Aset, Profil, Menu.
- Deploy file: `main.py`, `dashboard.py`, `dompet.py`
  (+ `email_otp.py`/`fitur.py`/`katalog.py` bila belum ada di
  Altare). Jangan timpa `.env`/`bot.db`/`storage/`.

## Dropdown custom bertema PIN MEDIA (belum deploy)
- Semua `<select>` di dashboard (Studio Kreasi/Karakter, Riwayat,
  Aset, Posting, Auto Post, Buat Prompt, Faceless, Remake, Motion
  Grafis, Gudang Prompt, Galeri, Harga, Tiket, dan status tiket
  Admin yang dibuat dinamis) tidak lagi membuka popup bawaan
  HP/browser yang abu-abu dan font besar. Panel pilihan custom:
  hitam hangat, teks ivory, aksen emas champagne, font kecil
  ringkas, tanda centang emas pada pilihan aktif, chevron berputar.
- `<select>` asli tetap jadi sumber nilai (tersembunyi): `.value`,
  opsi yang diganti program, `disabled`, dan event `input`/`change`
  berperilaku sama seperti sebelumnya, jadi logika menu tidak
  berubah. Dropdown yang muncul belakangan terpasang otomatis.
- Aksesibel: `aria-haspopup=listbox`, panel `role=listbox/option`,
  keyboard panah/Home/End/PageUp/PageDown/Esc/Tab + ketik huruf
  (typeahead), klik label membuka panel, tutup saat klik luar,
  scroll halaman, atau ganti menu; panel membalik ke atas bila
  ruang bawah sempit. `color-scheme: dark` membuat kontrol native
  tersisa (mis. pemilih tanggal) ikut gelap.
- Deploy file: `dashboard.py` saja (+ README opsional). Jangan
  timpa `.env`/`bot.db`/`storage/`.

## Prompt Tool gratis pengganti Gudang Prompt (belum deploy)
- Menu **Gudang Prompt** diganti **Prompt Tool** (`#/prompt-tool`;
  hash lama `#/gudang-prompt` tetap membuka halaman yang sama).
  Tema sama hitam hangat/ivory/emas, semua dropdown custom
  PIN MEDIA, font kecil ringkas, Guest boleh memakai.
- **100% gratis dan lokal di browser**: menyusun prompt tidak
  memotong kredit user dan tidak memakai stok supplier. Kredit
  hanya terpakai bila user lanjut generate di Studio Kreasi
  (harga generate tampil di kartu/pilihan model).
- Tab: **Builder** (mode Gambar/Video, model tujuan dari katalog
  web yang sama dengan Studio, framework per mode, rasio/durasi
  mengikuti varian model, preset cepat, negative cepat, skor
  kelengkapan, prompt Indonesia + English, 3 variasi, tips per
  keluarga model, salin/simpan/unduh/pakai di Studio dengan model
  terpilih), **Alur Lengkap** (satu ide jadi 3 judul, 3 hook,
  prompt gambar, prompt video dari gambar, naskah per adegan
  bertimestamp 15/30/45/60 detik dengan visual + voiceover/dialog
  + teks layar, caption/hashtag/CTA, unduh paket .txt dan
  subtitle .srt), **Template 320** (koleksi prompt dwibahasa lama
  tetap ada, kini sebagai tab; bisa salin/pakai Studio/muat ke
  Builder), **Katalog Model** (cari + filter jenis/kelas dari
  katalog live), **Improve & Cek** (analisis 13 elemen, skor,
  saran, lengkapi otomatis), **Karakter** (kartu karakter
  terkunci ID/EN + 6 prompt pose + 2 adegan video), **Tersimpan**
  (localStorage perangkat ini, maks 60).
- Fokus gambar & video + naskah video; tidak ada copywriting
  umum/teks. Versi English memakai struktur Inggris lokal;
  istilah khusus dari ide user tetap perlu diperiksa user.
- File: `dashboard.py`, `main.py` (label landing + bot),
  `README.md`. `gudang_prompt.py` tetap wajib (data Template 320
  lewat `GET /api/web/gudang-prompt`). Jangan timpa
  `.env`/`bot.db`/`storage/`.

## Remake Video generate langsung (belum deploy)
- Halaman **Remake Video** (`#/remake-video`) bukan composer prompt
  lagi: upload video acuan wajib (MP4/WEBM/MOV maks 100 MB, batas
  detik mengikuti mode model) + foto karakter/produk target sesuai
  batas model (maks 3 slot), pernyataan hak milik/izin, jenis
  remake (karakter/gaya/latar/gerakan), pilihan model katalog yang
  mode-nya benar-benar menerima video acuan (Omni Flash reference,
  Motion Control, Wan Motion, Extend, video-ke-video lain), mode,
  rasio, durasi, resolusi, jumlah hasil 1-4, prompt final yang bisa
  disusun otomatis lalu diedit, negative prompt, dan toggle kirim
  hasil ke Telegram bila akun bot terhubung.
- Harga dan saldo tampil sebelum generate; Guest bisa melihat
  model/harga, upload dan generate wajib login. Endpoint khusus
  `POST /api/web/remake/generate` memvalidasi hak, model video,
  mode wajib-video, dan video acuan, lalu memakai jalur
  `web_generate` yang sama dengan Studio (harga server dari
  katalog standar x1,40/premium x1,30, potong saldo atomik,
  idempotency anti dobel, cek stok supplier, kepemilikan media).
  Order dicatat `source=web-remake`.
- Hasil dipantau dan tampil langsung di halaman Remake (video,
  buka/unduh, posting/aset), riwayat khusus Remake tampil di
  halaman yang sama dan tetap masuk Riwayat/Aset Saya umum.
  Render gagal/timeout di-refund tepat sekali oleh dompet dan
  status riwayat menyatakan kredit sudah kembali. Bila pricing
  supplier hanya memberi varian default untuk model bermode
  reference/v2v, varian default durasi/resolusi yang sama dipakai
  sebagai dasar harga agar estimasi UI dan potongan server sama.
- Deploy file: `main.py`, `dashboard.py`, `katalog.py`
  (+ README opsional). Jangan timpa `.env`/`bot.db`/`storage/`.

## Gudang Prompt Pribadi (belum deploy)
- Menu terpisah **Gudang Prompt Pribadi** (`#/gudang-prompt-pribadi`,
  badge Akun) untuk simpan prompt milik akun sendiri di server,
  terpisah dari **Prompt Tool** gratis/template 320 untuk semua
  orang. Guest tidak bisa membuka; hanya pemilik akun yang bisa
  membaca/mengubah barisnya (tabel `web_prompt_pribadi`).
- CRUD lengkap: simpan baru, edit, hapus (konfirmasi), cari
  judul/isi, filter jenis, favorit saja, urut favorit/terbaru/
  judul, tandai favorit, salin, dan **Pakai di Studio** membawa
  prompt + model tujuan + rasio. Field: judul, isi (maks 10.000
  karakter), jenis gambar/video/musik/motion/naskah/lainnya,
  model opsional dari katalog, rasio opsional, favorit.
  Maks 500 prompt per akun; gratis tanpa kredit.
- Tombol **Simpan** di Prompt Tool (Builder/Alur/Improve/
  Karakter): bila login masuk ke Gudang Prompt Pribadi akun;
  Guest tetap tersimpan di perangkat (tab Tersimpan) dengan
  catatan login untuk simpan ke akun.
- API: `GET /api/web/prompt-pribadi?q=&jenis=&favorit=1`,
  `POST /api/web/prompt-pribadi` (+`/update`, `/delete`,
  `/favorite`), login + CSRF, rate limit ubah 240/jam/akun.
  Gabung akun memindah gudang prompt ke akun tujuan.
- Uji lokal 18 Des: unit 16/16 PASS (buat/daftar isolasi antar
  akun/cari/filter favorit/ubah-hapus orang lain 404/validasi/
  gabung akun memindah), HTTP lokal PASS (Guest 401, tanpa CSRF
  403, register lalu buat/cari/ubah/favorit/hapus), py_compile
  OK, node --check script dashboard OK, semua ID pmGp terhubung.
- Deploy file: `main.py`, `dashboard.py` (+ README opsional),
  gabung satu restart antrean di atas. Jangan timpa
  `.env`/`bot.db`/`storage/`. Belum deploy, jelaskan dulu.

## Marketplace Galeri Kreator — formula terkunci (belum deploy)
- Kreator saat Posting Karya memilih **Gratis** (prompt + panduan
  terbuka) atau **Berbayar** (harga 100-1.000.000 kredit, prompt +
  panduan terkunci; server tidak mengirim isi formula sebelum unlock).
  Kategori: Affiliate, Reguler, Karakter, Motion, Produk, Edukasi,
  Lainnya. Galeri punya filter gratis/berbayar/kategori dan urut
  terlaris/harga.
- Pembeli membayar kredit sekali untuk unlock, salin prompt, dan
  1-Click Remix ke Studio; pembelian otomatis tersimpan dan tampil
  di Profil > Dibeli. Pembelian ulang tidak memotong lagi.
- Pembagian: **kreator 80% royalti poin, PIN MEDIA 20%** biaya
  platform. Poin royalti bisa ditukar kredit 1:1 atau dicairkan
  mulai Rp50.000 sesuai aturan poin.
- Formula yang sudah dibeli tidak bisa diubah harga/isinnya atau
  dihapus kreator. Admin melihat pembelian formula, dapat refund
  pembeli tepat sekali (kredit kembali, royalti poin ditarik), dan
  moderasi sembunyikan karya sekaligus refund semua pembeli paid.
- API: `POST /api/web/formula/buy`, `GET /api/web/my-purchases`;
  posting menerima `formula_prompt/guide/harga/kategori`.
  Gabung akun memindah pembelian/penjualan.
- Deploy file: `main.py`, `dashboard.py`, `fitur.py`, `README.md`.
  Jangan timpa `.env`/`bot.db`/`storage/`. Belum deploy.

## Studio Kreasi sederhana (belum deploy)
- Tampilan dirapikan jadi satu panel ringkas ala template studio:
  tab Gambar/Video/Motion/Audio, lalu berurutan **Prompt -> Model
  -> Mode + referensi -> Pengaturan (Rasio/Durasi/Resolusi/Jumlah)
  -> Harga + Generate -> Hasil**. Tidak ada lagi kartu bertumpuk;
  seksi dipisah garis tipis emas, tema hitam hangat/ivory/emas
  PIN MEDIA, font kecil.
- Semua ID dan logika lama dipertahankan (popup model
  Ekonomis/Premium + cari, 3 slot foto, slot video/audio sesuai
  mode, dropdown custom, toggle Telegram, estimasi harga, saldo,
  guest "Masuk untuk Generate", hasil ke Riwayat/Aset Saya).
- Deploy file: `dashboard.py` saja (+ README opsional), gabung
  satu restart antrean lain. Jangan timpa `.env`/`bot.db`/`storage/`.

## Studio Kreasi elemen lengkap (belum deploy)
- Layout dua kolom desktop: form kiri, **Hasil Render + Riwayat
  Hasil Render** kanan; HP menumpuk form -> hasil -> riwayat.
  Tab Gambar/Video/Motion/Audio dengan jumlah model, shortcut
  Prompt Tool di label prompt.
- Filter model **Semua/Ekonomis/Premium** + cari di form dan
  **Galeri Model**: kartu model berisi kategori, badge
  Premium/Ekonomis/Low Price, deskripsi, kebutuhan input
  (foto/video/audio acuan), durasi, rentang harga, tombol Pilih;
  model aktif berbingkai emas.
- Referensi foto/video/audio dari **Upload lokal, Dari Aset Saya,
  atau URL** (video juga link publik TikTok/Instagram
  Reels/Facebook Reels milik user/berizin, pernyataan hak wajib;
  link YouTube sementara tidak tersedia, unggah file-nya;
  privat/DRM/paywall tidak dilewati). Endpoint
  `POST /api/web/reference/import` memverifikasi kepemilikan aset,
  jenis/ukuran media, mengunggah ulang ke supplier, dan mencatat
  kepemilikan media seperti upload lokal.
- Tab Audio: mode Simple/Custom (lirik), judul lagu, gaya musik,
  vokal Wanita/Pria/Instrumental, tombol Acak ide; semuanya
  disusun ke prompt model audio yang tersedia (bukan model baru).
- Footer form: **Biaya Render** + toggle Kirim hasil ke Telegram
  + **Generate Sekarang**. Hasil tampil dengan metadata
  model/harga/waktu/prompt dan aksi **Gunakan Kembali, Salin
  Prompt, Unduh HD, Jual Template** (ke Posting Karya berbayar,
  royalti 80:20), **Perbesar**.
- Riwayat Hasil Render di halaman Studio: filter
  Semua/Video/Gambar/Audio, jumlah hasil, Segarkan, Buka Aset
  Saya, thumbnail + status/harga/waktu relatif; klik thumbnail
  memuat hasil + aksi di panel Hasil Render.
- Deploy file: `dashboard.py`, `main.py`, `README.md`. Gabung
  satu restart antrean lain. Jangan timpa `.env`/`bot.db`/`storage/`.

## Tipografi & warna nyaman mata (belum deploy)
- Seluruh UI memakai sans-serif kecil bersih (Plus Jakarta Sans/Inter/
  system-ui): isi dashboard 14px desktop dan 13,5px mobile, menu
  14px, label sekunder minimal 12px, badge 10px, input mobile 16px.
  Serif hanya aksen logo/hero; judul menu, kartu, Studio, Admin,
  Galeri, Prompt Tool, dan profil tidak lagi serif.
- Palet hitam hangat `#100e0b`, permukaan `#171410`/`#1e1a15`,
  ivory `#f4eee1`, teks sekunder `#c6b99f`, emas `#dab96f`, emas
  terang `#eed49c`, teks di atas emas `#211806`. Kontras teks utama
  >13:1, sekunder >8:1, emas >8:1, dan teks gelap di atas emas
  >8:1 pada permukaan utama.
- Landing, drawer, katalog, harga, FAQ, dashboard semua menu,
  dropdown, popup, Studio, Admin, dan halaman legal memakai sistem
  yang sama. Target sentuh mobile utama 44px, fokus keyboard emas
  terang, placeholder terbaca, `prefers-reduced-motion`, dan
  `forced-colors` didukung.
- Deploy file: `dashboard.py`, `main.py`, `README.md`. Gabung satu
  restart antrean lain. Jangan timpa `.env`/`bot.db`/`storage/`.
  Belum deploy, jelaskan dulu.

## Gap Muller tanpa campur tangan pemilik (belum deploy)
- **Bahan media asli formula**: Posting Karya memilih maks 5 karya
  berhasil milik sendiri sebagai bahan template. Formula gratis/
  sudah unlock menampilkan pratinjau Foto/Video/Audio #n; formula
  berbayar terkunci hanya menampilkan jumlah bahan (URL/order_id
  tidak dikirim server). Formula terjual tidak bisa mengubah bahan.
- **Badge verifikasi kreator**: hanya Admin yang memberi/mencabut
  (Admin > Pengguna > Beri badge); tampil di Galeri, profil kreator,
  dan komentar. Gabung akun mempertahankan badge.
- **Potong media**: Studio + Remake punya "mulai dari detik" untuk
  video/audio referensi; API/MCP menerima `video_start`/`audio_start`
  0–3600 detik dan meneruskannya ke supplier.
- **Start/End Frame**: mode f2f berlabel Start Frame → End Frame,
  slot 1 Start Frame dan slot 2 End Frame; start_frame/end_frame
  berlabel eksplisit di mode dan slot.
- **Queue/deadline/progress**: order menyimpan deadline (batas
  timeout), queue_ahead, progress, supplier_status dari supplier
  bila tersedia; tanpa data supplier antrean diperkirakan lokal dari
  order terbuka sebelumnya. Status web/API/MCP + polling Studio
  menampilkannya.
- **Ledger rinci**: `GET /api/web/ledger` dan `GET /api/v1/ledger`
  (`jenis=kredit|poin`, `limit`, cursor `before_id`) berisi jumlah,
  keterangan, ref, waktu, saldo_setelah. Panel Developer API
  menampilkan ledger akun.
- **Webhook**: `POST /api/v1/webhooks` (atau panel Developer API),
  event order.succeeded/order.failed, secret tampil sekali, header
  X-Pinmedia-Signature `sha256=HMAC(secret, timestamp + "." + body)`,
  retry terjadwal sampai ±19 jam, delivery tepat sekali per
  webhook/event/order, tombol Tes + Cabut. URL wajib HTTPS publik,
  redirect tidak diikuti.
- **IP allowlist API key**: opsional saat membuat key, maks 20
  IP/CIDR IPv4/IPv6; key ber-allowlist menolak IP di luar daftar
  (REST + MCP). Catatan: IP klien dari Cloudflare; akses langsung
  origin tetap risiko lama.
- **Upload link sekali pakai**: `POST /api/v1/upload-links`
  {kind image/video/audio, expires_minutes 5–60} memberi halaman
  `/upload/<token>` + `PUT /api/v1/upload/<token>` file mentah.
  Token di-hash, klaim atomik, sniff isi harus cocok jenis, batas
  foto 20 MB/video 100 MB/audio 50 MB, hasil media_id tercatat
  milik pembuat link. Gagal supplier = link bisa dicoba lagi
  sebelum kedaluwarsa.
- **MCP dasar**: `POST /mcp` JSON-RPC 2.0 Bearer API key yang sama
  (initialize, ping, tools/list, tools/call). Tool: list_models,
  get_balance, generate, get_order_status, get_ledger,
  create_upload_link. Bukan transport SSE/sampling penuh.
- Tidak termasuk batch ini: aktivasi QRIS, Kalodata, Suno,
  auto-post eksternal.
- Deploy file: `main.py`, `dashboard.py`, `fitur.py`, `dompet.py`,
  `katalog.py`, `README.md`. Gabung satu restart antrean Studio/
  font. Jangan timpa `.env`/`bot.db`/`storage/`. Belum deploy,
  jelaskan dulu ke rendi.

## Perbaikan Video Downloader yt-dlp (deploy ulang menunggu persetujuan, 18 Des 2026)
- Akar error `Downloader platform belum tersedia di server`: kode lama
  hanya menjalankan executable `yt-dlp` dari PATH. Di Altare paket bisa
  terpasang oleh startup `pip install -r requirements.txt` ke user-site,
  tetapi folder script pip belum tentu masuk PATH proses web.
- `fitur.py` kini mencari berurutan: `YT_DLP_BIN` eksplisit pemilik,
  executable `yt-dlp` di PATH, lalu modul Python
  `sys.executable -m yt_dlp`. Jadi Downloader tetap jalan selama paket
  dari requirements terpasang, walau script console tidak terlihat PATH.
- `requirements.txt` dipin `yt-dlp[default]==2026.12.12` untuk Python
  >=3.11 agar komponen EJS YouTube ikut terpasang; Python <3.11 tetap
  memakai `yt-dlp>=2025.1.1`. Tidak ada unduhan/instalasi kode saat
  runtime dan tidak ada remote component yang diambil diam-diam.
- Bila Deno/Node/QuickJS/Bun tersedia di server, runtime JS itu
  diaktifkan eksplisit untuk yt-dlp. Bila ffmpeg tersedia, format
  video+audio terpisah digabung ke MP4; tanpa ffmpeg tetap memakai
  format progresif MP4/terbaik <=1080p seperti sebelumnya.
- Deploy perbaikan ini saja: upload `fitur.py` + `requirements.txt`
  (README opsional), restart satu kali agar startup memasang
  requirements, lalu uji satu link YouTube publik milik sendiri/berizin
  setelah login. Jangan timpa `.env`, `bot.db`, atau `storage/`.
- Audit lanjutan setelah deploy pertama masih error: jalur error lama
  hanya punya tiga titik (env `YT_DLP_BIN` salah langsung gagal,
  executable+modul tidak ditemukan, atau proses gagal start), tetapi
  semuanya menampilkan pesan sama sehingga penyebab server tidak bisa
  dibedakan. Resolver `2026-12-18.2` kini mencoba berurutan env valid,
  executable PATH, folder script pip/user-site/virtualenv, modul
  Python proses web, lalu paket `yt_dlp` di site-packages baku
  (termasuk Python minor berbeda) lewat `PYTHONPATH` terbatas.
  `YT_DLP_BIN` salah tidak lagi memblokir fallback; binary/wrapper
  yang gagal start (termasuk rc 126/127/no module) lanjut ke kandidat
  berikutnya. Tidak ada shell, instalasi runtime, atau unduhan kode.
- Diagnostik aman khusus Admin > Ringkasan > Status sistem: siap/belum,
  metode, versi yt-dlp, kode `OK`/`DL-ENV-TIDAK-VALID`/
  `DL-TIDAK-DITEMUKAN`/`DL-GAGAL-JALAN`, resolver version, Python,
  env terkonfigurasi/valid, PATH/script/modul/paket, ffmpeg, runtime
  JS, dan peringatan. Nilai env dan path server tidak ditampilkan.
  Probe `--version` di-cache 60 detik. Error user kini menyertakan
  kode yang sama. Bila resolver version di Admin bukan
  `2026-12-18.2`, `fitur.py` live masih lama/cache/deploy belum
  benar-benar mengganti file.
- Deploy ulang perbaikan lanjutan: upload `fitur.py`, `main.py`,
  `dashboard.py` (README opsional), restart satu kali. Requirements
  tidak berubah pada batch lanjutan ini. Jangan timpa `.env`,
  `bot.db`, atau `storage/`. Setelah live cek Admin > Ringkasan
  Downloader SIAP + resolver `2026-12-18.2`, lalu uji satu link
  YouTube publik milik sendiri/berizin dan pastikan hasil masuk
  Riwayat & Aset Saya.

## Perbaikan katalog Omni Flash V7 + model mati (belum deploy, 18 Des 2026)
- Audit live: slug supplier `omni-flash-v7` sebenarnya **available**
  (mode `default` saja, teks/1 foto, rasio 9:16/16:9, 720p,
  10 detik biaya 400 -> jual 560, 15 detik biaya 500 -> jual 700).
  Di PIN MEDIA tampil 560 tetapi "varian sedang tidak tersedia"
  dan pilihan Resolusi hilang: cache katalog di server memuat
  varian mati seed (tanpa resolusi) dari sinkron saat pricing
  model ini belum ada/harga null, lalu status basi itu bertahan
  karena loop sinkron tidur TTL penuh setelah cache-hit dan
  restart tidak memaksa sinkron segar.
- `katalog.py`: metadata fallback `m_omniv7` kini persis supplier
  (default, 0-1 foto, 9:16/16:9, 720p) menggantikan fallback
  generik t2v/i2v/f2f/r2v/v2v; sinkron paksa sekali saat proses
  start; jeda loop mengikuti sisa TTL (gagal jaringan coba lagi
  5 menit, cache lama tetap dipakai); slug yang hilang dari
  `/models` pada sinkron cakupan luas ditandai unavailable;
  `tersedia_model()`/`harga_mulai()` baru; `harga_termurah()`
  hanya dari varian tersedia; kunci katalog jadi RLock
  (info_harga/pilih_varian memanggil varian() di dalam kunci).
- Model yang semua variannya mati kini **disembunyikan jujur**:
  hilang dari katalog publik web/API dan Studio Karakter,
  daftar harga bot, dan label tombol bot ("· tidak tersedia"
  tanpa angka); dashboard menyaring katalog klien, `hargaMulai`
  tidak lagi jatuh ke harga seed, dan estimasi Studio/Karakter/
  Remake tidak menampilkan angka harga untuk varian mati.
  Admin tetap melihat semua model di Harga & Margin dengan flag
  `tersedia`.
- Verifikasi lokal mock: fallback metadata Omni V7 benar; cache
  basi mati -> harga_mulai 0; sinkron mock pricing+models ->
  10dtk/720p 560 tersedia dan 15dtk 700 tersedia,
  pilih_varian persis; pricing hilang -> mati jujur; jeda TTL
  benar; katalog publik Omni hidup tampil 560/700 dan mati
  hilang (81 -> 80 pada mock), semua harga tampil >0; label bot
  mati tanpa angka. py_compile + node --check dashboard OK.
  Generate berbayar sungguhan belum diuji.
- Deploy bila rendi setuju: upload `katalog.py`, `main.py`,
  `dashboard.py` (README opsional), restart satu kali (sinkron
  katalog segar jalan saat start), jangan timpa `.env`/`bot.db`/
  `storage/`/`katalog_cache.json`. Setelah live cek Studio
  Kreasi Omni Flash V7: mode Teks/foto, rasio 9:16, durasi
  10/15, resolusi 720p, biaya 560/700, tombol Generate aktif;
  model yang memang mati di supplier tidak tampil di katalog.

## Pembaruan 18 Des 2026 — Layout mobile Panel Admin tidak melebar
- Video rendi: semua tab Admin melebar horizontal, teks/kartu/form
  terpotong kanan, chip menu dan baris pengguna tidak muat.
  Penyebab utama: `.pm-main` Admin adalah flex item kolom dengan
  `margin-inline:auto` tanpa width eksplisit, sehingga lebarnya
  mengikuti konten terpanjang (URL callback, email, baris user).
  Chip aktif juga memakai `scrollIntoView` yang ikut menggeser
  halaman menyamping.
- Perbaikan `dashboard.py`: lebar Admin dikunci 100% viewport,
  `overflow-x:clip` di main, teks/URL/email panjang wrap, grid
  KPI `minmax(0,1fr)` (2 kolom HP, 1 kolom <=380px), toolbar
  stack, form Pengguna stack, tombol aksi pengguna jadi baris
  flex wrap, chip stat/alert/invoice/tiket wrap, dan hanya chip
  menu yang scroll horizontal terkendali (`overscroll-behavior-x:
  contain`). Scroll chip aktif kini hanya mengubah `scrollLeft`
  nav chip, bukan halaman.
- Verifikasi harness data Admin panjang (URL/email/pesan tanpa
  spasi) lebar 360px dan 320px, 7 tab (Ringkasan, Stok Supplier,
  Order & Pembayaran, Pengguna, Tiket Support, Harga & Margin,
  Pencairan Poin): document/body/main/panel scrollWidth sama
  dengan clientWidth, nol elemen melewati tepi kanan di luar nav
  chip, screenshot atas+bawah rapi. py_compile + node --check
  2 script dashboard PASS.
- Deploy bila rendi setuju: upload `dashboard.py` (+ README
  opsional), restart satu kali. Jangan timpa `.env`, `bot.db`,
  atau `storage/`. Setelah live cek HP semua tab Admin: tidak
  bisa digeser menyamping, chip menu tetap bisa digeser sendiri.

## YouTube Downloader sementara tidak tersedia (belum deploy, 18 Des 2026)
- YouTube tetap menolak alamat server Altare dan meminta verifikasi
  login khusus, termasuk setelah `--force-ipv4`. Keputusan: YouTube
  ditandai sementara tidak tersedia; cookies/akun login tidak dipakai
  untuk melewatinya. TikTok, Instagram Reels, Facebook Reels, dan
  tautan file media langsung tetap jalan.
- `fitur.py`: flag terpusat `_PLATFORM_NONAKTIF_SEMENTARA`
  (`youtube`) + `pesan_platform_nonaktif()`. Semua jalur yang memakai
  `deteksi_platform_downloader` (Downloader web/bot, referensi Studio
  dari URL) menolak link YouTube/Shorts/youtu.be/subdomain YouTube
  sebelum yt-dlp dicoba, dengan pesan jujur + saran unduh dari
  YouTube Studio lalu unggah file. `status_downloader_admin`
  melaporkan `platform_aktif`/`platform_nonaktif`.
- UI web (`dashboard.py`): badge "YouTube sementara tidak tersedia"
  di halaman Video Downloader, penjelasan di panel, placeholder
  tanpa YouTube, cek dini hostname YouTube di JS sebelum kirim ke
  server, placeholder/bantuan referensi URL tanpa YouTube, dan
  diagnostik Admin menampilkan platform aktif/nonaktif.
- Bot (`main.py`): tombol menu tanpa YOUTUBE, layar Download
  menandai YouTube/Shorts sementara tidak tersedia, teks Video ke
  Prompt dan Klip YouTube jujur, dan Syarat layanan bagian Video
  Downloader disesuaikan.
- Mengaktifkan lagi nanti: hapus entri `youtube` dari
  `_PLATFORM_NONAKTIF_SEMENTARA`, kembalikan teks UI/bot, lalu uji
  satu link YouTube publik milik sendiri/berizin. Label order lama
  `downloader_youtube` di katalog tetap ada untuk riwayat.
- Deploy bila rendi setuju: upload `fitur.py`, `main.py`,
  `dashboard.py` (+ README opsional), restart satu kali. Jangan
  timpa `.env`/`bot.db`/`storage/`. Setelah live cek: link YouTube
  ditolak dengan pesan sementara tidak tersedia (tanpa proses
  unduh), link TikTok/Reels publik berizin tetap bisa diunduh,
  dan Admin > Ringkasan menampilkan platform nonaktif youtube.

## Animasi proses render (belum deploy, 18 Des 2026)
- Studio Kreasi, Studio Karakter, Motion Grafis, Video Faceless,
  dan Remake Video memakai komponen proses yang sama: cincin
  dan bar emas beranimasi, angka persen diam di tengah cincin
  (tidak ikut berputar), tahap Antrean → Menyiapkan → Render →
  Menyelesaikan, dan status diperbarui dari polling order.
- Persen hanya tampil bila supplier mengirim `progress`; tanpa
  persen bar bergerak tak tentu dan teksnya jujur menyebut persen
  belum dikirim supplier. Antrean dan batas waktu sistem tampil
  hanya bila datanya ada. Estimasi menit tidak dikarang.
- `prefers-reduced-motion` mematikan animasi; layout mobile
  390px teruji screenshot tanpa overflow.
- Deploy bila rendi setuju: upload `dashboard.py` (+ README
  opsional), restart satu kali. Jangan timpa `.env`, `bot.db`,
  atau `storage/`. Setelah live generate ekonomis dan cek bar
  bergerak lalu hilang saat hasil tampil.

## Istilah tampilan PIN MEDIA (18 Des 2026)
Semua tampilan user web, bot Telegram, legal/FAQ, dan Admin memakai
istilah PIN MEDIA / sistem render / stok render. Nama layanan render
internal dan kata supplier tidak ditampilkan; label, deskripsi model,
opsi Faceless, dan pesan error dinamis dibersihkan lewat
`katalog.teks_tampil()`. Menu Admin menjadi **Stok Render**
(`#/admin/stok-render`). Nama variabel, kolom database, endpoint, dan
dokumentasi internal tidak berubah.

## Perbaikan audit visual, Galeri, dan form mobile (18 Des 2026, belum deploy)

- Textarea Motion/Faceless kini lebar penuh; placeholder panjang dipersingkat.
- Riwayat Remake mengambil order langsung dari server; prompt masuk hanya muncul pada HTTP 401 terkonfirmasi.
- Link referral akun web negatif tampil sebagai `?ref=PMW<abs(uid)>`; link lama `?ref=-2` tetap diterima.
- Baris Status Admin hanya tampil untuk admin aktif; instruksi konfigurasi server tidak tampil ke user biasa.
- Dropdown Studio menghitung ruang atas/bawah, flip bila perlu, tidak tertutup oleh scroll halaman, dan mengikuti tombol selama masih terlihat.
- Video Galeri/Aset/Riwayat memakai rasio asli (9:16/1:1/16:9), `object-fit:contain`, lazy metadata/poster dekat viewport, dan overlay Putar; tidak semua video buffering sekaligus.
- Status/jenis/kategori Inggris mentah diterjemahkan; duplikasi deskripsi/harga model dikurangi; label Faceless `fakta_unik` tampil “Fakta Unik”.
- Galeri: filter Diikuti dicek server, pencarian per awal kata (`Ali` tidak kena `kualitas`), empty state spesifik + Reset, filter mobile 2 kolom, profil kreator kaya tanpa duplikasi kartu/tombol Ikuti.
- Detail Formula tertutup default dan menampilkan model, rasio, durasi, resolusi, mode, harga generate asli. Metadata rasio/durasi/resolusi/mode kini disimpan pada order baru; order lama yang tidak tercatat ditandai jujur.
- Salin Prompt memberi toast. Remix membawa prompt, model, mode, rasio/durasi/resolusi, dan bahan foto/video/audio yang berhak diakses; bahan formula berbayar terkunci tidak bisa diimpor sebelum unlock.
- Semua form mobile stack 100%: `.pm-main` dikunci selebar viewport, grid form satu kolom, input/select/dropdown/textarea tidak overflow. Filter Galeri tetap ringkas 2 kolom.
- File deploy batch gabungan: `dashboard.py`, `main.py`, `fitur.py`, `dompet.py`, `katalog.py`, `stok_supplier.py`, `README.md`; restart sekali. Jangan timpa `.env`, `bot.db`, `storage/`.
- Uji lokal: py_compile, node --check script dashboard, backend Galeri/referral/Remix, screenshot mobile 390px dan desktop 1365px. Belum deploy sebelum persetujuan user.

## Animasi upload video (18 Des 2026, belum deploy)

- Semua upload file video web memakai animasi yang sama: cincin emas
  berputar, ikon video naik-turun, garis progres emas, angka persen
  diam (tidak ikut berputar), lalu centang emas saat selesai.
- Berlaku di Studio Kreasi, Motion Grafis, Video Faceless, Remake
  Video, impor video referensi URL/Aset/formula, dan halaman upload
  link sekali pakai. Upload foto/audio tidak berubah.
- Persen file lokal berasal dari progres byte asli
  `XMLHttpRequest.upload.onprogress`; setelah byte terkirim teks
  berubah menjadi memproses di server sampai respons selesai.
  Impor URL/Aset/formula tidak mengarang persen: garis bergerak tak
  tentu dan persen tampil `—` sampai selesai.
- Error menampilkan keadaan gagal dan pesan server; sukses hilang
  otomatis setelah centang tampil. `prefers-reduced-motion`
  mematikan animasi. Layout mobile memakai cincin lebih kecil.
- Deploy bila rendi setuju: upload `dashboard.py`, `main.py`, dan
  `README.md`, restart satu kali. Jangan timpa `.env`, `bot.db`,
  atau `storage/`.

## Upscale Video (19 Des 2026, belum deploy)

- Model web `m_vupscale` (video-upscaler-v13): jernihkan 1 video
  maks 60 detik jadi 1080p/2K/4K, tanpa prompt, isi & gerakan
  tetap. Muncul di Studio Kreasi tab Video, katalog/Daftar Harga,
  dan kartu AI Editing "Upscale video". Tidak masuk daftar Remake.
- Harga per detik margin standar x1,40: 1080p 240 kredit/detik
  (biaya 170), 2K 490/detik (350), 4K 980/detik (700). Total =
  tarif x detik video dibulatkan ke atas (min 1 detik), dihitung
  server dari durasi upload tercatat; durasi belum tercatat atau
  video >60 detik ditolak tanpa potong kredit. Estimasi UI sama.
- Hasil masuk Riwayat/Aset Saya seperti generate web lain; gagal
  mulai/render/timeout refund tepat sekali lewat dompet. Bot menu
  Perjelas Video mengarahkan ke web (tidak lagi menagih flat).
- Deploy bila rendi setuju: upload `katalog.py`, `main.py`,
  `dashboard.py`, `README.md`, restart satu kali. Jangan timpa
  `.env`, `bot.db`, atau `storage/`. Model baru memaksa sinkron
  katalog saat start agar varian resolusi termuat.
