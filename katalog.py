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
 "f_multi": ("muse", "video", 10, 300),
 "f_ref": ("omni-flash", "video", 10, 400),
 "f_transform": ("nano-banana-3-v17", "gambar", 0, 150),
 "f_model": ("nano-banana-3-v7", "gambar", 0, 200),
 "f_voice": ("lyria-clip-30s-r6", "video", 30, 954),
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
def nama_tampil(kunci=None, model=None):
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
    return slug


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
        _terakhir_sinkron = int(data.get("ts") or 0)
    except Exception:
        pass  # cache rusak/tidak ada -> seed


def _simpan_cache():
    try:
        tmp = BERKAS_CACHE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"ts": _terakhir_sinkron, "biaya": _biaya,
                       "tertahan": _tertahan}, f)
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
    baru = _biaya_dari_pricing(baris)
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
