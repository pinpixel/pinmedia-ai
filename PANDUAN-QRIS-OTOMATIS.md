# Panduan QRIS Otomatis PIN MEDIA AI

Status kode: siap kredensial, **belum aktif** sampai pemilik mendaftar
gateway, mengisi kredensial sendiri di `.env` Altare, validasi
IP/domain, dan tes sandbox + produksi selesai. Selama belum aktif,
web/bot memakai invoice manual dan tidak mengklaim QRIS aktif.

## Pilihan gateway

- **Utama: iPaymu.** Riset harga resmi 17 Desember 2026: QRIS dinamis
  0,5% untuk transaksi sampai Rp100.000 dan 0,7% di atasnya pada
  settlement H+2; settlement H+0 menambah 1,8%, jadi jangan dipilih
  kecuali benar-benar butuh uang lebih cepat. Minimum QRIS Rp10.000.
  Karena itu top up Rp5.000 tetap invoice manual.
- **Cadangan: Duitku.** QRIS 0,7%. Kode sudah mendukungnya dengan
  signatureVersion 2 bila iPaymu tidak lolos verifikasi.
- Fee QRIS adalah biaya merchant. Kode menolak menampilkan QR bila
  total yang harus dibayar pembeli lebih besar dari nominal invoice.

Harga/ketentuan gateway bisa berubah; cek ulang di dashboard saat
mendaftar.

## 1. Daftar iPaymu Personal Merchant

Daftar sendiri di https://ipaymu.com/ sebagai Personal Merchant.
Dokumen yang disebut halaman resmi saat riset: KTP PIC + swafoto
dengan KTP, NPWP PIC, detail bisnis, website/app yang terintegrasi,
FAQ, kebijakan refund, syarat & ketentuan, dan kontak. Verifikasi
final tetap keputusan iPaymu.

Siapkan di pinmedia.biz.id sebelum verifikasi:

- halaman Syarat & Ketentuan, Kebijakan Privasi, Kebijakan Refund,
  dan Kontak/Support yang bisa dibuka publik;
- penjelasan produk: kredit generate AI, 1 kredit = Rp1, paket
  bulanan, kredit/paket aktif setelah pembayaran terkonfirmasi;
- kontak admin yang sama dengan yang tampil di situs.

Jangan kirim KTP/NPWP/rekening/API key lewat chat. Isi hanya di situs
gateway dan `.env` Altare oleh pemilik.

## 2. Sandbox dulu

Di dashboard iPaymu, aktifkan mode sandbox/developer dan ambil VA +
API key sandbox. Isi sendiri di `.env` Altare:

```dotenv
QRIS_AKTIF=1
QRIS_PROVIDER=ipaymu
IPAYMU_SANDBOX=1
IPAYMU_VA=isi_va_sandbox
IPAYMU_API_KEY=isi_api_key_sandbox
IPAYMU_NOTIFY_URL=https://pinmedia.biz.id/webhook/ipaymu
QRIS_EXPIRY_MINUTES=60
```

Restart app Altare. Di Admin PIN MEDIA → Ringkasan/Order &
Pembayaran harus terlihat: QRIS AKTIF, provider ipaymu, mode sandbox,
kredensial lengkap ya, callback URL benar. Nilai VA/API key tidak
ditampilkan.

Tes sandbox:

1. Login web sebagai user biasa, buka Top Up & Langganan.
2. Isi email + nomor HP pembeli, buat QRIS Rp10.000.
3. QR tampil, hitung mundur expiry jalan, invoice status menunggu.
4. Bayar memakai simulator/sandbox iPaymu.
5. Tanpa kirim bukti, status berubah lunas dan saldo naik Rp10.000
   kredit. Klik Cek status dan kirim ulang callback tidak boleh
   menggandakan kredit.
6. Tes paket Standar sandbox: kredit masuk 75.750, paket/storage
   aktif, pengajak (bila ada) menerima poin referral 10% tepat sekali.
7. Tes invoice kedaluwarsa dan pembayaran gagal: kredit tidak masuk.
8. Tes bot Telegram: menu Top Up → QRIS → email/HP bila diminta →
   gambar QR tampil → status lunas masuk ke saldo yang sama.

Bila format respons sandbox berbeda (misalnya field QR atau cek
transaksi), jangan paksa produksi. Catat pesan error di Admin →
invoice `perlu_cek`/`last_error`, lalu perbaiki parser dari respons
sandbox resmi.

Catatan `IPAYMU_FEE_DIRECTION`: kosongkan dulu. Hanya isi bila
dokumentasi/sandbox/support iPaymu mengonfirmasi nilai persis untuk
merchant menanggung fee. Kode sudah menolak QR bila total pembeli di
atas nominal.

## 3. Produksi iPaymu

Produksi iPaymu mensyaratkan domain terdaftar dan server Static IP
menurut dokumentasi resmi. Sebelum ganti kredensial produksi:

1. Selesaikan verifikasi merchant dan aktivasi QRIS.
2. Daftarkan domain `pinmedia.biz.id` di iPaymu.
3. Pastikan IP keluar server Altare yang dipakai aplikasi untuk
   request ke iPaymu, lalu daftarkan/validasikan IP itu bila diminta.
   Bila IP Altare berubah-ubah dan iPaymu menolak, gunakan Duitku
   sebagai provider atau tanyakan solusi resmi iPaymu; jangan
   mengklaim QRIS aktif sebelum transaksi produksi terbukti.
4. Ganti `.env` sendiri:

```dotenv
QRIS_AKTIF=1
QRIS_PROVIDER=ipaymu
IPAYMU_SANDBOX=0
IPAYMU_VA=isi_va_produksi
IPAYMU_API_KEY=isi_api_key_produksi
IPAYMU_NOTIFY_URL=https://pinmedia.biz.id/webhook/ipaymu
QRIS_EXPIRY_MINUTES=60
```

5. Restart app, cek Admin: mode production, kredensial lengkap.
6. Tes produksi terkecil yang diizinkan: QRIS Rp10.000 memakai
   e-wallet/m-banking sendiri. Pastikan kredit masuk otomatis tepat
   sekali, fee tercatat di Admin, dan settlement masuk sesuai jadwal
   H+2.
7. Baru umumkan QRIS aktif setelah tes produksi lolos.

## 4. Cadangan Duitku

Bila memakai Duitku, isi sendiri di `.env` Altare:

```dotenv
QRIS_AKTIF=1
QRIS_PROVIDER=duitku
DUITKU_SANDBOX=1
DUITKU_MERCHANT_CODE=isi_merchant_code
DUITKU_API_KEY=isi_api_key
DUITKU_PAYMENT_METHOD=SP
DUITKU_CALLBACK_URL=https://pinmedia.biz.id/webhook/duitku
QRIS_RETURN_URL=https://pinmedia.biz.id/
QRIS_EXPIRY_MINUTES=60
```

`DUITKU_PAYMENT_METHOD`: `SP` QRIS ShopeePay, `NQ` QRIS Nobu, atau
`SQ` QRIS Nusapay sesuai yang aktif di akun. Tes sandbox dulu, lalu
ganti `DUITKU_SANDBOX=0` dan kredensial produksi, tes Rp10.000.

## 5. Operasi harian

- User bayar QRIS → webhook gateway → server memverifikasi tanda
  tangan dan mengecek transaksi ke gateway → kredit/paket masuk
  otomatis. User tidak perlu kirim bukti.
- Invoice manual tetap tersedia untuk Rp5.000 dan bila gateway
  gangguan. Admin hanya menyetujui invoice manual setelah bukti
  transfer cocok.
- Invoice QRIS `menunggu`/`perlu_cek`: Admin klik **Cek Status
  Gateway**. Jangan setujui manual dan jangan suruh user bayar ulang
  sebelum status gateway jelas.
- Invoice `refund_perlu_cek`: periksa dashboard gateway. Kredit/paket
  tidak ditarik otomatis oleh kode; keputusan refund/clawback oleh
  admin agar paket bertumpuk tidak rusak.
- Settlement iPaymu H+2 berarti kredit user masuk saat pembayaran
  terkonfirmasi, tetapi uang merchant cair belakangan. Jaga saldo
  supplier/kredit agar tidak menjual melebihi kemampuan modal.
- Penarikan saldo gateway ke rekening dilakukan pemilik di dashboard
  gateway; biaya penarikan cek di akun masing-masing.

## 6. Deploy kode QRIS

Upload hanya file kode yang berubah dan restart app. Untuk fitur ini
file yang berubah: `pembayaran.py`, `dompet.py`, `fitur.py`,
`main.py`, `dashboard.py`, `requirements.txt`, `README.md`,
`PANDUAN-QRIS-OTOMATIS.md`.

Jangan pernah menimpa `.env`, `bot.db`, atau `storage/`.
`requirements.txt` menambah `segno` untuk render gambar QR dari QR
string gateway; startup Altare menjalankan pip install.
