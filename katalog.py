#!/usr/bin/env python3
"""Satu sumber katalog + harga PIN MEDIA AI (web & bot).

Biaya dasar diambil dari katalog publik Muller AI
(GET https://mullerai.id/api/open/v1/pricing, tanpa kunci).
Harga jual dua tingkat dari biaya Muller: model standar x MARKUP
(1,40), model premium x MARKUP_PREMIUM (1,30) agar tidak kemahalan.
Dibulatkan ke atas ke kelipatan 10 kredit, lantai mutlak x LANTAI.
1 kredit = Rp1.

- Cache lokal `katalog_cache.json` di folder yang sama; TTL dari
  env KATALOG_TTL_DETIK (default 3600 detik). Refresh jalan di
  thread latar, tidak memblokir bot/web.
- Bila Muller gagal dihubungi: pakai cache terakhir; bila cache
  belum ada: pakai biaya awal (seed) di bawah.
- Perubahan biaya >20% dari biaya aktif DITAHAN: harga jual lama
  tetap dipakai, perubahan dicatat di cache bagian "tertahan".
  Admin menyetujui dengan:  python3 katalog.py --setujui
  (atau env KATALOG_SETUJUI_BESAR=1 untuk menerima otomatis).
- Cek tabel harga saat ini:  python3 katalog.py --cek
"""
import json, math, os, re, threading, time, urllib.request

MARKUP = float(os.environ.get("KATALOG_MARKUP", "1.40"))
MARKUP_PREMIUM = float(os.environ.get("KATALOG_MARKUP_PREMIUM", "1.30"))
LANTAI = float(os.environ.get("KATALOG_LANTAI", "1.30"))
TTL = int(os.environ.get("KATALOG_TTL_DETIK", "3600"))
AMBANG_TAHAN = 0.20  # perubahan biaya >20% ditahan
URL_PRICING = os.environ.get(
    "MULLER_PRICING_URL", "https://mullerai.id/api/open/v1/pricing")
URL_MODELS = os.environ.get(
    "MULLER_MODELS_URL", "https://mullerai.id/api/open/v1/models")
FOLDER = os.path.dirname(os.path.abspath(__file__))
BERKAS_CACHE = os.path.join(FOLDER, "katalog_cache.json")

# Penawaran kita: kunci callback -> (model Muller, jenis, durasi detik,
# biaya awal Muller dalam kredit). Biaya awal = harga Muller yang
# diketahui saat modul ini dibuat (17 Des 2026) atau perkiraan dari
# harga jual lama / 1,30; akan diganti hasil sinkronisasi Muller.
PENAWARAN = {
 "m_muse": ("muse", "video", 10, 300),
 "m_omni": ("omni-flash", "video", 10, 400),
 "m_omni15": ("omni-flash", "video", 15, 500),
 "m_wan": ("wan-3-0", "video", 10, 3885),
 "m_seedmini": ("seedance-2-0-mini", "video", 10, 4146),
 "m_kling25": ("kling-2-5-turbo-pro", "video", 10, 4323),
 "m_kling3": ("kling-3-0", "video", 10, 7550),
 "m_kling3t": ("kling-3-0-turbo", "video", 10, 9331),
 "m_seed25": ("seedance-2-5", "video", 10, 11875),
 "m_kling4": ("kling-4-0", "video", 10, 14762),
 "m_veolite": ("veo-3-1-lite-v7", "video", 8, 800),
 "m_groklite": ("grok-1-5-lite-v6", "video", 10, 446),
 "m_grok15": ("grok-1-5-r1", "video", 10, 1154),
 "m_seed2": ("seedance-2-15s-v5", "video", 15, 4154),
 "m_kling25t": ("kling-2-5-turbo-10s-v5", "video", 10, 4154),
 "m_kling21": ("kling-2-1-pro-10s-v5", "video", 10, 4154),
 "m_kling4v5": ("kling-4-20s-v5", "video", 20, 6754),
 "m_wanv1": ("wan-3-0-video-v1", "video", 10, 4000),
 "m_mc26std": ("mc-kling-2-6-std-30s-v1", "video", 30, 1150),
 "m_mc26pro": ("mc-kling-2-6-pro-30s-v1", "video", 30, 1900),
 "m_mc30std": ("mc-kling-3-0-std-30s-v1", "video", 30, 2650),
 "m_mc30pro": ("mc-kling-3-0-pro-30s-v1", "video", 30, 3000),
 "m_mcv8": ("kling-mc-2-6-std-v8", "video", 30, 2246),
 "m_wanmotion": ("wan-motion-15s-v11", "video", 15, 1508),
 "g_nb3v17": ("nano-banana-3-v17", "gambar", 0, 150),
 "g_nbpv17": ("nano-banana-pro-v17", "gambar", 0, 150),
 "g_nb3v7": ("nano-banana-3-v7", "gambar", 0, 200),
 "g_gpt26": ("gpt-image-2-6-flare", "gambar", 0, 216),
 "g_nb21": ("nano-banana-2-1", "gambar", 0, 325),
 "g_sd55": ("seedream-5-5", "gambar", 0, 346),
 "g_nb3": ("nano-banana-3", "gambar", 0, 500),
 "g_sd50p": ("seedream-5-pro", "gambar", 0, 700),
 "g_nbp": ("nano-banana-pro", "gambar", 0, 875),
 "g_upscale": ("upscale-hd", "gambar", 0, 325),
 "g_upscale_face": ("upscale-hd-face", "gambar", 0, 325),
 "g_upscale_pro": ("upscale-pro-high", "gambar", 0, 650),
 "g_upscale_ultra": ("upscale-pro-ultra", "gambar", 0, 810),
 "a_lyria_clip": ("lyria-clip-30s-r6", "musik", 30, 950),
 "a_lyria35": ("lyria-3-5-music-r6", "musik", 150, 1200),
 # Tambahan 17 Des 2026 malam: semua slug lain yang statusnya
 # "available" di GET /api/open/v1/models + punya baris harga
 # available di /pricing (cek langsung endpoint publik).
 # Biaya awal = varian available termurah, durasi = durasi varian
 # itu. Yang TIDAK dimasukkan: model per-detik video acuan
 # (genjutsu-v16, genjutsu-lite-v16, dan motion bermerek supplier)
 # karena total biaya bergantung panjang video acuan sehingga
 # harga jual tidak bisa dikunci sebelum generate; Suno & Qwen
 # Voice Clone tidak ada slug-nya di endpoint (tidak dikarang).
 "m_agnes": ("agnes-video-2-5", "video", 5, 1875),
 "m_grok15v": ("grok-1-5-video", "video", 10, 2590),
 "m_groklower": ("grok-lower-v6", "video", 10, 3150),
 "m_happyhorse": ("happyhorse-1-1", "video", 5, 5396),
 "m_happywan": ("happywan-45s-v15", "video", 5, 1500),
 "m_happywanp": ("happywan-prime-45s-v15", "video", 5, 1840),
 "m_mc26pro30": ("kling-2-6-pro-30s-v5", "video", 30, 3000),
 "m_kling3tv16": ("kling-3-0-turbo-v16", "video", 5, 3385),
 "m_kling3v16": ("kling-3-0-v16", "video", 5, 3950),
 "m_kling4r2v": ("kling-4-r2v-15s-v5", "video", 15, 6750),
 "m_magi2": ("magi-2", "video", 5, 9173),
 "m_mc26stdr3": ("mc-kling-2-6-standard-r3", "video", 30, 12800),
 "m_mc26pror3": ("mc-kling-2-6-pro-r3", "video", 30, 20500),
 "m_minimaxh3": ("minimax-h3-video", "video", 5, 1375),
 "m_omniext": ("omni-flash-extend-v3", "video", 10, 500),
 "m_omniext15": ("omni-flash-extend-15-detik-v3", "video", 15, 500),
 "m_omniv7": ("omni-flash-v7", "video", 10, 400),
 "m_pixverse": ("pixverse-v7-30s-v15", "video", 5, 1500),
 "m_seedminiv16": ("seedance-2-0-mini-v16", "video", 5, 1130),
 "m_seed2515": ("seedance-2-5-15s-v5", "video", 15, 6000),
 "m_seed2530": ("seedance-2-5-30s-v15", "video", 5, 3110),
 "m_seed25draft": ("seedance-2-5-draft-v16", "video", 5, 1500),
 "m_seed25flash": ("seedance-2-5-flash-30s-v15", "video", 5, 1610),
 "m_wan15v15": ("wan-3-0-15s-v15", "video", 5, 4030),
 "m_wan30v8": ("wan-3-0-30s-v8", "video", 5, 7300),
 "m_wanmax": ("wan-3-0-max-r5", "video", 5, 3250),
 "m_wanprime15": ("wan-3-0-prime-15s-v15", "video", 5, 7250),
 "m_wanprime30": ("wan-3-0-prime-30s-v8", "video", 30, 6750),
 "m_wan720p30": ("wan-3-720p-30s-v5", "video", 30, 8250),
 "g_faceswap": ("face-swap", "gambar", 0, 200),
 "g_gpt25f": ("gpt-image-2-5-flare", "gambar", 0, 1500),
 "g_gpt25fv17": ("gpt-image-2-5-flare-v17", "gambar", 0, 150),
 "g_gpt25s": ("gpt-image-2-5-sunburst", "gambar", 0, 1500),
 "g_gpt25sv17": ("gpt-image-2-5-sunburst-v17", "gambar", 0, 150),
 "g_gpt26fv15": ("gpt-image-2-6-flare-v15", "gambar", 0, 810),
 "g_gpt26s": ("gpt-image-2-6-sunburst", "gambar", 0, 216),
 "g_gpt26sv15": ("gpt-image-2-6-sunburst-v15", "gambar", 0, 810),
 "g_gpt2v17": ("gpt-image-2-v17", "gambar", 0, 150),
 "g_grokimg2": ("grok-image-2", "gambar", 0, 425),
 "g_nb3v15": ("nano-banana-3-v15", "gambar", 0, 570),
 "g_sd45": ("seedream-4-5", "gambar", 0, 650),
 "g_sd50lite": ("seedream-5-lite", "gambar", 0, 550),
 "f_multi": ("muse", "video", 10, 300),
 "f_ref": ("omni-flash", "video", 10, 400),
 "f_transform": ("nano-banana-3-v17", "gambar", 0, 150),
 "f_model": ("nano-banana-3-v7", "gambar", 0, 200),
 "f_voice": ("lyria-clip-30s-r6", "musik", 30, 950),
 "f_sharpen": ("video-upscaler-v13", "video", 5, 846),
 # Upscale Video web: model per-detik video acuan (maks 60 detik,
 # tanpa prompt). Durasi penawaran 1 = tarif 1 detik; total harga
 # dihitung server dari durasi video yang diupload user.
 "m_vupscale": ("video-upscaler-v13", "video", 1, 170),
 # Tambahan audit 19 Des 2026: model gambar baru available +
 # harga valid di katalog sistem render (150 kredit, per gambar).
 # Model per-detik baru (genjutsu/lipsync) TIDAK dimasukkan:
 # penagihan per detik video acuan/suara + batas minimumnya
 # belum didukung alur generate web, harga flat akan kurang tagih.
 "g_nb21v17": ("nano-banana-2-1-v17", "gambar", 0, 150),
 "g_nb2v17": ("nano-banana-2-v17", "gambar", 0, 150),
 "g_sd50v17": ("seedream-5-0-v17", "gambar", 0, 150),
 "g_sd55v17": ("seedream-5-5-v17", "gambar", 0, 150),
}


# Model premium: markup lebih rendah (x1,30) supaya nominal besar
# tidak kemahalan. Sisanya standar x1,40.
PREMIUM = {
    "m_kling25", "m_kling3", "m_kling3t", "m_seed25", "m_kling4",
    "m_veolite", "m_kling21", "m_kling4v5", "g_nbp",
    "m_happyhorse", "m_kling3tv16", "m_kling3v16", "m_kling4r2v",
    "m_magi2", "m_mc26stdr3", "m_mc26pror3", "m_seed2515",
    "m_seed2530", "m_wanmax",
}


# Model supplier yang namanya membawa merek supplier (mis. motion
# per-detik) TIDAK ditawarkan ke user: tidak ada di PENAWARAN, jadi
# tidak tampil di katalog dan tidak bisa digenerate. Motion Control
# yang dijual memakai model Kling/Wan di atas. nama_tampil() adalah
# pengaman kedua: slug/nama berlabel supplier tidak pernah dirender
# ke user/admin, diganti nama generik PIN MEDIA.
NAMA_TAMPIL = {
 "m_muse": "Muse", "m_omni": "Omni Flash", "m_omni15": "Omni Flash 15 detik",
 "m_wan": "Wan 3.0", "m_seedmini": "Seedance 2.0 Mini",
 "m_kling25": "Kling 2.5 Turbo Pro", "m_kling3": "Kling 3.0",
 "m_kling3t": "Kling 3.0 Turbo", "m_seed25": "Seedance 2.5",
 "m_kling4": "Kling 4.0", "m_veolite": "Veo 3.1 Lite",
 "m_groklite": "Grok 1.5 Lite", "m_grok15": "Grok 1.5",
 "m_seed2": "Seedance 2.0 15 detik", "m_kling25t": "Kling 2.5 Turbo",
 "m_kling21": "Kling 2.1 Pro", "m_kling4v5": "Kling 4.0 20 detik",
 "m_wanv1": "Wan 3.0 Video",
 "m_mc26std": "Motion Control Kling 2.6 Standard",
 "m_mc26pro": "Motion Control Kling 2.6 Pro",
 "m_mc30std": "Motion Control Kling 3.0 Standard",
 "m_mc30pro": "Motion Control Kling 3.0 Pro",
 "m_mcv8": "Motion Control Kling 2.6",
 "m_wanmotion": "Wan Motion 15 detik",
 "g_nb3v17": "Nano Banana 3", "g_nbpv17": "Nano Banana Pro",
 "g_nb3v7": "Nano Banana 3 Hemat", "g_gpt26": "GPT Image 2.6",
 "g_nb21": "Nano Banana 2.1", "g_sd55": "Seedream 5.5",
 "g_nb3": "Nano Banana 3 Pro", "g_sd50p": "Seedream 5.0 Pro",
 "g_nbp": "Nano Banana Pro Detail",
 "g_upscale": "Upscale HD Cepat", "g_upscale_face": "Upscale HD Wajah",
 "g_upscale_pro": "Upscale Pro High", "g_upscale_ultra": "Upscale Pro Ultra",
 "a_lyria_clip": "Lyria Clip 30 Detik", "a_lyria35": "Lyria 3.5 Music",
 "m_agnes": "Agnes Video 2.5", "m_grok15v": "Grok 1.5 Video",
 "m_groklower": "Grok Lower Video", "m_happyhorse": "HappyHorse 1.1",
 "m_happywan": "HappyWan 45 Detik",
 "m_happywanp": "HappyWan Prime 45 Detik",
 "m_mc26pro30": "Motion Control Kling 2.6 Pro 30 Detik",
 "m_kling3tv16": "Kling 3.0 Turbo V16", "m_kling3v16": "Kling 3.0 V16",
 "m_kling4r2v": "Kling 4 R2V 15 Detik", "m_magi2": "MAGI-2",
 "m_mc26stdr3": "Motion Control Kling 2.6 Standard Ori",
 "m_mc26pror3": "Motion Control Kling 2.6 Pro Ori",
 "m_minimaxh3": "Minimax H3 Video",
 "m_omniext": "Omni Flash Extend",
 "m_omniext15": "Omni Flash Extend 15 Detik",
 "m_omniv7": "Omni Flash V7", "m_pixverse": "PixVerse V7 30 Detik",
 "m_seedminiv16": "Seedance 2.0 Mini V16",
 "m_seed2515": "Seedance 2.5 15 Detik",
 "m_seed2530": "Seedance 2.5 30 Detik",
 "m_seed25draft": "Seedance 2.5 Draft",
 "m_seed25flash": "Seedance 2.5 Flash 30 Detik",
 "m_wan15v15": "Wan 3.0 15 Detik", "m_wan30v8": "Wan 3.0 30 Detik",
 "m_wanmax": "Wan 3.0 Max", "m_wanprime15": "Wan 3.0 Prime 15 Detik",
 "m_wanprime30": "Wan 3.0 Prime 30 Detik",
 "m_wan720p30": "Wan 3 720p 30 Detik",
 "g_faceswap": "Face Swap", "g_gpt25f": "GPT Image 2.5 Flare",
 "g_gpt25fv17": "GPT Image 2.5 Flare Hemat",
 "g_gpt25s": "GPT Image 2.5 Sunburst",
 "g_gpt25sv17": "GPT Image 2.5 Sunburst Hemat",
 "g_gpt26fv15": "GPT Image 2.6 Flare V15",
 "g_gpt26s": "GPT Image 2.6 Sunburst",
 "g_gpt26sv15": "GPT Image 2.6 Sunburst V15",
 "g_gpt2v17": "GPT Image 2 Hemat", "g_grokimg2": "Grok Image 2.0",
 "g_nb3v15": "Nano Banana 3 V15", "g_sd45": "Seedream 4.5",
 "g_sd50lite": "Seedream 5.0 Lite",
 "f_multi": "Multi Foto ke Video", "f_ref": "Video Referensi",
 "f_transform": "Transformasi Foto", "f_model": "Foto Model AI",
 "f_voice": "Studio Suara", "f_sharpen": "Video Upscaler",
 "m_vupscale": "Upscale Video",
 "g_nb21v17": "Nano Banana 2.1 Hemat",
 "g_nb2v17": "Nano Banana 2 Hemat",
 "g_sd50v17": "Seedream 5.0 Hemat",
 "g_sd55v17": "Seedream 5.5 Hemat",
 "downloader": "Video Downloader",
 "downloader_tiktok": "Downloader TikTok",
 "downloader_youtube": "Downloader YouTube",
 "downloader_instagram": "Downloader Instagram Reels",
 "downloader_facebook": "Downloader Facebook Reels",
}


def teks_tampil(teks):
    """Bersihkan label/deskripsi/pesan dinamis sebelum tampil ke user.

    PIN MEDIA berdiri sendiri di semua tampilan: nama layanan render
    internal dan kata supplier diganti istilah sistem render PIN MEDIA.
    """
    hasil = str(teks or "")
    hasil = re.sub(r"https?://(?:www\.)?mullerai\.id\S*",
                   "server PIN MEDIA", hasil, flags=re.I)
    hasil = re.sub(r"\bmullerai\.id\b", "pinmedia.biz.id", hasil, flags=re.I)
    hasil = re.sub(r"\bMuller(?:\s+AI)?\b", "PIN MEDIA", hasil, flags=re.I)
    hasil = re.sub(r"\bsupplier\b", "sistem render", hasil, flags=re.I)
    return hasil


def nama_tampil(kunci=None, model=None):
    if kunci == "motion_grafis":
        return "Motion Grafis"
    if kunci == "faceless_video":
        return "Video Faceless"
    if kunci in NAMA_TAMPIL:
        return NAMA_TAMPIL[kunci]
    slug = str(model or (PENAWARAN.get(kunci) or ("",))[0] or "")
    rendah = slug.lower()
    if "muller" in rendah or "supplier" in rendah:
        if "motion" in rendah:
            return "Motion Control"
        if "lipsync" in rendah:
            return "Lipsync AI"
        if "upscale" in rendah:
            return "Upscale AI"
        return "Model AI PIN MEDIA"
    # Slug teknis tidak ditampilkan mentah ke pengguna.
    return slug.replace("-", " ").replace("_", " ").title()


def tier(kunci):
    return "premium" if kunci in PREMIUM else "standar"


def markup(kunci=None):
    return MARKUP_PREMIUM if kunci in PREMIUM else MARKUP


# Lima model ini menagih tarif per detik untuk detik hasil DAN detik
# video acuan pada mode yang memakai video (Referensi Multi/Video ke
# Video). Harga varian katalog adalah harga detik hasil saja; total
# wajib dihitung dengan harga_total_video_acuan() sebelum generate.
MODEL_HARGA_VIDEO_ACUAN = {
    "m_happywan", "m_happywanp", "m_pixverse",
    "m_wan15v15", "m_wanprime15",
}


def harga_total_video_acuan(kunci, varian, detik_acuan):
    """(harga_jual, biaya_sistem) untuk hasil + video acuan.

    Tarif per detik diturunkan dari varian terpilih (harga/biaya
    varian dibagi durasi hasil), lalu dikali total detik hasil +
    detik acuan terpakai. Detik acuan dibulatkan ke atas ke detik
    utuh agar tidak kurang tagih. Model lain: harga varian apa adanya.
    """
    harga = int((varian or {}).get("harga") or 0)
    biaya = int((varian or {}).get("biaya_supplier") or 0)
    if kunci not in MODEL_HARGA_VIDEO_ACUAN:
        return harga, biaya
    durasi_hasil = float((varian or {}).get("durasi") or 0)
    if durasi_hasil <= 0 or harga <= 0:
        return 0, 0
    acuan = max(0, math.ceil(float(detik_acuan or 0)))
    # Pecahan eksak: hindari 3300.0000004 ikut dibulatkan ke 3301.
    from fractions import Fraction
    faktor = Fraction(str(durasi_hasil + acuan)) / Fraction(str(durasi_hasil))
    total_harga = int(math.ceil(harga * faktor / 10) * 10)
    total_biaya = int(math.ceil(biaya * faktor)) if biaya else 0
    return total_harga, total_biaya


# Model per-detik murni: harga varian katalog adalah tarif 1 detik
# video acuan mengikuti resolusi hasil (Upscale Video). Total wajib
# dihitung dari durasi video upload tercatat di server sebelum
# kredit dipotong; detik dibulatkan ke atas, minimal 1 detik.
MODEL_PER_DETIK_VIDEO = {"m_vupscale"}


def harga_total_per_detik(kunci, varian, detik_acuan):
    """(harga_jual, biaya_sistem, detik_ditagih) tarif x detik."""
    harga = int((varian or {}).get("harga") or 0)
    biaya = int((varian or {}).get("biaya_supplier") or 0)
    if kunci not in MODEL_PER_DETIK_VIDEO or harga <= 0:
        return 0, 0, 0
    detik = max(1, math.ceil(float(detik_acuan or 0)))
    return harga * detik, biaya * detik, detik


def harga_jual(biaya, kunci=None):
    """Biaya Muller -> harga jual kredit (1 kredit = Rp1)."""
    if not biaya or biaya <= 0:
        return 0
    target = max(biaya * markup(kunci), biaya * LANTAI)
    return int(math.ceil(target / 10.0) * 10)


def _bangun(biaya_per_kunci):
    return {k: (model, jenis,
                harga_jual(biaya_per_kunci.get(k, awal), k), durasi)
            for k, (model, jenis, durasi, awal) in PENAWARAN.items()}


def info_harga():
    """Rincian biaya supplier internal + margin + harga jual,
    untuk konsol admin (Harga & margin)."""
    with _KUNCI:
        return {k: {"model": nama_tampil(k), "jenis": PENAWARAN[k][1],
                    "durasi": PENAWARAN[k][2], "tier": tier(k),
                    "biaya_supplier": _biaya.get(k, PENAWARAN[k][3]),
                    "markup": markup(k),
                    "harga_jual": harga_jual(
                        _biaya.get(k, PENAWARAN[k][3]), k),
                    "tersedia": tersedia_model(k)}
                for k in PENAWARAN}


# RLock: info_harga/pilih_varian memanggil varian() di dalam kunci.
_KUNCI = threading.RLock()
_biaya = {k: awal for k, (_, _, _, awal) in PENAWARAN.items()}
_tertahan = {}
_varian = {}
_metadata = {}
_terakhir_sinkron = 0
# Dict hidup: main.py memegang referensi ini; refresh mengubah isinya
# di tempat supaya web & bot selalu membaca harga terbaru.
MODELS = _bangun(_biaya)


def _muat_cache():
    global _terakhir_sinkron
    try:
        with open(BERKAS_CACHE, encoding="utf-8") as f:
            data = json.load(f)
        biaya = {k: int(v) for k, v in (data.get("biaya") or {}).items()
                 if k in PENAWARAN and int(v) > 0}
        if biaya:
            _biaya.update(biaya)
            MODELS.update(_bangun(_biaya))
        _tertahan.update(data.get("tertahan") or {})
        varian = data.get("varian") or {}
        if isinstance(varian, dict):
            _varian.update({k: v for k, v in varian.items()
                            if k in PENAWARAN and isinstance(v, list)})
        metadata = data.get("metadata") or {}
        if isinstance(metadata, dict):
            _metadata.update({k: v for k, v in metadata.items()
                              if k in PENAWARAN and isinstance(v, dict)})
        _terakhir_sinkron = int(data.get("ts") or 0)
    except Exception:
        pass  # cache rusak/tidak ada -> seed


def _simpan_cache():
    try:
        tmp = BERKAS_CACHE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"ts": _terakhir_sinkron, "biaya": _biaya,
                       "tertahan": _tertahan, "varian": _varian,
                       "metadata": _metadata}, f)
        os.replace(tmp, BERKAS_CACHE)
    except OSError:
        pass


def _biaya_dari_pricing(baris):
    """Pilih biaya Muller per penawaran dari baris /pricing.

    Cocokkan model + durasi (durasi kosong untuk gambar/per-detik).
    Mode teks/default didahulukan; di antara varian resolusi ambil
    yang termurah yang tersedia (resolusi bawaan generate kita).
    Baris per_second dikali durasi penawaran.
    """
    hasil = {}
    for kunci, (model, _jenis, durasi, _awal) in PENAWARAN.items():
        kandidat = []
        for r in baris:
            if r.get("model") != model or not r.get("available", True):
                continue
            harga = r.get("price")
            if not isinstance(harga, (int, float)) or harga <= 0:
                continue
            if r.get("unit") == "per_second":
                if not durasi:
                    continue
                total = harga * durasi
            else:
                if durasi and r.get("duration") not in (durasi, None):
                    continue
                if not durasi and r.get("duration"):
                    continue
                total = harga
            prioritas_mode = 0 if r.get("mode") in ("text", "default", None) else 1
            kandidat.append((prioritas_mode, total))
        if kandidat:
            kandidat.sort()
            hasil[kunci] = int(round(kandidat[0][1]))
    return hasil


def _varian_dari_pricing(baris):
    """Semua varian mode/durasi/resolusi per penawaran dari /pricing.

    Biaya supplier disimpan internal; yang keluar ke web hanya harga
    jual PIN MEDIA. Baris per-detik hanya dipakai model
    MODEL_PER_DETIK_VIDEO (tarif 1 detik, total dihitung dari durasi
    upload); penawaran tetap lain tidak memakainya.
    """
    hasil = {}
    for kunci, (model, jenis, durasi_awal, awal) in PENAWARAN.items():
        daftar = []
        for r in baris:
            if r.get("model") != model:
                continue
            if r.get("unit") == "per_second" \
                    and kunci not in MODEL_PER_DETIK_VIDEO:
                continue
            harga = r.get("price")
            if not isinstance(harga, (int, float)) or harga <= 0:
                continue
            modes = r.get("modes") or ([r.get("mode")] if r.get("mode") else ["default"])
            modes = [str(m) for m in modes if m]
            daftar.append({
                "mode": modes[0] if modes else "default",
                "modes": modes or ["default"],
                "durasi": r.get("duration"),
                "resolusi": r.get("resolution"),
                "biaya_supplier": int(round(harga)),
                "tersedia": bool(r.get("available", True)),
                "perkiraan": r.get("price_type") == "estimate",
                "per_detik": r.get("unit") == "per_second",
            })
        # Dedupe varian identik, dahulukan yang tersedia dan termurah.
        unik = {}
        for v in daftar:
            tanda = (tuple(v["modes"]), v["durasi"], v["resolusi"])
            lama = unik.get(tanda)
            if lama is None or (v["tersedia"], -v["biaya_supplier"]) > \
                    (lama["tersedia"], -lama["biaya_supplier"]):
                unik[tanda] = v
        daftar = sorted(unik.values(), key=lambda v: (
            not v["tersedia"], v["biaya_supplier"], v["durasi"] or 0,
            str(v["resolusi"] or "")))
        if not daftar:
            # Sinkron pricing berhasil tetapi model ini tidak punya
            # baris harga tetap yang valid (hilang dari pricing,
            # hanya per-detik, atau harga 0): jangan tampil bisa
            # dibeli dengan harga seed. Sebelum sinkron pertama
            # varian() tetap memakai seed agar katalog awal jalan.
            daftar = [{
                "mode": "default", "modes": ["default"],
                "durasi": durasi_awal or None, "resolusi": None,
                "biaya_supplier": _biaya.get(kunci, awal),
                "tersedia": False, "perkiraan": jenis == "gambar",
            }]
        hasil[kunci] = daftar
    return hasil


def varian(kunci):
    """Varian publik: harga jual saja, tanpa biaya supplier."""
    with _KUNCI:
        daftar = [dict(v) for v in _varian.get(kunci, [])]
    if not daftar:
        model, jenis, harga, durasi = MODELS[kunci]
        daftar = [{"mode": "default", "modes": ["default"],
                   "durasi": durasi or None, "resolusi": None,
                   "biaya_supplier": _biaya.get(kunci, 0),
                   "tersedia": True, "perkiraan": jenis == "gambar"}]
    # Status model dari /models yang jelas mati menutup semua
    # varian, walau baris pricing lama masih bilang tersedia.
    status_mati = str((_metadata.get(kunci) or {}).get("status") or "") \
        .lower() in ("unavailable", "disabled", "maintenance",
                     "offline", "inactive", "deprecated",
                     "coming_soon")
    hasil = []
    for v in daftar:
        biaya = int(v.get("biaya_supplier") or 0)
        harga = harga_jual(biaya, kunci)
        hasil.append({
            "mode": v.get("mode") or "default",
            "modes": v.get("modes") or ["default"],
            "durasi": v.get("durasi"),
            "resolusi": v.get("resolusi"),
            "harga": harga,
            # Harga 0 tidak pernah tampil bisa dibeli.
            "tersedia": bool(v.get("tersedia", True)) and harga > 0
                        and not status_mati,
            "perkiraan": bool(v.get("perkiraan")),
            "harga_video_acuan": kunci in MODEL_HARGA_VIDEO_ACUAN,
            "per_detik": kunci in MODEL_PER_DETIK_VIDEO,
        })
    return hasil


def tersedia_model(kunci):
    """True bila model punya minimal satu varian yang bisa dibeli.

    Model yang semua variannya mati (pricing hilang/harga null/
    status supplier unavailable) tidak boleh tampil berharga di
    katalog publik, daftar harga, atau tombol bot.
    """
    return any(v["tersedia"] and v["harga"] > 0 for v in varian(kunci))


def harga_mulai(kunci):
    """Harga jual termurah dari varian tersedia; 0 bila model mati."""
    harga = [v["harga"] for v in varian(kunci)
             if v["tersedia"] and v["harga"] > 0]
    return min(harga) if harga else 0


def pilih_varian(kunci, mode=None, durasi=None, resolusi=None):
    """Cari varian persis; return dict internal termasuk biaya.

    Dipakai server sebelum memotong kredit agar estimasi UI dan
    potongan nyata selalu berasal dari varian yang sama.
    """
    with _KUNCI:
        daftar = [dict(v) for v in _varian.get(kunci, [])]
    if not daftar:
        publik = varian(kunci)
        daftar = [dict(v, biaya_supplier=_biaya.get(kunci, 0))
                  for v in publik]
    mode = str(mode or "default")
    kandidat = []
    # Dua putaran: varian mode persis selalu menang. Bila pricing
    # supplier hanya memberi varian default (atau katalog belum
    # tersinkron sehingga baru ada harga seed default), varian
    # default model/durasi/resolusi yang sama dipakai sebagai dasar
    # harga mode lain (mis. Omni Flash reference untuk Remake).
    # Mode yang dikirim ke supplier tetap mode pilihan user.
    for mode_dicari in (mode, "default"):
        kandidat = []
        for v in daftar:
            modes = v.get("modes") or [v.get("mode") or "default"]
            if mode_dicari not in modes:
                continue
            if durasi not in (None, "") and v.get("durasi") not in (None, int(durasi)):
                continue
            if resolusi and v.get("resolusi") not in (None, resolusi):
                continue
            skor = 0
            if durasi not in (None, "") and v.get("durasi") == int(durasi):
                skor += 2
            if resolusi and v.get("resolusi") == resolusi:
                skor += 2
            kandidat.append((skor, -int(v.get("biaya_supplier") or 0), v))
        if kandidat or mode == "default":
            break
    if not kandidat:
        return None
    # Varian tersedia selalu menang atas varian mati, walau yang
    # mati cocok persis durasi/resolusi (UI mengurutkan sama, jadi
    # estimasi dan potongan tetap dari varian yang sama). Harga 0
    # dan status model mati ikut dianggap tidak tersedia.
    status_mati = str((_metadata.get(kunci) or {}).get("status") or "") \
        .lower() in ("unavailable", "disabled", "maintenance",
                     "offline", "inactive", "deprecated",
                     "coming_soon")
    for _skor, _neg, v in kandidat:
        v["harga"] = harga_jual(int(v.get("biaya_supplier") or 0), kunci)
        v["tersedia"] = bool(v.get("tersedia", True)) \
            and v["harga"] > 0 and not status_mati
    hidup = [x for x in kandidat if x[2]["tersedia"]]
    if hidup:
        kandidat = hidup
    kandidat.sort(key=lambda x: (x[0], x[1]), reverse=True)
    v = dict(kandidat[0][2])
    v["mode"] = mode
    v["harga_video_acuan"] = kunci in MODEL_HARGA_VIDEO_ACUAN
    v["per_detik"] = kunci in MODEL_PER_DETIK_VIDEO
    return v


def metadata(kunci):
    """Metadata publik model: deskripsi, rasio, mode & aturan media."""
    with _KUNCI:
        data = dict(_metadata.get(kunci) or {})
    if data:
        return data
    _model, jenis, _harga, _durasi = MODELS[kunci]
    # Cadangan sebelum metadata supplier tersinkron untuk model
    # yang aturan medianya menyimpang dari pola umum jenisnya
    # (sesuai GET /models 17 Des 2026).
    if kunci == "g_faceswap":
        return {"deskripsi": "", "aspek": [], "resolusi": [],
                "modes": [{"mode": "default", "label": "Ganti wajah",
                           "prompt": "optional",
                           "images": {"min": 2, "max": 2}}],
                "status": "available"}
    if kunci in ("m_omniext", "m_omniext15"):
        return {"deskripsi": "", "aspek": ["9:16", "16:9"],
                "resolusi": [],
                "modes": [{"mode": "default",
                           "label": "Perpanjang video acuan",
                           "prompt": "optional",
                           "images": {"min": 0, "max": 1},
                           "video": {"required": True,
                                     "max_seconds": 180}}],
                "status": "available"}
    if kunci == "m_omniv7":
        # Slug omni-flash-v7 di supplier: mode default saja (teks
        # atau 1 foto), rasio 9:16/16:9, 720p, 10/15 detik.
        # Fallback generik video (t2v/i2v/f2f/r2v/v2v, 1:1) salah
        # untuk model ini dan membuat varian tidak cocok.
        return {"deskripsi": "", "aspek": ["9:16", "16:9"],
                "resolusi": ["720p"], "resolusi_bawaan": "720p",
                "modes": [{"mode": "default",
                           "label": "Teks / foto ke video",
                           "prompt": "optional",
                           "images": {"min": 0, "max": 1}}],
                "status": "available"}
    if kunci in ("m_minimaxh3", "m_seed2515", "m_kling4r2v"):
        return {"deskripsi": "", "aspek": ["9:16", "16:9", "1:1"],
                "resolusi": [],
                "modes": [{"mode": "default" if kunci != "m_kling4r2v"
                           else "r2v",
                           "label": "Foto acuan ke video",
                           "prompt": "optional",
                           "images": {"min": 1, "max": 3}}],
                "status": "available"}
    if kunci == "m_vupscale":
        # Upscale Video: 1 video wajib maks 60 detik, tanpa prompt,
        # hasil 1080p/2K/4K, tarif per detik mengikuti resolusi.
        return {"deskripsi": "Jernihkan video buram jadi HD sampai 4K; "
                             "isi dan gerakan tetap sama. Harga per "
                             "detik video mengikuti resolusi hasil.",
                "aspek": [], "resolusi": ["1080p", "2k", "4k"],
                "resolusi_bawaan": "1080p",
                "modes": [{"mode": "default",
                           "label": "Video yang mau dijernihkan "
                                    "(maks 60 detik)",
                           "prompt": "not_used",
                           "images": {"min": 0, "max": 0},
                           "video": {"required": True,
                                     "min_seconds": 1,
                                     "max_seconds": 60}}],
                "status": "available"}
    motion = kunci.startswith("m_mc") or kunci == "m_wanmotion"
    if motion:
        modes = [{"mode": "default", "label": "Foto karakter + video gerakan",
                  "prompt": "optional", "images": {"min": 1, "max": 1},
                  "video": {"required": True}}]
        aspek = []
    elif jenis == "musik":
        modes = [{"mode": "default", "label": "Tema / lirik ke musik",
                  "prompt": "required", "images": {"min": 0, "max": 0}}]
        aspek = []
    elif kunci.startswith("g_upscale"):
        modes = [{"mode": "default", "label": "Perjelas 1 foto",
                  "prompt": "optional", "images": {"min": 1, "max": 1}}]
        aspek = []
    elif jenis == "gambar":
        modes = [{"mode": "default", "label": "Teks / foto acuan ke gambar",
                  "prompt": "required", "images": {"min": 0, "max": 3}}]
        aspek = ["9:16", "16:9", "1:1", "3:4", "4:3"]
    elif kunci == "m_omni":
        modes = [
            {"mode": "text", "label": "Teks ke video", "prompt": "required",
             "images": {"min": 0, "max": 0}},
            {"mode": "start_frame", "label": "Start Frame — foto frame pembuka",
             "prompt": "required", "images": {"min": 1, "max": 1}},
            {"mode": "ingredients", "label": "Racik 1-3 foto",
             "prompt": "required", "images": {"min": 1, "max": 3}},
            {"mode": "reference", "label": "Tiru gerakan video acuan",
             "prompt": "optional", "images": {"min": 0, "max": 1},
             "video": {"required": True, "min_seconds": 3,
                       "max_seconds": 10}},
        ]
        aspek = ["9:16", "16:9"]
    elif kunci == "m_muse":
        modes = [{"mode": "default", "label": "Teks / foto ke video",
                  "prompt": "required", "images": {"min": 0, "max": 5}}]
        aspek = ["9:16", "16:9", "1:1"]
    else:
        modes = [
            {"mode": "t2v", "label": "Teks ke video", "prompt": "required",
             "images": {"min": 0, "max": 0}},
            {"mode": "i2v", "label": "Foto ke video", "prompt": "optional",
             "images": {"min": 1, "max": 3}},
            {"mode": "f2f", "label": "Start Frame → End Frame", "prompt": "optional",
             "images": {"min": 2, "max": 2}},
            {"mode": "r2v", "label": "Referensi multi", "prompt": "optional",
             "images": {"min": 1, "max": 5},
             "video": {"required": False, "max_seconds": 15}},
            {"mode": "v2v", "label": "Video ke video", "prompt": "optional",
             "images": {"min": 0, "max": 1},
             "video": {"required": True, "max_seconds": 15}},
        ]
        aspek = ["9:16", "16:9", "1:1"]
    return {"deskripsi": "", "aspek": aspek, "resolusi": [],
            "modes": modes, "status": "available"}


def _metadata_dari_models(daftar):
    per_model = {str(m.get("id")): m for m in daftar if isinstance(m, dict)}
    hasil = {}
    for kunci, (model, _jenis, _durasi, _awal) in PENAWARAN.items():
        m = per_model.get(model)
        if not m:
            continue
        modes = []
        for mode in m.get("modes") or []:
            if not isinstance(mode, dict) or not mode.get("mode"):
                continue
            label_mode = teks_tampil(mode.get("label") or mode["mode"])
            if str(mode["mode"]) == "f2f":
                label_mode = "Start Frame \u2192 End Frame"
            elif str(mode["mode"]) in ("start_frame", "start-frame"):
                label_mode = "Start Frame \u2014 foto frame pembuka"
            elif str(mode["mode"]) in ("end_frame", "end-frame"):
                label_mode = "End Frame \u2014 foto frame penutup"
            bersih = {"mode": str(mode["mode"]),
                      "label": label_mode,
                      "prompt": str(mode.get("prompt") or "optional")}
            for field in ("images", "video", "audio"):
                if isinstance(mode.get(field), dict):
                    bersih[field] = {
                        k: mode[field].get(k)
                        for k in ("min", "max", "required",
                                  "min_seconds", "max_seconds")
                        if mode[field].get(k) is not None}
            modes.append(bersih)
        hasil[kunci] = {
            "deskripsi": teks_tampil(m.get("description") or ""),
            "aspek": [str(x) for x in (m.get("aspect_ratios") or [])],
            "resolusi": [str(x) for x in (m.get("resolutions") or [])],
            "resolusi_bawaan": m.get("default_resolution"),
            "modes": modes,
            "status": str(m.get("status") or "available"),
        }
    return hasil


def sinkron(paksa=False, setujui_besar=False):
    """Ambil harga Muller; kembalikan ringkasan perubahan.

    Gagal jaringan -> katalog lama tetap dipakai (fallback).
    Perubahan biaya >20% ditahan kecuali setujui_besar.
    """
    global _terakhir_sinkron
    # Model baru di PENAWARAN yang belum punya metadata/varian di
    # cache memaksa sinkron sekarang, tidak menunggu TTL habis,
    # agar mode & aturan medianya benar sejak deploy pertama.
    with _KUNCI:
        belum_lengkap = any(k not in _metadata or k not in _varian
                            for k in PENAWARAN if not k.startswith("f_"))
    if not paksa and not belum_lengkap \
            and time.time() - _terakhir_sinkron < TTL:
        return {"status": "cache", "berubah": {}, "tertahan": dict(_tertahan)}
    try:
        req = urllib.request.Request(
            URL_PRICING, headers={"Accept": "application/json",
                                  "User-Agent": "pinmedia-ai/katalog"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        baris = data.get("data") or data.get("pricing") or []
        if not baris:
            raise ValueError("pricing kosong")
    except Exception as e:
        return {"status": f"gagal: {e}", "berubah": {},
                "tertahan": dict(_tertahan)}
    metadata_baru = {}
    try:
        req_m = urllib.request.Request(
            URL_MODELS, headers={"Accept": "application/json",
                                 "User-Agent": "pinmedia-ai/katalog"})
        with urllib.request.urlopen(req_m, timeout=20) as resp_m:
            data_m = json.loads(resp_m.read().decode("utf-8"))
        metadata_baru = _metadata_dari_models(data_m.get("models") or [])
    except Exception:
        metadata_baru = {}
    baru = _biaya_dari_pricing(baris)
    varian_baru = _varian_dari_pricing(baris)
    berubah = {}
    with _KUNCI:
        for kunci, biaya_baru in baru.items():
            lama = _biaya.get(kunci, 0)
            if lama and abs(biaya_baru - lama) / lama > AMBANG_TAHAN \
                    and not setujui_besar \
                    and os.environ.get("KATALOG_SETUJUI_BESAR") != "1":
                _tertahan[kunci] = {"lama": lama, "baru": biaya_baru,
                                    "ts": int(time.time())}
                continue
            _tertahan.pop(kunci, None)
            if biaya_baru != lama:
                berubah[kunci] = (lama, biaya_baru)
                _biaya[kunci] = biaya_baru
        # Varian: perubahan biaya >20% pada varian yang sama ditahan
        # di harga lama sampai admin menyetujui harga tertahan.
        for kunci, daftar in varian_baru.items():
            lama_daftar = _varian.get(kunci) or []
            lama_map = {(tuple(v.get("modes") or []), v.get("durasi"),
                         v.get("resolusi")): v for v in lama_daftar}
            hasil = []
            # Varian baru tanpa riwayat: bila biaya representatif berubah
            # >20% dan ditahan, skala varian ke biaya lama agar harga
            # jual tidak melonjak sebelum persetujuan admin.
            faktor_tahan = 1.0
            if not lama_map and kunci in baru and _biaya.get(kunci) \
                    and not setujui_besar \
                    and os.environ.get("KATALOG_SETUJUI_BESAR") != "1" \
                    and abs(baru[kunci] - _biaya[kunci]) / _biaya[kunci] > AMBANG_TAHAN:
                faktor_tahan = _biaya[kunci] / baru[kunci]
            for v in daftar:
                if faktor_tahan != 1.0:
                    v = dict(v, biaya_supplier=max(1, int(round(
                        v["biaya_supplier"] * faktor_tahan))))
                tanda = (tuple(v.get("modes") or []), v.get("durasi"),
                         v.get("resolusi"))
                lama = lama_map.get(tanda)
                if lama and lama.get("biaya_supplier") and not setujui_besar \
                        and os.environ.get("KATALOG_SETUJUI_BESAR") != "1":
                    biaya_lama = int(lama["biaya_supplier"])
                    if abs(v["biaya_supplier"] - biaya_lama) / biaya_lama > AMBANG_TAHAN:
                        _tertahan[kunci] = {"lama": biaya_lama,
                                            "baru": int(v["biaya_supplier"]),
                                            "ts": int(time.time())}
                        v = dict(v, biaya_supplier=biaya_lama)
                hasil.append(v)
            _varian[kunci] = hasil
        if metadata_baru:
            _metadata.update(metadata_baru)
            # Slug yang hilang dari /models pada sinkron yang
            # cakupannya luas = model sudah tidak ditawarkan
            # supplier; status lama (available) tidak boleh
            # menghidupkannya lagi. Cakupan sempit (respons parsial)
            # tidak dipakai untuk mematikan katalog.
            if len(metadata_baru) >= max(10, len(PENAWARAN) // 2):
                for kunci in PENAWARAN:
                    if kunci not in metadata_baru:
                        lama_meta = dict(_metadata.get(kunci) or {})
                        lama_meta["status"] = "unavailable"
                        _metadata[kunci] = lama_meta
        _terakhir_sinkron = int(time.time())
        MODELS.update(_bangun(_biaya))
        _simpan_cache()
    return {"status": "ok", "berubah": berubah,
            "tertahan": dict(_tertahan), "dikenali": len(baru)}


def setujui_tertahan():
    """Terapkan semua perubahan besar yang ditahan."""
    with _KUNCI:
        diterapkan = {}
        for kunci, t in list(_tertahan.items()):
            diterapkan[kunci] = (_biaya.get(kunci), t["baru"])
            _biaya[kunci] = t["baru"]
        _tertahan.clear()
        MODELS.update(_bangun(_biaya))
        _simpan_cache()
    if diterapkan:
        # Harga web memakai _varian, bukan hanya MODELS bot. Sinkron
        # paksa setujui-besar menerapkan biaya baru ke semua varian;
        # tanpa ini persetujuan admin ditahan ulang selamanya.
        sinkron(paksa=True, setujui_besar=True)
    return diterapkan


def harga_termurah(jenis):
    # Hanya varian yang benar-benar bisa dibeli; harga seed model
    # mati tidak boleh jadi klaim "mulai RpX" di landing/bot.
    harga = [harga_mulai(k) for k, v in MODELS.items()
             if v[1] == jenis and harga_mulai(k) > 0
             and not k.startswith("f_")
             and k not in MODEL_PER_DETIK_VIDEO]
    return min(harga) if harga else 0


def _jeda_sinkron():
    """Detik sampai sinkron berikutnya.

    Cache yang masih segar ditunggu sampai TTL-nya habis (bukan
    TTL penuh lagi), supaya status model yang berubah di supplier
    tidak basi sampai dua jam setelah restart. Bila sinkron terakhir
    gagal (ts lama), coba lagi dalam 5 menit.
    """
    sisa = TTL - (time.time() - _terakhir_sinkron)
    if sisa > 0:
        return max(60, min(TTL, sisa))
    return 300


def _putaran_latar():
    # Sinkron paksa sekali saat proses start (deploy/restart):
    # cache di disk bisa memuat status varian basi, mis. model yang
    # tadinya unavailable di pricing kini sudah available lagi di
    # supplier. Gagal jaringan tetap memakai cache lama.
    pertama = True
    while True:
        try:
            sinkron(paksa=pertama)
        except Exception:
            pass
        pertama = False
        time.sleep(_jeda_sinkron())


_muat_cache()
if os.environ.get("KATALOG_TANPA_THREAD") != "1":
    threading.Thread(target=_putaran_latar, daemon=True,
                     name="katalog-sinkron").start()


if __name__ == "__main__":
    import sys
    if "--setujui" in sys.argv:
        print("Diterapkan:", setujui_tertahan())
    ringkas = sinkron(paksa="--cek" in sys.argv or "--setujui" in sys.argv)
    print("Sinkron:", ringkas["status"], "| berubah:",
          ringkas["berubah"], "| tertahan:", ringkas["tertahan"])
    for kunci, (model, jenis, harga, durasi) in sorted(MODELS.items()):
        print(f"{kunci:12} {model:28} {jenis:6} durasi={durasi:2} "
              f"tier={tier(kunci):7} x{markup(kunci):.2f} "
              f"biaya={_biaya[kunci]:6} jual={harga:6}")


def daftar_tertahan():
    """Perubahan biaya >20% yang ditahan, untuk admin panel."""
    with _KUNCI:
        return {k: {"model": nama_tampil(k), "biaya_lama": v["lama"],
                    "biaya_baru": v["baru"],
                    "jual_lama": harga_jual(v["lama"], k),
                    "jual_baru": harga_jual(v["baru"], k), "ts": v.get("ts")}
                for k, v in _tertahan.items() if k in PENAWARAN}
