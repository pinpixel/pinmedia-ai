# Panduan Admin PIN MEDIA AI

Menu Admin web hanya muncul bila email yang sedang login **terverifikasi**
(Google atau OTP email) dan alamatnya terdaftar di konfigurasi server
`ADMIN_EMAILS`, atau uid Telegram-nya ada di `ADMIN_IDS`.

Login dengan email yang sama seperti di layanan lain tidak otomatis
menjadi admin. Email tersebut tetap harus didaftarkan pemilik server.

## Cara aman mengaktifkan admin email

1. Buka Altare, aplikasi `pinmedia-ai`, menu **Files**.
2. Buka file `.env`.
3. Cari baris `ADMIN_EMAILS=`.
   - Bila belum ada, tambahkan satu baris di paling bawah:

     ```env
     ADMIN_EMAILS=ali.rifin@gmail.com
     ```

   - Bila sudah ada, **edit baris yang sudah ada**; jangan membuat
     baris `ADMIN_EMAILS=` kedua. Untuk lebih dari satu admin, pisahkan
     dengan koma:

     ```env
     ADMIN_EMAILS=ali.rifin@gmail.com,admin@pinmedia.biz.id
     ```

   - Bila Altare juga punya menu Variables/Environment dan
     `ADMIN_EMAILS` terisi di sana, ubah nilai di sana juga. Nilai
     environment asli menang atas isi `.env`.
4. Klik **Save**, lalu **Restart** aplikasi `pinmedia-ai`.
5. Buka `https://pinmedia.biz.id`, keluar bila perlu, lalu masuk lagi
   memakai **Google** atau **OTP email** dengan email admin yang sama.
   Login email + password biasa tidak diakui sebagai bukti kepemilikan
   email untuk hak admin.
6. Buka **Profil Saya**. Baris **Status Admin** harus berbunyi
   **Aktif**. Tombol **Pengguna / Admin** juga muncul di bagian atas;
   klik **Admin** untuk membuka konsol admin.

Jangan mengirim password, kode OTP, API key, atau isi `.env` lewat chat.
Baris `ADMIN_EMAILS` sendiri bukan kata sandi, tetapi tetap hanya diubah
pemilik server di Altare.

## Arti indikator Status Admin

- **Aktif** — email login terverifikasi dan terdaftar sebagai admin,
  atau uid termasuk `ADMIN_IDS`.
- **Admin belum dikonfigurasi di server** — `ADMIN_EMAILS` dan
  `ADMIN_IDS` masih kosong/tidak terbaca. Isi `.env`, simpan, restart.
- **Email login ini belum terdaftar sebagai admin** — konfigurasi admin
  ada, tetapi email yang sedang login tidak ada di dalamnya. Periksa
  ejaan email dan akun Google yang dipilih.
- **Email terdaftar tetapi belum terbukti milikmu** — akun dibuat dengan
  password biasa. Keluar lalu masuk via Google atau OTP email agar
  kepemilikan inbox terbukti.
- **Belum punya email web terverifikasi** — sesi berasal dari akun bot
  atau identitas tanpa email web. Masuk/sambungkan Google atau OTP
  email admin.

## Catatan keamanan

- Daftar email/ID admin tidak dikirim ke browser; web hanya menerima
  status akun yang sedang login.
- Semua identitas login yang menempel pada uid yang sama diperiksa,
  sehingga akun hasil penggabungan tidak kehilangan hak admin hanya
  karena baris identitas pertama adalah akun password.
- Menghapus email dari `ADMIN_EMAILS` lalu restart mencabut hak admin
  email tersebut pada pemeriksaan berikutnya.
