# Panduan OTP Email PIN MEDIA AI

Pengirim resmi: **PIN MEDIA AI <noreply@pinmedia.biz.id>**. Kode OTP 6 angka
berlaku 10 menit, sekali pakai, maks 5x salah, jeda kirim ulang 60 detik,
dan dibatasi rate-limit per email/IP.

> **Password / API key SMTP tidak pernah dikirim lewat chat.** Nilai itu
> hanya ditempel sendiri oleh pemilik di file `.env` server Altare.

## 1. Pilih penyedia SMTP

Pilih satu yang mendukung domain sendiri. Contoh jalur umum (cek harga dan
syarat terbaru di situs penyedia sebelum daftar):

| Penyedia | Cocok untuk | Catatan |
|---|---|---|
| Brevo | Mulai cepat, ada paket gratis | Verifikasi domain + DKIM dari dashboard |
| Resend | Developer, API key jadi password SMTP | Verifikasi domain, region terdekat |
| Amazon SES | Volume besar, murah | Perlu keluar dari sandbox |
| Zoho Mail / Google Workspace | Sekalian mailbox resmi | Pakai app password bila tersedia |

Buat identitas/domain `pinmedia.biz.id` di penyedia, lalu buat kredensial
SMTP khusus aplikasi ini (jangan pakai password akun utama bila penyedia
menyediakan API key / app password).

## 2. Pasang DNS di Cloudflare (SPF, DKIM, DMARC)

Semua record dibuat di Cloudflare untuk domain `pinmedia.biz.id`, mode
**DNS only** untuk record email.

### SPF (TXT di `@`)

Satu domain hanya boleh punya **satu** record SPF. Gabungkan semua pengirim
dalam satu baris. Contoh pola (ganti bagian `include:` dengan nilai persis
dari penyedia SMTP yang dipilih):

```text
v=spf1 include:_spf.contoh-penyedia.com ~all
```

Bila sudah ada record SPF lama, tambahkan `include:` baru ke record yang
sama — jangan buat record SPF kedua.

### DKIM (CNAME/TXT dari penyedia)

Salin persis record DKIM yang diberikan dashboard penyedia (biasanya 2–3
CNAME, atau 1 TXT dengan selector). Jangan mengubah nilai/selector.
Tunggu status di dashboard penyedia berubah **Verified**.

### DMARC (TXT di `_dmarc`)

Mulai mode pantau, naikkan setelah laporan bersih 1–2 minggu:

```text
v=DMARC1; p=none; rua=mailto:dmarc@pinmedia.biz.id; adkim=s; aspf=s; pct=100
```

Setelah yakin semua email resmi lolos SPF+DKIM selaras (domain pengirim
sama dengan domain yang lolos), naikkan bertahap `p=quarantine` lalu
`p=reject`. Alamat `rua` harus mailbox/alias yang benar-benar bisa menerima
laporan.

### Alignment yang dijaga kode

- Header `From` dan envelope-from sama-sama `noreply@pinmedia.biz.id`
  (kecuali `SMTP_ENVELOPE_FROM` sengaja diisi lain), sehingga SPF dan DKIM
  selaras dengan DMARC.
- Jangan mengganti `SMTP_FROM` ke domain lain tanpa verifikasi domain itu.

## 3. Isi `.env` di Altare

Buka app `pinmedia-ai` di Altare → file `.env` → tambahkan (nilai contoh,
ganti dengan nilai dari penyedia; password ditempel pemilik sendiri):

```ini
SMTP_HOST=smtp.contoh-penyedia.com
SMTP_PORT=587
SMTP_USERNAME=isi-dari-penyedia
SMTP_PASSWORD=isi-sendiri-di-server
SMTP_FROM=noreply@pinmedia.biz.id
# opsional:
# SMTP_REPLY_TO=support@pinmedia.biz.id
# SMTP_SSL=1        # hanya untuk port 465 (SSL implisit)
# SMTP_TLS=0        # hanya bila penyedia memang tanpa STARTTLS
```

- Port **587** = STARTTLS (bawaan kode). Port **465** = SSL implisit,
  otomatis terdeteksi dari nomor port.
- Simpan lalu **restart** app. Jangan menimpa `.env`/`bot.db` saat deploy
  file kode.

## 4. Uji setelah restart

1. Buka https://pinmedia.biz.id → Buka Studio → Pakai email / OTP.
2. Tab Daftar Akun (email baru) atau Masuk (email terdaftar) → Kirim Kode OTP.
3. Email harus datang dari `PIN MEDIA AI <noreply@pinmedia.biz.id>` dengan
   subjek berisi kode 6 angka. Cek folder Spam/Promosi bila belum terlihat.
4. Di Gmail: titik tiga → "Show original" → SPF, DKIM, DMARC harus **PASS**.
5. Masukkan kode → harus langsung masuk studio. Kode yang sama tidak bisa
   dipakai dua kali; kode salah 5x membatalkan kode; kirim ulang menunggu
   60 detik.
6. Panel admin menampilkan status OTP email AKTIF + mode SSL/STARTTLS
   (tanpa menampilkan host/username/password).

## 5. Bila gagal

| Gejala | Cek |
|---|---|
| "OTP email sedang disiapkan" | `SMTP_HOST` kosong / `SMTP_PASSWORD` belum diisi, lalu restart |
| "Email OTP gagal terkirim" | Host/port salah, kredensial ditolak, domain belum Verified di penyedia |
| Masuk spam | SPF/DKIM/DMARC belum PASS, domain baru perlu pemanasan volume bertahap |
| Kode tidak sampai tapi tidak error | Folder spam, alamat typo, kuota harian penyedia habis |
| Terlalu banyak permintaan | Rate limit: tunggu sesuai pesan (60 detik / 10 menit) |

Jangan menaikkan batas rate limit tanpa alasan: OTP adalah jalur masuk akun,
batas itu melindungi dari spam email dan tebak kode.
