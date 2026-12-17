# Panduan Jira Support PIN MEDIA AI

## Keputusan pemakaian

Jira **belum wajib** untuk PIN MEDIA saat ini. WhatsApp resmi dan antrean
tiket lokal di Admin tetap jalur utama karena sederhana dan tidak
bergantung layanan luar.

Jira berguna sebagai antrean kerja internal bila tiket bug/support mulai
banyak, perlu prioritas/status kerja, atau pekerjaan dibagi ke beberapa
orang. Integrasi di web karena itu dibuat **opsional dan nonaktif secara
bawaan**:

- User login membuat tiket dari menu **Bantuan & Tiket**.
- Tiket selalu tersimpan dulu di database PIN MEDIA (`support_tickets`).
- Admin melihat dan mengubah status dari **Admin > Tiket Support**.
- Bila Jira diaktifkan pemilik, tiket baru disinkronkan di latar
  belakang menjadi satu issue Jira. Kegagalan Jira tidak menghapus tiket
  lokal dan tidak mengganggu user.
- Tidak ada email/Telegram otomatis ke user dari fitur ini.

## Siapkan proyek Jira

1. Buat atau pilih proyek Jira Cloud khusus PIN MEDIA, misalnya proyek
   software/service dengan key `PIN`.
2. Pastikan tipe issue **Bug** dan **Task** tersedia, atau catat nama tipe
   yang tersedia untuk diisi di `.env`.
3. Batasi siapa yang bisa melihat proyek. Tiket dapat berisi cerita
   kendala pengguna, UID, halaman, dan referensi order/invoice.
4. Buat API token Atlassian baru khusus integrasi ini. Jangan memakai
   token lama yang pernah terkirim lewat chat; token seperti itu harus
   dianggap bocor dan di-revoke.
5. Token scoped lebih disarankan: beri scope `write:jira-work`, lalu isi
   `JIRA_CLOUD_ID` situs Atlassian agar API lewat gateway resmi
   `api.atlassian.com`. Tanpa `JIRA_CLOUD_ID`, integrasi memakai token
   klasik ke domain situs; token klasik mengikuti izin akun Atlassian,
   jadi gunakan akun/izin seminimal mungkin.

## Aktifkan di Altare

Pemilik mengisi sendiri di `.env` server, tidak pernah lewat chat:

```dotenv
JIRA_ENABLED=1
JIRA_BASE_URL=https://nama-situs.atlassian.net
JIRA_EMAIL=email-akun-atlassian@example.com
JIRA_API_TOKEN=isi-token-baru-di-server
JIRA_PROJECT_KEY=PIN
JIRA_CLOUD_ID=
JIRA_ISSUE_TYPE_BUG=Bug
JIRA_ISSUE_TYPE_SUPPORT=Task
JIRA_LABELS=pinmedia-support
JIRA_INCLUDE_EMAIL=0
```

Catatan:

- `JIRA_BASE_URL` hanya menerima `https://*.atlassian.net` tanpa path.
- Isi `JIRA_CLOUD_ID` hanya untuk token scoped; kosongkan untuk token
  klasik.
- `JIRA_INCLUDE_EMAIL=0` adalah bawaan aman: email pengguna tidak
  dikirim ke Jira. Ubah ke `1` hanya bila admin memang perlu membalas
  dari konteks Jira dan proyeknya terbatas.
- Password, OTP, PIN, dan API key yang tidak sengaja ditulis user
  disamarkan sebelum tiket disimpan/dikirim, tetapi user tetap
  diperingatkan untuk tidak mengirim rahasia.
- Setelah `.env` diubah, restart app lalu cek **Admin > Tiket Support**:
  status harus `Jira: AKTIF`, proyek dan base URL benar, dan tidak ada
  token/email Jira yang tampil.
- Buat satu tiket uji dari akun sendiri. Pastikan tepat satu issue
  tercipta, key/link Jira tampil di Admin, dan klik **Sinkron ke Jira**
  ulang tidak membuat issue kedua.

## Matikan lagi

Ubah `JIRA_ENABLED=0` lalu restart. Tiket lokal, status admin, dan
WhatsApp tetap jalan. Tiket lama yang belum tersinkron dapat disinkronkan
lagi dari Admin setelah Jira diaktifkan kembali.

## Batas saat ini

- Bila request ke Jira timeout, ada kemungkinan issue sebenarnya sudah
  tercipta tetapi responsnya hilang. Periksa proyek Jira dulu sebelum
  klik retry agar tidak membuat issue dobel.
- Status lokal dan status Jira belum disinkronkan dua arah. Admin
  mengubah status penyelesaian di PIN MEDIA; workflow Jira dikelola di
  Jira.
- Lampiran/screenshot belum diunggah ke tiket. Untuk bukti sensitif
  seperti bukti transfer, tetap gunakan WhatsApp resmi dan jangan
  menaruhnya di Jira publik/terbuka.
- Guest yang gagal login belum bisa membuat tiket web; jalur mereka
  tetap WhatsApp resmi agar form publik tidak menjadi spam.
