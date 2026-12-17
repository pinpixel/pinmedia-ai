# Riset Supplier API Lebih Murah dari Muller — PIN MEDIA AI

Tanggal: 17 Desember 2026. Kurs patokan: **1 USD = Rp18.400** (mid-market 17 Des 2026).
Biaya Muller: 1 kredit = Rp1, dari `HARGA-MULLER-2026-12-17.md` (terverifikasi cocok endpoint resmi Muller).

## Kesimpulan utama

**Muller jauh lebih murah dari hampir semua aggregator global dan provider langsung.**
Harga Muller dalam rupiah setara hanya beberapa sen dolar: gambar ekonomis Rp150 = $0,008,
video ekonomis Muse 10 detik Rp300 = $0,016, Omni Flash 10 detik Rp400 = $0,022.
Aggregator global termurah (Kie.ai) menjual gambar setara Rp368 dan video 10 detik
Rp13.892 — berkali lipat biaya Muller. Penyebabnya: Muller harga lokal Indonesia,
supplier global harga dolar.

Pengecualian sempit:
- **Suno**: Kie.ai ±$0,06/request (≈Rp1.104, biasanya 2 track) vs Muller Rp1.250/lagu —
  sekitar 12% lebih murah, tetapi jalur Suno pihak ketiga tidak resmi (API resmi Suno
  masih beta partner, belum publik) sehingga berisiko putus/hak komersial tidak jelas.
- **Model yang tidak ada / sering tutup di Muller**: aggregator global berguna sebagai
  cadangan ketersediaan, bukan penghematan.

Rekomendasi: **Muller tetap supplier utama**. Siapkan Kie.ai sebagai cadangan kedua
(deposit kecil dulu) untuk Suno dan saat model Muller tutup; fal.ai/WaveSpeed sebagai
cadangan premium yang lebih stabil. Jangan pindah supplier utama demi harga — tidak ada
yang mengalahkan Muller saat ini.

## Perbandingan biaya (rupiah)

Catatan: durasi/resolusi antar supplier tidak selalu identik; angka video dinormalkan
ke klip ±10 detik (Veo 8 detik, sesuai format aslinya).

### Gambar per gambar

| Model | Muller | Kie.ai | Runware | Google langsung | fal.ai | Replicate | WaveSpeed |
|---|---:|---:|---:|---:|---:|---:|---:|
| Nano Banana ekonomis 1K | **Rp150** | Rp368 (2.1) | Rp618 (NB3) | Rp618 | Rp732 | Rp618 (2.1) | — |
| Nano Banana Pro 1K | **Rp875** | Rp1.656 | — | Rp2.466 | Rp2.760 | Rp2.760 | Rp2.576* |
| GPT Image 1K | **Rp216** (2.6) | Rp552 (GPT Image 2) | — | — | — | — | Rp442 (2.5) |
| Seedream | **Rp345** (5.5 1K) | Rp598 (4.5) | Rp368 (5.5) | — | — | — | Rp745 (5 Pro) |

*WaveSpeed Nano Banana Pro $0,14 dari tabel perbandingan 5 Okt 2026.

### Video per klip ±10 detik (Veo 8 detik)

| Model | Muller | Kie.ai | PiAPI | fal.ai / Kling langsung | WaveSpeed | AIML API | Replicate |
|---|---:|---:|---:|---:|---:|---:|---:|
| Video ekonomis (Muse 10s) | **Rp300** | — | — | — | — | — | — |
| Omni Flash 10s | **Rp400** | — | — | — | — | — | — |
| Veo 3.1 Lite 8s | **Rp800** | Rp2.760 | — | Rp7.360 (Google) | — | Rp9.568 | — |
| Veo 3.1 Fast 8s | — | Rp5.520 | — | Rp14.720 (Google $0,10/dtk) | — | — | — |
| Kling 3.0 Std 10s tanpa audio | ±Rp15.100 (est. dari rentang) | Rp13.892 | Rp18.400 | Rp15.456 | — | Rp20.093 | Rp30.912 |
| Kling 2.6 Std 10s | — | — | **Rp7.176** | Rp7.728 (Kling langsung $0,042/dtk) | — | — | — |
| Kling 4.0 10s 720p | est. mulai Rp15.375 | — | — | Rp28.888 (fal $0,157/dtk) | Rp25.999 | — | — |
| Seedance 2.5 | est. mulai Rp11.875 | Rp10.488 (Seedance 2, $0,057/dtk) | mulai $0,14/dtk | — | $0,162/dtk 480p | — | — |

Kling kelas premium adalah satu-satunya area harga global mendekati Muller
(Kie.ai Kling 3.0 ±8% di bawah estimasi Muller), karena harga premium Muller
memang mendekati harga dolar. Model ekonomis Muller tidak terkejar.

### Musik per lagu

| Model | Muller | Kie.ai | Lainnya |
|---|---:|---:|---|
| Suno | Rp1.250 | **±Rp1.104** ($0,06, ±2 track) | Suno resmi: belum ada API publik |
| Lyria 3.5 / Clip | Rp1.200 / Rp950 | — | Google langsung tidak menjual per lagu setara |

## Syarat pembayaran, API key, minimum deposit

| Supplier | Pembayaran | API key | Minimum / catatan |
|---|---|---|---|
| Muller (utama) | QRIS rupiah, top up mulai Rp5.000–10.000 | Sudah punya, saldo kredit sama web/bot/API | Paling ringan untuk Indonesia |
| Kie.ai | Prepaid kredit dolar (kartu), 1 kredit ≈ $0,005, tidak kedaluwarsa, gagal tidak ditagih | Daftar + buat key, 80 kredit gratis awal | Bonus 10% top up $1.250; harga 30–50% di bawah API resmi, tetapi status reseller tidak dinyatakan — risiko jalur tidak resmi, terutama Suno/Veo |
| fal.ai | Prepaid kredit dolar (kartu) | Daftar + key | Stabil, katalog besar; Veo 3.1 di fal dihentikan 17 Nov 2026 |
| WaveSpeed | Prepaid kredit dolar, tanpa langganan | Satu key semua model, $1 kredit gratis akun baru | Harga setara fal untuk Kling, lebih murah sebagian gambar |
| Replicate | Kartu, bayar per output/compute | Daftar + token | Kling 2× harga fal; bagus untuk Seedance/Wan/gambar tertentu |
| PiAPI | Prepaid kredit kartu/USDT + paket fitur opsional $15–100/bln | Daftar + key, kredit gratis awal | Riwayat API tidak resmi hilang (Midjourney/Suno dihentikan) — risiko keandalan |
| Runware | Prepaid dolar, **tanpa minimum spend**, saldo tidak kedaluwarsa | Daftar + key | Gambar model murah sangat murah (Seedream 5.5 $0,02) tetapi tetap di atas Muller |
| AIML API | Prepaid dolar | Daftar + key | Harga cenderung di atas fal/Kie, tabel harga membingungkan (dua angka per model) |
| Google (Gemini/Vertex) | Billing Google Cloud (kartu), API key Gemini | Akun Google Cloud | Veo/Nano Banana resmi; harga penuh dolar |
| Kling langsung | Paket unit prepaid 180 hari | Akun developer Kling | Paket berbayar mulai ±$500 (Kling 4.0) / $700 (model lama); trial kecil terbatas — modal besar |
| Suno langsung | — | Belum ada API publik (beta partner) | Jangan bangun di atas wrapper tidak resmi tanpa cadangan |
| ByteDance Seedance langsung | Via BytePlus ModelArk, billing dolar | Akun BytePlus | Perlu verifikasi; harga token, cek saat volume naik |

Semua supplier global butuh pembayaran dolar (kartu internasional/virtual card) dan
terkena kurs + biaya konversi, yang memperlebar selisih terhadap Muller.

## Rekomendasi supplier

1. **Utama: Muller.** Termurah mutlak untuk gambar, video ekonomis, Omni, Veo Lite,
   motion, dan mayoritas katalog. Margin PIN MEDIA (standar ×1,40, premium ×1,30)
   hanya masuk akal di atas biaya Muller.
2. **Cadangan kedua: Kie.ai, deposit kecil ($10–25 dulu).** Untuk Suno (sedikit lebih
   murah), Kling premium, dan saat model ekonomis Muller tutup. Uji kualitas,
   kecepatan, refund gagal, dan stabilitas sebelum deposit besar. Perlakukan sebagai
   jalur tidak resmi: jangan janjikan SLA ke user.
3. **Cadangan premium stabil: fal.ai atau WaveSpeed.** Bila butuh Kling/Seedance
   dengan keandalan tinggi dan harga transparan per detik; siapkan hanya bila ada
   order premium yang marginnya menutup biaya dolar.
4. **Hindari sebagai utama:** PiAPI (riwayat layanan hilang), AIML API (mahal +
   harga tidak jelas), Replicate untuk Kling (2× fal), Kling langsung (paket
   $500+), wrapper Suno tanpa cadangan.
5. **Pantau:** API resmi Suno (beta partner) dan harga BytePlus Seedance bila volume
   premium naik; negosiasi harga grosir ke Muller lebih bernilai daripada pindah
   supplier, mengingat selisih harga global.

## Sumber

- Daftar harga Muller rendi 17 Des 2026 + endpoint resmi Muller (verifikasi sebelumnya).
- fal.ai model pages via https://aiofmcity.net/blog/wavespeed-vs-fal-vs-replicate dan https://fal.ai/learn/tools/kling-api
- WaveSpeed https://wavespeed.ai/openrouter-alternative (harga 17 Des 2026)
- Kie.ai https://www.bitdoze.com/kie-ai-review/ dan https://the-ai-future.com/reviews/kie-ai
- PiAPI https://piapi.ai/models dan https://aivideoapis.com/providers/piapi/
- Runware https://runware.ai/pricing dan https://runware.ai/docs/models-api/pricing
- AIML API https://aivideoapis.com/providers/aimlapi/
- Replicate/fal/Google https://www.teamday.ai/blog/ai-api-pricing-comparison-2026
- Google Veo/Nano Banana https://benchlm.ai/media-pricing
- Kling langsung https://vynaris.com/blog/kling-api-pricing
- Suno resmi https://mozartai.com:443/developers/compare/does-suno-have-an-api
- Kurs USD/IDR ±18.400, 17 Des 2026 (Finnhub/Wise mid-market).
