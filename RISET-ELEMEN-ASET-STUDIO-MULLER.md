# Riset Elemen & Aset Studio Muller vs PIN MEDIA

Tanggal pencatatan: 18 Desember 2026  
Status: catatan fungsional untuk pengembangan PIN MEDIA.

## Batas riset dan hak cipta

- Catatan ini hanya merekam **fungsi, susunan elemen, alur, label generik, dan status fitur** yang diamati.
- Tidak ada logo, ikon, foto, video, musik, suara, thumbnail, template mentah, prompt kreator, atau aset visual Muller yang disalin ke PIN MEDIA.
- Nama model dan nama menu dicatat sebagai fakta produk; tampilan PIN MEDIA tetap memakai identitas, ikon, warna, dan aset sendiri.
- Aset supplier hanya dipakai melalui API resmi bila endpoint memang menyediakannya. Hasil render tidak diekstrak untuk dijadikan perpustakaan stok/musik/suara mentah.
- Contoh prompt kreator Muller tidak dicatat kata demi kata. Yang dicatat hanya struktur aksesnya: gratis terbuka, berbayar terkunci sampai dibeli.

## Ringkasan temuan

Studio Muller berpusat pada satu alur pendek:

1. Pilih jenis kreasi.
2. Pilih model.
3. Isi prompt dan/atau unggah referensi.
4. Atur mode, rasio, durasi, dan resolusi.
5. Lihat biaya render.
6. Generate.
7. Lihat hasil dan riwayat di sisi kanan pada desktop atau di bawah form pada mobile.
8. Gunakan kembali hasil, salin prompt, unduh, atau jual sebagai template.

Kekuatan utamanya bukan sekadar jumlah model, melainkan:

- form dan hasil terlihat dalam satu halaman;
- harga selalu dekat tombol generate;
- model dapat dicari dan difilter menurut kelas harga;
- referensi dapat berasal dari unggahan, aset akun, URL, atau tautan sosial tertentu;
- hasil lama dapat dimuat kembali ke form;
- hasil dapat dipromosikan menjadi template yang dijual di Galeri Kreator;
- template gratis/berbayar dari galeri dapat di-remix kembali ke Studio.

PIN MEDIA sudah mempunyai sebagian besar fondasi transaksi dan katalog, tetapi penyederhanaan Studio satu panel masih **dibangun dan belum deploy** per pencatatan ini. Beberapa elemen Muller yang masih perlu disamakan adalah kolom hasil/riwayat di kanan, pilihan referensi “Dari Aset/URL”, tombol langsung “Jual Template” dari hasil, serta mode audio khusus lagu seperti Suno.

---

# 1. Kerangka halaman Studio Muller

## Desktop

- Sidebar workspace di kiri.
- Menu yang relevan antara lain Dashboard, Studio Kreasi, Studio Karakter, Riwayat, Aset Saya, Galeri Kreator, Top Up, dan daftar harga.
- Top bar menampilkan saldo kredit dan avatar akun.
- Area Studio dibagi dua kolom:
  - **Kiri:** form pembuatan.
  - **Kanan:** pratinjau hasil terbaru dan riwayat render.
- Form tidak memaksa pengguna berpindah halaman untuk melihat hasil.

## Mobile

- Sidebar masuk ke hamburger menu.
- Header ringkas dan sticky: judul, saldo, avatar.
- Semua elemen bertumpuk satu kolom:
  1. form;
  2. pemutar/pratinjau hasil;
  3. riwayat render.
- Empat tab kreasi tetap berada dalam satu baris ringkas.
- Tombol bantuan/CS melayang di kanan bawah; dalam pengamatan tombol ini berpotensi menutupi thumbnail riwayat.

## Status PIN MEDIA

| Elemen | Status PIN MEDIA | Catatan |
|---|---|---|
| Sidebar workspace | Live | Menu PIN MEDIA lebih luas daripada Studio saja. |
| Saldo di header | Live | Saldo kredit pengguna tampil; stok supplier hanya untuk Admin. |
| Form Studio | Live | Versi sederhana satu panel sudah dibuat, belum deploy. |
| Hasil dalam halaman Studio | Ada | Hasil/polling/refund dipertahankan pada versi sederhana. |
| Riwayat khusus di kanan Studio | Belum sama | Riwayat dan Aset Saya tersedia sebagai halaman sendiri; panel riwayat render kanan belum menjadi tata letak utama. |
| Mobile satu kolom | Ada | Versi sederhana teruji 390 px, belum deploy. |
| Bottom navigation mobile | Live | Beranda, Studio, Galeri, Aset, Profil, Menu. |
| Dropdown bertema | Live | Dropdown custom hitam/ivory/emas menggantikan popup bawaan HP. |

---

# 2. Tab jenis kreasi

Muller menampilkan empat tab beserta jumlah model saat diamati:

| Tab Muller | Jumlah teramati | Isi utama |
|---|---:|---|
| Gambar | 25 | Text-to-image dan image reference/edit |
| Video | 42 | Text-to-video, image-to-video, reference video, frame awal/akhir |
| Motion | 13 | Foto karakter mengikuti gerakan video acuan |
| Audio | 4 | Lagu/musik dan alat audio |

Motion menjadi tab awal yang terbuka pada sesi yang diamati.

PIN MEDIA mempunyai katalog live 81 model/350 varian dengan pengelompokan yang tidak identik:

| Tab PIN MEDIA | Jumlah katalog tercatat |
|---|---:|
| Gambar | 26 |
| Video | 44 |
| Motion | 9 |
| Musik/Audio | 2 |

Perbedaan jumlah tidak otomatis berarti kekurangan karena pengelompokan model dan varian berbeda. Yang penting bagi pengguna adalah model yang benar-benar tersedia, harga final, dan mode input yang valid.

---

# 3. Pemilih model

## Elemen Muller

Di atas pemilih model terdapat:

- filter kelas harga: Semua, Ekonomis, Premium;
- kotak pencarian model;
- dropdown model terpilih;
- nama model;
- rentang harga model;
- badge seperti Populer, Low Price, atau Baru;
- tombol Galeri Model.

Galeri Model membuka dialog berisi kartu model. Setiap kartu memuat:

- kategori;
- badge;
- deskripsi singkat;
- kebutuhan input, misalnya foto/video acuan;
- durasi yang didukung;
- harga;
- tombol Pilih;
- penanda visual untuk model aktif.

## Status PIN MEDIA

| Elemen | Status |
|---|---|
| Filter Ekonomis/Premium | Ada |
| Pencarian model | Ada |
| Popup/pemilih model | Ada |
| Ikon merek model buatan sendiri | Ada |
| Deskripsi model | Ada |
| Harga mulai | Ada |
| Penanda model terpilih | Ada |
| Badge Populer/Low Price/Baru | Belum tentu sama; perlu data penggunaan/usia model agar tidak menjadi klaim kosong |
| Kebutuhan input pada kartu | Sebagian melalui mode/varian; dapat diperjelas pada kartu |
| Durasi pada kartu | Sebagian melalui varian; dapat diperjelas pada kartu |

Catatan pengembangan: kartu model PIN MEDIA sebaiknya menampilkan kebutuhan input dan durasi secara eksplisit sebelum pengguna memilih, bukan hanya setelah model aktif.

---

# 4. Tab Gambar Muller

## Elemen teramati

- Tiga slot foto referensi opsional.
- Setiap slot dapat diisi melalui unggahan atau aset akun.
- Kotak prompt.
- Pintasan Gudang Prompt di dekat prompt.
- Pilihan rasio:
  - 1:1;
  - 9:16;
  - 16:9;
  - 3:4;
  - 4:3.
- Biaya render berubah mengikuti pengaturan.
- Contoh model awal yang terlihat adalah kelas GPT Image dengan rentang harga lebar; biaya contoh pada rasio 1:1 lebih rendah daripada batas atas rentangnya.

## Status PIN MEDIA

- Tab Gambar, model, prompt, rasio, resolusi, jumlah hasil, harga, dan generate tersedia.
- Tiga slot foto referensi tersedia.
- Prompt Tool gratis menggantikan fungsi pintasan Gudang Prompt dan lebih lengkap: builder, template 320, improve/cek, karakter, alur gambar-video-naskah.
- Referensi dari Aset Saya langsung di slot Studio belum tercatat sebagai elemen yang sama.
- Jumlah hasil 1–4 merupakan elemen PIN MEDIA yang berguna dan tidak perlu dihapus hanya demi meniru Muller.

---

# 5. Tab Video Muller

## Elemen teramati

Pilihan berubah mengikuti model. Elemen yang ditemukan:

- slot video referensi opsional;
- sumber video referensi:
  - unggahan;
  - aset akun;
  - URL;
  - tautan TikTok;
- slot Start Frame;
- slot End Frame;
- sumber frame:
  - unggahan lokal;
  - aset akun;
  - URL;
- kotak prompt;
- pintasan Gudang Prompt;
- mode generate;
- rasio, termasuk otomatis, 9:16, 16:9, dan 1:1;
- resolusi, misalnya 480p/720p dan 1080p pada model tertentu;
- tombol durasi, umumnya dalam rentang 5–15 detik untuk contoh yang diamati;
- estimasi biaya render.

## Status PIN MEDIA

- Model video, mode, prompt, referensi foto/video/audio sesuai mode, rasio, durasi, resolusi, jumlah, harga, saldo, dan generate tersedia.
- Remake Video kini mempunyai halaman generate langsung dengan video acuan wajib, foto target, pernyataan hak, model reference/video-to-video, harga, hasil, dan riwayat khusus.
- Slot bernama Start Frame/End Frame belum tampil dengan label yang sama di Studio utama; mode katalog mungkin mendukung frame, tetapi UI perlu diverifikasi per model.
- Memilih referensi langsung dari Aset Saya dan URL/TikTok di slot Studio belum sama.
- Downloader PIN MEDIA hanya untuk konten milik sendiri/berizin dan tidak boleh dijadikan jalan mengambil video orang lain sebagai referensi tanpa hak.

---

# 6. Tab Motion Muller

## Elemen teramati

Tab Motion tidak memakai prompt bebas. Formnya berpusat pada dua unggahan wajib:

1. **Foto Karakter**
   - wajib;
   - satu foto;
   - sumber unggahan lokal, aset akun, atau URL.
2. **Video Referensi Gerakan**
   - wajib MP4;
   - sekitar 5–30 detik;
   - satu adegan;
   - sumber unggahan, aset akun, URL, atau TikTok.

Elemen lain:

- durasi hasil mengikuti video referensi;
- harga model contoh dihitung per detik;
- estimasi biaya tampil sebelum generate;
- hasil dapat berupa karakter dari foto yang mengikuti gerakan video.

## Status PIN MEDIA

- Motion Control dan model motion lain tersedia melalui katalog/Studio dan Remake.
- Model per detik tertentu sengaja belum ditambahkan bila harga jual final tidak dapat dikunci dengan aman sebelum durasi referensi diketahui.
- Motion Grafis PIN MEDIA adalah produk berbeda: naskah, gaya visual, suara narasi, render video penjelasan/kartun.
- Video Faceless supplier juga berbeda: stok visual, narasi, musik, dan teks per kata.
- UI Motion PIN MEDIA perlu memastikan perbedaan tiga istilah ini jelas:
  - Motion Control: gerakan mengikuti referensi;
  - Motion Grafis: video grafis/narasi;
  - Video Faceless: video stok/narasi tanpa wajah presenter.

---

# 7. Tab Audio Muller

## Elemen teramati

Contoh utama adalah model lagu Suno. Elemen form:

- tanpa unggahan;
- mode Simple/Custom;
- prompt atau lirik;
- tombol Acak;
- gaya musik;
- judul lagu;
- jenis vokal:
  - Wanita;
  - Pria;
  - Instrumental;
- biaya per lagu.

## Status PIN MEDIA

- Musik tersedia melalui model Lyria di katalog.
- Suno dan Qwen Voice Clone tidak mempunyai slug endpoint pada katalog supplier yang diperiksa, sehingga tidak boleh ditampilkan seolah aktif.
- Form audio khusus lagu dengan lirik, gaya, judul, vokal, dan tombol acak belum sama.
- Prompt Tool dapat membantu menyusun prompt musik/naskah, tetapi bukan pengganti engine lagu.
- Bila model lagu resmi tersedia nanti, form audio sebaiknya dipisah dari form gambar/video agar tidak membingungkan.

---

# 8. Footer form bersama

Setiap tab Muller mempunyai footer yang konsisten:

- kotak **Biaya Render**;
- estimasi kredit;
- checkbox **Kirim hasil ke Telegram**;
- status akun Telegram terhubung;
- tombol utama **Generate Sekarang**.

## Status PIN MEDIA

| Elemen | Status |
|---|---|
| Estimasi harga sebelum generate | Ada |
| Saldo pengguna | Ada |
| Tombol Generate | Ada |
| Guest diarahkan login | Ada |
| Toggle kirim ke Telegram | Ada bila akun bot terhubung |
| Refund gagal/timeout tepat sekali | Ada pada jalur generate |
| Idempotency anti potong dobel | Ada |
| Cek stok supplier sebelum generate | Ada |
| Harga ditentukan server | Ada |

PIN MEDIA sebaiknya mempertahankan footer yang selalu terlihat atau mudah ditemukan, terutama pada mobile, tanpa menutupi isi form.

---

# 9. Hasil terbaru Muller

## Elemen pratinjau

- Pemutar video/gambar hasil terbaru.
- Kontrol putar, volume, layar penuh, dan scrubber untuk video.
- Metadata:
  - nama model;
  - rasio;
  - tanggal/waktu;
  - prompt yang digunakan;
  - keterangan tanpa prompt untuk Motion tertentu.

## Aksi hasil

- **Gunakan Kembali:** memuat prompt, model, rasio, dan media referensi kembali ke form.
- **Salin Prompt.**
- **Unduh HD.**
- **Jual Template:** mempromosikan/menjual karya sebagai template.
- **Perbesar:** membuka tampilan penuh.

## Status PIN MEDIA

| Aksi | Status PIN MEDIA |
|---|---|
| Lihat hasil | Ada |
| Unduh | Ada melalui hasil/aset |
| Salin prompt | Ada di beberapa alur |
| Pakai ulang | Ada sebagai fungsi pakai ulang, belum tentu tombol hasil Studio dengan cakupan sama |
| Posting ke Galeri | Ada |
| Jual formula/template | Marketplace sudah dibuat dan ter-deploy dalam antrean terakhir, tetapi belum terverifikasi dengan sesi login pada pemeriksaan guest |
| Tombol langsung Jual Template dari hasil Studio | Belum tercatat sama |
| Metadata model/rasio/tanggal/prompt | Sebagian di Riwayat/Aset; perlu disamakan pada panel hasil Studio |

---

# 10. Riwayat render Muller

Elemen riwayat di kolom kanan:

- judul Riwayat Hasil Render;
- jumlah item;
- filter Semua/Video/Gambar;
- tombol Segarkan;
- tautan Buka Aset Saya;
- thumbnail hasil;
- waktu relatif;
- hasil terbaru dapat dibuka untuk pratinjau dan aksi lanjutan.

## Status PIN MEDIA

- Riwayat dan Aset Saya tersedia.
- Pencarian, filter jenis/status, urutan, unduh, favorit/simpan, pakai ulang, dan posting tersedia pada halaman terkait.
- Panel riwayat ringkas yang selalu berada di kanan Studio belum sama.
- Storage PIN MEDIA menyimpan salinan hasil bila kuota/disk memungkinkan; URL supplier tidak boleh menjadi satu-satunya salinan karena dapat kedaluwarsa.

---

# 11. Alur template Muller

Alur yang terlihat:

1. Pengguna membuka karya di Galeri Kreator.
2. Karya gratis membuka formula secara langsung.
3. Karya berbayar mengunci formula sampai dibeli.
4. Pengguna memilih Remix.
5. Model, prompt, rasio, dan media acuan dimuat ke Studio.
6. Pengguna mengganti foto/video dengan miliknya.
7. Pengguna mengubah opsi dan generate.
8. Hasil masuk pratinjau/riwayat.
9. Hasil dapat digunakan kembali atau dijual lagi sebagai template sesuai hak dan aturan platform.

## Status PIN MEDIA

- Galeri Kreator, posting, profil, like, follow, komentar, simpan, laporan, dan moderasi tersedia.
- Marketplace formula terkunci sudah dibuat:
  - kreator memilih Gratis atau Berbayar;
  - harga 100–1.000.000 kredit;
  - formula berbayar tidak dikirim server sebelum unlock;
  - pembeli dapat salin prompt dan remix;
  - royalti kreator 80%;
  - bagian PIN MEDIA 20%;
  - pembelian idempotent;
  - hasil pembelian masuk Profil > Dibeli;
  - refund admin menarik royalti dan mengembalikan kredit pembeli.
- Status deploy terakhir: kode marketplace ikut ter-upload dan restart berhasil, tetapi verifikasi browser guest tidak dapat membuktikan alur login/pembelian. Perlu verifikasi akun kreator dan pembeli sebelum promosi.

---

# 12. Galeri Kreator Muller

## Elemen daftar karya

- Filter kategori:
  - Semua;
  - Affiliate Produk;
  - Konten Reguler;
  - Karakter;
  - Motion Control.
- Urutan Terpopuler/Terbaru.
- Filter media.
- Filter Gratis/Komersial.
- Pencarian karya atau username kreator.
- Tombol Muat Lebih Banyak.
- Kartu karya menampilkan:
  - media;
  - harga kredit atau label Gratis;
  - tombol simpan/bookmark;
  - avatar dan nama kreator;
  - badge verifikasi untuk akun resmi;
  - ikon hati dan jumlah suka.

## Detail karya

- Header kreator: avatar, nama, jumlah postingan, jumlah pengikut.
- Tombol Ikuti.
- Tombol Simpan.
- Tombol salin tautan.
- Tab Detail Formula.
- Model dan pengaturan.
- Label Gratis atau harga.
- Tanggal posting.
- Jumlah kreasi ulang/remix.
- Jumlah suka.
- Prompt formula.
- Panduan Kreator bila disediakan.
- Bahan media asli template, misalnya foto referensi dan video gerakan.
- Pratinjau bahan media.
- Untuk karya gratis:
  - prompt terbuka penuh;
  - panduan terbuka;
  - bahan media terlihat;
  - tombol 1-Click Remix ke Studio;
  - tombol Salin Prompt.
- Untuk karya berbayar:
  - formula terkunci;
  - tombol Buka Formula & Remix dengan harga kredit;
  - tombol Beli Saja.

## Yang tidak ditemukan di Muller

- Komentar karya.
- Halaman profil kreator publik yang dapat dibuka dari nama/avatar kartu atau detail.
- Pencarian kreator tetap bekerja dan menyaring karya kreator tersebut.

## Profil sendiri Muller

- Cover dan avatar.
- Nama tampil dan ID.
- Bio.
- Edit Profil.
- Bagikan Profil.
- Statistik Pengikut, Mengikuti, Total Suka, Karya.
- Tab Diposting, Disimpan, Dibeli.
- Tab Diposting kosong mengarahkan pengguna membuka Aset Saya dan mempublikasikan karya.
- Halaman Kreator & Afiliasi menampilkan royalti, komisi afiliasi, dan saldo.

## Posting eksternal Muller

Menu Posting Karya terpisah dari Galeri Kreator:

- Facebook berstatus sedang dikerjakan dan mempunyai tombol Hubungkan.
- Instagram, YouTube, TikTok, Threads, dan X berstatus segera hadir/nonaktif pada pengamatan.
- Belum ada akun terhubung dan riwayat posting kosong pada akun yang diamati.

## Perbandingan PIN MEDIA

PIN MEDIA lebih lengkap pada:

- profil kreator publik;
- komentar;
- follow dan filter kreator diikuti;
- laporan dan moderasi;
- referral 10% sebagai poin;
- poin kreator dari generate berhasil;
- tukar poin ke kredit 1:1;
- pencairan poin mulai Rp50.000;
- Gudang Prompt Pribadi akun;
- Prompt Tool gratis;
- Bantuan & Tiket;
- Admin stok supplier, order, pengguna, harga, payout, tiket, dan marketplace.

PIN MEDIA belum aktif/sama pada:

- auto-post resmi ke TikTok/Instagram/YouTube;
- tombol Jual Template langsung dari hasil Studio;
- bahan media asli template sebagai bagian formula yang dapat dipratinjau;
- verifikasi login marketplace setelah deploy terakhir.

---

# 13. Aset yang dapat diambil melalui API supplier

## Tersedia melalui API resmi

| Data/aset | Jalur | Penggunaan aman di PIN MEDIA |
|---|---|---|
| Katalog model | Endpoint models | Nama, mode, status, rasio, resolusi, batas input, varian |
| Harga model | Endpoint pricing | Harga dasar untuk markup dan guard perubahan besar |
| Opsi Motion Grafis | Endpoint motion options | Gaya, penulis, suara, harga, batas media |
| Contoh gaya Motion | Field sample bila tersedia | Preview melalui proxy PIN MEDIA, bukan file unduhan permanen |
| Contoh suara Motion | Field sample bila tersedia | Preview pemilih suara melalui proxy |
| Opsi Video Faceless | Endpoint faceless options | Jenis, penulis, suara, harga, batas media |
| Contoh suara/jenis Faceless | Field sample bila tersedia | Preview melalui proxy |
| Naskah Motion/Faceless | Endpoint scripts | Gratis sebelum render, revisi terbatas |
| Hasil generate | Endpoint tasks/status | Salin hasil ke storage PIN MEDIA sebelum URL kedaluwarsa |
| Hasil Motion/Faceless | Endpoint layanan/status | MP4, caption, hashtag |
| Saldo stok | Endpoint balance | Khusus Admin, tidak tampil ke pengguna |
| Media milik pengguna | Upload API | Foto/video/logo pengguna sesuai batas layanan |

## Tidak tersedia sebagai aset mentah

Supplier tidak menyediakan endpoint unduhan massal untuk:

- stok video mentah;
- stok foto mentah;
- musik latar mentah;
- voice pack/model TTS;
- file template Motion;
- ikon/animasi/font/elemen grafis template;
- thumbnail atau contoh setiap model;
- logo dan identitas visual supplier.

Stok visual, musik, dan suara Faceless hanya menyatu dalam MP4 final. Mengekstraknya untuk perpustakaan PIN MEDIA tidak aman secara lisensi.

## Status pengambilan PIN MEDIA

| Item | Status |
|---|---|
| Katalog dan harga | Live, sinkron otomatis, cache, guard perubahan biaya >20% |
| Opsi Motion | Live |
| Naskah Motion | Live |
| Contoh gaya/suara Motion | Proxy/tombol ada; tampilnya bergantung field supplier dan belum terverifikasi produksi |
| Opsi Faceless | Ter-deploy pada antrean terakhir; perlu verifikasi login/render |
| Contoh suara/jenis Faceless | Proxy ada bila field tersedia; belum terverifikasi produksi |
| Naskah Faceless | Ter-deploy; belum uji render berbayar |
| Saldo stok Admin | Live |
| Contoh setiap model | Tidak disediakan gratis; harus generate sendiri atau memakai aset berlisensi PIN MEDIA |
| Stok/musik/suara mentah | Tidak diambil |

---

# 14. Perkiraan kredit contoh aset

Perhitungan berikut adalah estimasi perencanaan, bukan izin render:

| Paket contoh | Biaya stok supplier | Harga jual setara |
|---|---:|---:|
| Motion prioritas 6 gaya/5 suara | 6.500 | 9.100 |
| Faceless prioritas 4 jenis/4 suara | 4.000 | 5.600 |
| Wajib hemat gabungan | 10.500 | 14.700 |
| Semua gaya Motion + jenis Faceless | 24.500 | 34.300 |
| 20 model prioritas | 16.196 | 22.650 |
| Semua 78 model tersedia | 235.720 | 316.760 |

Catatan:

- Contoh dari API opsi harus dicek lebih dulu karena dapat gratis.
- Render contoh tidak boleh dijalankan tanpa persetujuan pemilik untuk jumlah stok yang dipakai.
- Stok terakhir yang pernah terverifikasi sudah basi dan wajib dicek ulang sebelum keputusan render.
- Contoh model premium adalah bagian termahal; membuat semua contoh model bukan kebutuhan peluncuran.

---

# 15. Status PIN MEDIA per 18 Desember 2026

## Live/terverifikasi

- Landing dan dashboard.
- Guest dapat melihat-lihat; generate/upload/top-up/posting wajib login.
- Login Google dan OTP email.
- Anti-temp-mail.
- Katalog 81 model/350 varian.
- Studio Kreasi dan Studio Karakter.
- Motion Grafis.
- Prompt Tool gratis.
- Video Faceless supplier ter-deploy.
- Remake Video generate langsung ter-deploy.
- Dropdown custom bertema.
- Galeri Kreator sosial.
- Riwayat dan Aset Saya.
- Admin dan Stok Supplier.
- Admin dapat menambah/mengurangi kredit pengguna dengan alasan.
- Top-up manual mulai Rp5.000.
- Referral dan poin.
- Legal pages, Bantuan & Tiket lokal.
- Downloader konten milik sendiri/berizin.

## Ter-deploy tetapi perlu verifikasi login

- Marketplace formula gratis/berbayar 80:20.
- Gudang Prompt Pribadi akun.
- Panel Admin rapi dan badge antrean.
- Contoh suara/gaya dari API supplier.
- Alur Faceless sampai render berbayar.
- Alur Remake sampai render berbayar.
- Pembelian formula, unlock, remix, royalti, refund.

## Dibangun tetapi belum deploy

- Studio Kreasi sederhana satu panel:
  - tab Gambar/Video/Motion/Audio;
  - Prompt;
  - Model;
  - Mode dan referensi;
  - Rasio/Durasi/Resolusi/Jumlah;
  - Harga dan Generate;
  - Hasil.
- File deploy yang dibutuhkan hanya `dashboard.py` dan README opsional, tanpa menimpa `.env`, `bot.db`, atau `storage/`.

## Belum aktif atau belum sama

- QRIS otomatis: kode ada, gateway/kredensial/sandbox belum aktif.
- Auto-post TikTok/Instagram/YouTube: menunggu OAuth/API resmi.
- Kalodata: Coming Soon.
- Jira: kode ada, nonaktif sampai proyek/token diaktifkan pemilik.
- Suno/Qwen Voice Clone: tidak ada slug endpoint supplier yang terverifikasi.
- Model per detik tertentu: belum ditambahkan karena harga final perlu penguncian aman.
- Referensi Studio langsung dari Aset Saya/URL/TikTok: belum sama.
- Start Frame/End Frame berlabel eksplisit per model: perlu verifikasi UI.
- Riwayat render ringkas di kanan Studio: belum sama.
- Tombol Jual Template langsung dari hasil Studio: belum sama.
- Bahan media asli sebagai bagian formula marketplace: belum sama.
- Backup terjadwal dan uji restore: belum selesai.
- Repo GitHub masih publik: privatisasi adalah tindakan pemilik.
- Uji generate berbayar sungguhan: belum dilakukan tanpa persetujuan pemakaian stok.

---

# 16. Prioritas penyamaan Studio

Urutan yang paling bernilai tanpa menyalin aset:

1. **Deploy Studio sederhana** setelah persetujuan, lalu verifikasi mobile/desktop.
2. **Panel hasil dan riwayat ringkas** di kanan desktop dan bawah form mobile.
3. **Gunakan Kembali lengkap** dari hasil: model, prompt, mode, rasio, durasi, resolusi, jumlah, dan referensi milik pengguna.
4. **Jual Template dari hasil** yang membuka form marketplace dengan formula terisi.
5. **Referensi Dari Aset Saya** untuk foto/video/audio milik pengguna.
6. **Label Start Frame/End Frame** hanya pada model yang benar-benar mendukungnya.
7. **Kartu model lebih informatif:** kebutuhan input, durasi, resolusi, dan harga final/varian.
8. **Bahan media formula** dengan hak yang jelas, pratinjau aman, dan larangan mengunduh bahan berbayar sebelum unlock.
9. **Form Audio khusus** bila engine lagu resmi tersedia.
10. **Verifikasi marketplace login** sebagai kreator dan pembeli sebelum promosi.

## Prinsip akhir

PIN MEDIA menyamai **fungsi dan kemudahan alur**, bukan menyalin aset, merek, prompt kreator, atau identitas visual Muller. Keunggulan PIN MEDIA yang dipertahankan:

- Prompt Tool gratis;
- Gudang Prompt Pribadi;
- komentar dan profil kreator publik;
- referral/poin;
- Admin stok dan operasional;
- tema hitam hangat, ivory, dan emas;
- supplier tersembunyi dari pengguna;
- harga jual dan refund yang transparan.
