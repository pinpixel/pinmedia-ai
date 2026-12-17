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
import json, math, os, threading, time, urllib.request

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
 "f_multi": ("muse", "video", 10, 300),
 "f_ref": ("omni-flash", "video", 10, 400),
 "f_transform": ("nano-banana-3-v17", "gambar", 0, 150),
 "f_model": ("nano-banana-3-v7", "gambar", 0, 200),
 "f_voice": ("lyria-clip-30s-r6", "musik", 30, 950),
 "f_sharpen": ("video-upscaler-v13", "video", 5, 846),
}


# Model premium: markup lebih rendah (x1,30) supaya nominal besar
# tidak kemahalan. Sisanya standar x1,40.
PREMIUM = {
    "m_kling25", "m_kling3", "m_kling3t", "m_seed25", "m_kling4",
    "m_veolite", "m_kling21", "m_kling4v5", "g_nbp",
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
 "f_multi": "Multi Foto ke Video", "f_ref": "Video Referensi",
 "f_transform": "Transformasi Foto", "f_model": "Foto Model AI",
 "f_voice": "Studio Suara", "f_sharpen": "Video Upscaler",
}


def nama_tampil(kunci=None, model=None):
    if kunci in NAMA_TAMPIL:
        return NAMA_TAMPIL[kunci]
    slug = str(model or (PENAWARAN.get(kunci) or ("",))[0] or "")
    rendah = slug.lower()
    if "muller" in rendah:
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
                        _biaya.get(k, PENAWARAN[k][3]), k)}
                for k in PENAWARAN}


_KUNCI = threading.Lock()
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
    jual PIN MEDIA. Baris per-detik tidak dipakai untuk penawaran
    tetap karena totalnya bergantung media acuan.
    """
    hasil = {}
    for kunci, (model, jenis, durasi_awal, awal) in PENAWARAN.items():
        daftar = []
        for r in baris:
            if r.get("model") != model or r.get("unit") == "per_second":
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
            daftar = [{
                "mode": "default", "modes": ["default"],
                "durasi": durasi_awal or None, "resolusi": None,
                "biaya_supplier": _biaya.get(kunci, awal),
                "tersedia": True, "perkiraan": jenis == "gambar",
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
    hasil = []
    for v in daftar:
        biaya = int(v.get("biaya_supplier") or 0)
        hasil.append({
            "mode": v.get("mode") or "default",
            "modes": v.get("modes") or ["default"],
            "durasi": v.get("durasi"),
            "resolusi": v.get("resolusi"),
            "harga": harga_jual(biaya, kunci),
            "tersedia": bool(v.get("tersedia", True)),
            "perkiraan": bool(v.get("perkiraan")),
        })
    return hasil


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
    for v in daftar:
        modes = v.get("modes") or [v.get("mode") or "default"]
        if mode not in modes and not (mode == "default" and
                                      "default" in modes):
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
        if v.get("tersedia", True):
            skor += 1
        kandidat.append((skor, -int(v.get("biaya_supplier") or 0), v))
    if not kandidat:
        return None
    kandidat.sort(key=lambda x: (x[0], x[1]), reverse=True)
    v = dict(kandidat[0][2])
    v["mode"] = mode
    v["harga"] = harga_jual(int(v.get("biaya_supplier") or 0), kunci)
    return v


def metadata(kunci):
    """Metadata publik model: deskripsi, rasio, mode & aturan media."""
    with _KUNCI:
        data = dict(_metadata.get(kunci) or {})
    if data:
        return data
    _model, jenis, _harga, _durasi = MODELS[kunci]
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
            {"mode": "start_frame", "label": "Foto jadi frame pembuka",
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
            {"mode": "f2f", "label": "Frame awal-akhir", "prompt": "optional",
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
            bersih = {"mode": str(mode["mode"]),
                      "label": str(mode.get("label") or mode["mode"]),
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
            "deskripsi": str(m.get("description") or ""),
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
    if not paksa and time.time() - _terakhir_sinkron < TTL:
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
    return diterapkan


def harga_termurah(jenis):
    harga = [v[2] for v in MODELS.values() if v[1] == jenis and v[2] > 0]
    return min(harga) if harga else 0


def _putaran_latar():
    while True:
        try:
            sinkron()
        except Exception:
            pass
        time.sleep(max(60, TTL))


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
