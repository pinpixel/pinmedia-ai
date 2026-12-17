#!/usr/bin/env python3
"""PIN MEDIA AI Bot — uji coba. Menu, saldo kredit (1 kredit = Rp1), daftar harga,
top-up manual (admin), generate video/gambar via fal.ai bila FAL_KEY tersedia.
Token & kunci dibaca dari environment, tidak pernah ditulis di kode."""
import os, json, sqlite3, time, urllib.request, threading, requests, re as _re_harga
import katalog, dompet, pembayaran, hashlib as _hashlib_idem, uuid as _uuid
SESI = requests.Session()

def _bersihkan_nilai_env(kunci, nilai):
    # Tempel dari HP sering membawa kutip melengkung, spasi di dalam
    # kutip, atau jeda baris di tengah token. Bersihkan tanpa pernah
    # mencetak nilainya.
    nilai = nilai.strip().strip("\ufeff")
    if nilai[:1] in ("\"", "'") and nilai[0] in nilai[1:]:
        nilai = nilai[1:nilai.index(nilai[0], 1)]
    if kunci.endswith(("_TOKEN", "_KEY")):
        nilai = "".join(nilai.split())
        nilai = nilai.strip("\"'`\u201c\u201d\u2018\u2019")
        nilai = "".join(nilai.split())
    else:
        nilai = nilai.strip("\"'`\u201c\u201d\u2018\u2019").strip()
    return nilai

def _muat_env():
    # Altare tidak menyuntik .env ke environment; baca sendiri file .env
    # di folder yang sama. Nilai environment asli tetap menang.
    jalur = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    try:
        with open(jalur, encoding="utf-8-sig") as f:
            for baris in f:
                baris = baris.strip()
                if baris.startswith("export "):
                    baris = baris[7:].lstrip()
                if not baris or baris.startswith("#") or "=" not in baris:
                    continue
                kunci, nilai = baris.split("=", 1)
                kunci = kunci.strip().strip("\ufeff")
                nilai = _bersihkan_nilai_env(kunci, nilai)
                if kunci and nilai and kunci not in os.environ:
                    os.environ[kunci] = nilai
    except OSError:
        pass

_muat_env()

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
FAL_KEY = os.environ.get("FAL_KEY", "")
MULLER_KEY = os.environ.get("MULLER_API_KEY", "")
# Login Google (OAuth web): diisi CEO langsung di .env Altare, tidak pernah
# lewat chat. Tombol Google hanya tampil bila keduanya terisi.
GOOGLE_CLIENT_ID = "".join(os.environ.get("GOOGLE_CLIENT_ID", "").split())
GOOGLE_CLIENT_SECRET = "".join(os.environ.get("GOOGLE_CLIENT_SECRET", "").split())
GOOGLE_REDIRECT_URI = os.environ.get("GOOGLE_REDIRECT_URI", "https://pinmedia.biz.id/auth/google/callback").strip()
AFFILIATE_URL = os.environ.get("AFFILIATE_URL", "")
ADMIN_IDS = {int(x) for x in os.environ.get("ADMIN_IDS", "").split(",") if x.strip()}
DB = os.path.join(os.path.dirname(__file__), "bot.db")

MENU = [[("🗂 GALERI KREATOR", "galeri")],
        [("🎞 BUAT VIDEO AI", "video"), ("🖼 BUAT GAMBAR AI", "gambar")],
        [("🧑 STUDIO KARAKTER", "karakter"), ("🗒 BUAT PROMPT AI", "prompt")],
        [("📲 VIDEO FACELESS", "faceless"), ("🎞 MOTION GRAFIS", "motion")],
        [("🔁 REMAKE VIDEO", "remake"), ("🧩 MULTI FOTO KE VIDEO", "multi_foto")],
        [("🎞 VIDEO ACUAN", "video_acuan"), ("✨ UBAH FOTO AI", "ubah_foto")],
        [("📸 FOTO MODEL AI", "foto_model"), ("🎙 STUDIO SUARA", "suara")],
        [("🔎 PERJELAS VIDEO", "perjelas"), ("🎬 STORYBOARD", "storyboard")],
        [("✂️ KLIP YOUTUBE", "klip_yt"), ("📝 TEMPLATE PROMPT", "tpl_prompt")],
        [("🌈 REMOVE WM", "removewm"), ("🌐 BAHASA / LANGUAGE", "bahasa")],
        [("⚡ TOP UP KREDIT DAN LANGGANAN", "topup")],
        [("🌐 SAMBUNGKAN KE WEB — KODE LOGIN", "profil_web")],
        [("🙂 PROFIL SAYA", "saldo"), ("🏷 DAFTAR HARGA", "harga")],
        [("🧳 AFILIASI", "afiliasi"), ("🪙 POIN SAYA", "poin")],
        [("❔ CARA TOP UP KREDIT DAN LANGGANAN", "bantuan")],
        [("⬇️ DOWNLOAD VIDEO TIKTOK, YOUTUBE, FB & IG", "download")],
        [("🌱 Baru di sini? Mulai 30 detik", "panduan")], [("👥 GRUP DISKUSI", "grup"), ("🎧 CS 24 JAM", "cs")]]

_MIGRASI_SELESAI = False
_MIGRASI_LOCK = threading.Lock()
def db():
    global _MIGRASI_SELESAI
    c = dompet.koneksi(DB)
    if not _MIGRASI_SELESAI:
        with _MIGRASI_LOCK:
            if not _MIGRASI_SELESAI:
                dompet.migrasi(c); _MIGRASI_SELESAI = True
    return c

def saldo(uid):
    return dompet.saldo_kredit(db(), uid)

def saldo_poin(uid):
    return dompet.saldo_poin(db(), uid)

def ubah_saldo(uid, jumlah, ket, ref=None):
    if jumlah >= 0:
        dompet.tambah_kredit(db(), uid, jumlah, ket, ref)
    else:
        dompet.potong_kredit(db(), uid, -jumlah, ket, ref)

def _idem_bot(uid, cbkey, bahan):
    # Double-tap / kirim ulang prompt sama dalam 30 detik = satu order.
    jendela = int(time.time()) // 30
    h = _hashlib_idem.sha256(f"{uid}|{cbkey}|{bahan}|{jendela}".encode()).hexdigest()[:24]
    return f"bot:{h}"

def api(method, payload):
    r = SESI.post(f"https://api.telegram.org/bot{TOKEN}/{method}", json=payload, timeout=65)
    d = r.json()
    if not d.get("ok"):
        if method in ("setMyCommands", "getMe"):
            # Diagnostik aman: bentuk token saja, tidak pernah nilainya.
            bentuk = f"panjang={len(TOKEN)}, ada_titik_dua={':' in TOKEN}, awalan_angka={TOKEN.split(':', 1)[0].isdigit()}"
            raise RuntimeError(f"{method}: {d.get('description')} (token {bentuk})")
        raise RuntimeError(f"{method}: {d.get('description')}")
    return d

PESAN_AKTIF = {}
RIWAYAT = {}
def catat(chat, mid):
    if not mid: return
    lst = RIWAYAT.setdefault(chat, [])
    if mid not in lst: lst.append(mid)
    while len(lst) > 2:
        lama = lst.pop(0)
        try: api("deleteMessage", {"chat_id": chat, "message_id": lama})
        except Exception: pass
def _label_harga_terkini(teks_tombol, data):
    # Label tombol boleh menulis harga lama; tampilkan harga katalog.
    if data in MODELS:
        harga = f"{MODELS[data][2]:,}".replace(",", ".")
        baru, n = _re_harga.subn(r"[\d][\d.]*\s*(Kredit|kredit)?\s*$",
                                lambda m: harga + (" Kredit" if m.group(1) else ""), teks_tombol)
        if n:
            return baru
    return teks_tombol

def kirim(chat, teks, tombol=None):
    if tombol:
        tombol = [[(_label_harga_terkini(t, d), d) for t, d in row] for row in tombol]
    p = {"chat_id": chat, "text": teks}
    if tombol:
        p["reply_markup"] = {"inline_keyboard": [[({"text": t, "url": AFFILIATE_URL} if d == "partner_url" else {"text": t, "url": d} if str(d).startswith("http") else {"text": t, "callback_data": d}) for t, d in row] for row in tombol]}
    lama = PESAN_AKTIF.pop(chat, None)
    if lama:
        try:
            api("editMessageText", dict(p, message_id=lama)); PESAN_AKTIF[chat]=lama; catat(chat, lama); return
        except Exception:
            try: api("deleteMessage", {"chat_id": chat, "message_id": lama})
            except Exception: pass
    r = api("sendMessage", p)
    mid = (r.get("result") or {}).get("message_id"); PESAN_AKTIF[chat]=mid; catat(chat, mid)

BANNER_ID = os.environ.get("BANNER_FILE_ID", "")
def menu_utama(chat, uid):
    lama = PESAN_AKTIF.pop(chat, None)
    if lama:
        try: api("deleteMessage", {"chat_id": chat, "message_id": lama})
        except Exception: pass
    teks = ("✨ PIN MEDIA AI ✨\nBot pembuat konten AI: video, gambar, studio karakter, video faceless & motion grafis.\n\n🎬 Video AI mulai Rp{termurah}/generate\n💰 Saldo kamu: {saldo_kamu:,} kredit (1 kredit = Rp1)\nPilih menu di bawah 👇").format(termurah=katalog.harga_termurah("video"), saldo_kamu=saldo(uid))
    if BANNER_ID:
        kb = {"inline_keyboard": [[{"text": t, "callback_data": d} for t, d in baris] for baris in MENU]}
        try:
            r = api("sendPhoto", {"chat_id": chat, "photo": BANNER_ID, "caption": teks, "reply_markup": kb})
            mid = (r.get("result") or {}).get("message_id"); PESAN_AKTIF[chat]=mid; catat(chat, mid)
            return
        except Exception:
            pass
    kirim(chat, teks, MENU)

def daftar_harga(chat):
    kirim(chat, "🏷 DAFTAR HARGA MODEL AI\n━━━━━━━━━━━━━━\nPilih kategori daftar harga yang ingin Anda lihat:",
          [[("🎬 DAFTAR HARGA VIDEO", "harga_video")],
           [("🖼 DAFTAR HARGA GAMBAR", "harga_gambar")],
           [("🖼 CONTOH KARAKTER MODEL", "contoh_model")],
           [("⬅️ Menu Utama", "menu")]])

def daftar_harga_jenis(chat, jenis):
    ikon = "🖼" if jenis == "gambar" else "🎬"
    baris = [f"🏷 DAFTAR HARGA {jenis.upper()} AI", "━━━━━━━━━━━━━━",
             "1 kredit = Rp1. Harga mengikuti katalog terbaru."]
    for kunci, (model, j, harga, durasi) in sorted(MODELS.items(), key=lambda kv: kv[1][2]):
        if j != jenis or kunci.startswith("f_"):
            continue
        dur = f" {durasi} detik" if durasi else ""
        baris.append(f"{ikon} {model}{dur} — {harga:,} kredit".replace(",", "."))
    teks = "\n".join(baris)
    lain = ("🎬 DAFTAR HARGA VIDEO", "harga_video") if jenis == "gambar" else ("🖼 DAFTAR HARGA GAMBAR", "harga_gambar")
    kirim(chat, teks, [[lain], [("⬅️ Menu Utama", "menu")]])


def _rp(n):
    return f"{int(n):,}".replace(",", ".")

def layar_poin(chat, uid):
    poin, kredit = saldo_poin(uid), saldo(uid)
    tombol = []
    if poin > 0:
        tombol.append([("🔁 Tukar Poin ke Kredit", "poin_tukar")])
    tombol.append([("💸 Ajukan Cair Rupiah", "poin_cair"),
                   ("📜 Riwayat Poin", "poin_riwayat")])
    tombol.append([("🧳 Afiliasi", "afiliasi"), ("⬅️ Menu Utama", "menu")])
    kirim(chat, f"🪙 POIN SAYA\n————————————\n🪙 Saldo poin: {_rp(poin)} poin (1 poin = Rp1)\n"
                f"💰 Saldo kredit: {_rp(kredit)} kredit\n\n"
                "Poin didapat dari referral (10% nilai top up rujukan) dan "
                "generate berhasil (video 25 / gambar 10 / musik 15 poin).\n"
                "Poin bisa ditukar ke kredit 1:1 atau dicairkan ke rupiah "
                f"mulai Rp{_rp(dompet.CAIR_MINIMAL)}.", tombol)

def layar_tukar_poin(chat, uid):
    poin = saldo_poin(uid)
    if poin <= 0:
        kirim(chat, "🪙 Saldo poin kamu 0. Ajak teman top up lewat link "
                    "afiliasi atau generate untuk dapat poin kreator.",
              [[("🧳 Afiliasi", "afiliasi")], [("⬅️ Kembali", "poin")]]); return
    tombol = [[(f"Tukar Semua ({_rp(poin)} poin)", "poin_tukar_semua")]]
    for n in (1000, 10000, 50000):
        if n < poin:
            tombol.append([(f"Tukar {_rp(n)} poin", f"poin_tukar_{n}")])
    tombol.append([("⬅️ Kembali", "poin")])
    kirim(chat, f"🔁 TUKAR POIN KE KREDIT\nSaldo poin: {_rp(poin)} • "
                f"Saldo kredit: {_rp(saldo(uid))}\nKurs 1 poin = 1 kredit.",
          tombol)

def layar_cair_poin(chat, uid):
    poin = saldo_poin(uid)
    if poin < dompet.CAIR_MINIMAL:
        kirim(chat, f"💸 Pencairan mulai Rp{_rp(dompet.CAIR_MINIMAL)}. "
                    f"Saldo poin kamu {_rp(poin)}, kurang "
                    f"{_rp(dompet.CAIR_MINIMAL - poin)} poin lagi. "
                    "Poin juga bisa ditukar ke kredit 1:1 kapan saja.",
              [[("🔁 Tukar ke Kredit", "poin_tukar")],
               [("⬅️ Kembali", "poin")]]); return
    tombol = [[(f"Cairkan Semua (Rp{_rp(poin)})", "poin_cair_semua")]]
    if poin > dompet.CAIR_MINIMAL:
        tombol.append([(f"Cairkan Rp{_rp(dompet.CAIR_MINIMAL)}",
                        f"poin_cair_{dompet.CAIR_MINIMAL}")])
    tombol.append([("⬅️ Kembali", "poin")])
    kirim(chat, f"💸 AJUKAN CAIR RUPIAH\nSaldo poin: {_rp(poin)} "
                f"(= Rp{_rp(poin)})\nPoin ditahan selama pengajuan "
                "diperiksa admin; bila ditolak poin kembali utuh.", tombol)

def layar_riwayat_poin(chat, uid):
    c = db()
    baris = [f"📜 RIWAYAT POIN\n🪙 Saldo poin: {_rp(saldo_poin(uid))}"]
    riwayat = dompet.riwayat_poin(c, uid, 10)
    if riwayat:
        baris.append("\n".join(
            f"{'📥' if r['jumlah'] > 0 else '📤'} {r['jumlah']:+,} poin • {r['ket']}".replace(",", ".")
            for r in riwayat))
    else:
        baris.append("Belum ada mutasi poin.")
    cair = dompet.pencairan_user(c, uid, 5)
    if cair:
        baris.append("💸 Pencairan terakhir:\n" + "\n".join(
            f"#{x['id']} Rp{_rp(x['jumlah'])} — {x['status']}" for x in cair))
    kirim(chat, "\n————————————\n".join(baris),
          [[("⬅️ Kembali", "poin")], [("⬅️ Menu Utama", "menu")]])

def layar_topup(chat, uid):
    if pembayaran.aktif():
        tombol = [[(f"Rp{_rp(n)} — {_rp(n)} kredit", f"tu_{n}")]
                  for n in pembayaran.NOMINAL_PILIHAN]
        tombol.append([("⬅️ Menu Utama", "menu")])
        kirim(chat, f"⚡ TOP UP QRIS\n💰 Saldo: {_rp(saldo(uid))} kredit\n"
                    "1 kredit = Rp1. Pilih nominal, bayar QRIS, kredit "
                    "masuk otomatis setelah pembayaran terkonfirmasi.",
              tombol)
    else:
        kirim(chat, "⚡ Top up QRIS segera hadir — pembayaran otomatis "
                    "sedang disiapkan. Untuk sekarang hubungi admin "
                    "PIN MEDIA untuk isi kredit.",
              [[("🪙 Poin Saya", "poin")], [("⬅️ Menu Utama", "menu")]])

def layar_admin(chat, uid):
    if uid not in ADMIN_IDS:
        kirim(chat, "Panel admin hanya untuk admin PIN MEDIA.",
              [[("⬅️ Menu Utama", "menu")]]); return
    r = dompet.ringkasan_admin(db())
    tertahan = katalog.daftar_tertahan()
    kirim(chat, "🛠 ADMIN PIN MEDIA AI\n————————————\n"
                f"👥 User: {_rp(r['total_user'])} • 💰 Kredit beredar: {_rp(r['total_kredit'])}\n"
                f"🪙 Poin beredar: {_rp(r['total_poin'])}\n"
                f"🧾 Order: {r['order_per_status']}\n"
                f"💸 Pencairan menunggu: {r['cair_menunggu']} (Rp{_rp(r['cair_total_rp'])})\n"
                f"🏷 Harga tertahan (>20%): {len(tertahan)}\n"
                f"⚡ QRIS: {'AKTIF' if pembayaran.aktif() else 'segera hadir (nonaktif)'}",
          [[("💰 Saldo Teratas", "admin_saldo"), ("🧾 Order Terbaru", "admin_order")],
           [("💸 Pencairan Menunggu", "admin_cair"), ("🏷 Harga Tertahan", "admin_harga")],
           [("⬅️ Menu Utama", "menu")]])


# Satu sumber katalog+harga (auto update Muller + margin): katalog.py
MODELS = katalog.MODELS
def mcp(name, args):
    req = urllib.request.Request("https://mullerai.id/mcp",
        data=json.dumps({"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":name,"arguments":args}}).encode(),
        headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream",
                 "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
                 "Authorization":"Bearer "+MULLER_KEY})
    d = json.loads(urllib.request.urlopen(req, timeout=60).read())
    txt = d["result"]["content"][0]["text"]
    try: return json.loads(txt)
    except Exception: return {"raw": txt}

TERAKHIR = {}
def tombol_lagi():
    return {"inline_keyboard":[[{"text":"🔁 Buat Lagi (setting sama)","callback_data":"buat_lagi"},{"text":"✏️ Ubah Prompt","callback_data":"ubah_prompt"}]]}
def generate(chat, uid, cbkey, prompt):
    TERAKHIR[uid] = (cbkey, prompt)
    model, jenis, harga, durasi = MODELS[cbkey]
    if saldo(uid) < harga:
        kirim(chat, f"💰 Saldo kamu {saldo(uid):,} kredit, butuh {harga:,} kredit. Top up dulu ya.".replace(",","."), [[("⚡ Top Up","topup")],[("⬅️ Menu Utama","menu")]]); return
    try:
        stok = mcp("cek_saldo", {}).get("balance", 0)
    except Exception:
        stok = 0
    if stok < harga:
        kirim(chat, "⏳ Server generate sedang antre/stok menipis. Kreditmu tidak dipotong, coba lagi beberapa saat.", [[("⬅️ Menu Utama","menu")]])
        for a in ADMIN_IDS:
            try: api("sendMessage", {"chat_id": a, "text": f"⚠️ Stok Muller menipis: {stok} kredit. Segera top-up stok."})
            except Exception: pass
        return
    # Order dibuat + kredit dipotong atomik SEBELUM Muller dimulai.
    oid, status = dompet.buat_order(db(), uid, chat, cbkey, jenis, harga,
                                    prompt, "bot", _idem_bot(uid, cbkey, prompt))
    if status == "sudah_ada":
        kirim(chat, "⏳ Generate yang sama sedang berjalan, hasil kukirim ke sini. Kredit tidak dipotong dua kali."); return
    if status != "baru":
        kirim(chat, f"💰 Saldo kamu {saldo(uid):,} kredit, butuh {harga:,} kredit. Top up dulu ya.".replace(",","."), [[("⚡ Top Up","topup")],[("⬅️ Menu Utama","menu")]]); return
    kirim(chat, f"🎬 Generate {jenis} dimulai ({harga:,} kredit dipotong). Tunggu beberapa menit, hasil kukirim ke sini.".replace(",","."))
    def kerja():
        try:
            if jenis == "video":
                r = mcp("buat_video", {"model": model, "prompt": prompt, "duration": durasi, "aspect_ratio": "9:16", "setuju_biaya": True})
            else:
                r = mcp("buat_gambar", {"model": model, "prompt": prompt, "aspect_ratio": "9:16", "setuju_biaya": True})
            moid = r.get("id") or r.get("order_id") or r.get("orderId")
            if not moid:
                raise RuntimeError(str(r)[:200])
            dompet.tandai_processing(db(), oid, moid)
            for _ in range(240):
                time.sleep(15)
                try: st = mcp("cek_order", {"id": str(moid)})
                except Exception: continue
                status_m = str(st.get("status","")).lower()
                if status_m in ("selesai","done","completed","success","berhasil","succeeded"):
                    url = st.get("url") or st.get("result_url") or st.get("hasil") or st.get("file_url") or (st.get("output") or {}).get("url","")
                    dompet.selesai_order(db(), oid, url or "")
                    if url and kirim_hasil(chat, url, jenis): return
                    api("sendMessage", {"chat_id": chat, "text": f"✅ Generate selesai! Hasil: {url or st}"}); return
                if status_m in ("gagal","failed","error"):
                    raise RuntimeError(status_m)
            # Timeout pantau: refund tepat sekali.
            if dompet.refund_order(db(), oid, "timeout"):
                api("sendMessage", {"chat_id": chat, "text": f"⏳ Render melewati batas waktu, {harga:,} kreditmu sudah dikembalikan.".replace(",",".")})
            return
        except Exception:
            if dompet.refund_order(db(), oid, "gagal"):
                try: api("sendMessage", {"chat_id": chat, "text": f"❌ Generate gagal, {harga:,} kreditmu sudah dikembalikan. Coba lagi ya.".replace(",",".")})
                except Exception: pass
    threading.Thread(target=kerja, daemon=True).start()

def catat_order(oid, uid, chat, cbkey, harga, prompt=""):
    # Kompatibilitas lama: order baru dibuat via dompet.buat_order.
    dompet.tandai_processing(db(), oid, oid)
def tutup_order(oid, status):
    if status == "succeeded":
        dompet.selesai_order(db(), oid, "")
    elif status == "failed":
        dompet.refund_order(db(), oid, "gagal")

def kirim_hasil(chat, url, jenis):
    # coba URL langsung, gagal -> unduh lalu unggah file
    metode = "sendVideo" if jenis=="video" else "sendPhoto"
    kunci = "video" if jenis=="video" else "photo"
    try:
        api(metode, {"chat_id":chat, kunci:url, "caption":"✅ Hasil generate PIN MEDIA AI", "reply_markup": tombol_lagi()}); return True
    except Exception:
        pass
    try:
        import tempfile, os as _os
        data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0"}), timeout=300).read()
        ext = ".mp4" if jenis=="video" else ".jpg"
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
            f.write(data); path=f.name
        with open(path,"rb") as fh:
            r = SESI.post(f"https://api.telegram.org/bot{TOKEN}/{metode}", data={"chat_id":chat,"caption":"✅ Hasil generate PIN MEDIA AI"}, files={kunci:fh}, timeout=600)
        _os.unlink(path)
        return r.json().get("ok", False)
    except Exception:
        try: api("sendMessage", {"chat_id":chat, "text":f"✅ Generate selesai! Hasil: {url}"}); return True
        except Exception: return False
def pulihkan_order():
    # Saat start: lanjutkan order belum tuntas; yang kedaluwarsa di-refund.
    try:
        terbuka = dompet.order_terbuka(db())
    except Exception:
        return
    for o in terbuka:
        oid, uid, chat, cbkey, harga = o["oid"], o["uid"], o["chat"], o["cbkey"], o["harga"]
        jenis = o.get("jenis") or MODELS.get(cbkey, ("", "video", 0, 0))[1]
        if o["status"] == "dibuat" and not o.get("muller_oid"):
            # Muller belum sempat dimulai sebelum restart. Beri tenggang
            # singkat untuk order sangat baru, selebihnya refund.
            if time.time() - (o.get("dibuat") or 0) > 600:
                dompet.refund_order(db(), oid, "terputus sebelum mulai")
            continue
        if dompet.order_kedaluwarsa(o):
            if dompet.refund_order(db(), oid, "timeout") and chat and o.get("source") == "bot":
                try: api("sendMessage", {"chat_id": chat, "text": f"⏳ Render melewati batas waktu, {harga:,} kreditmu sudah dikembalikan.".replace(",",".")})
                except Exception: pass
            continue
        moid = o.get("muller_oid") or oid
        def kerja(oid=oid, uid=uid, chat=chat, cbkey=cbkey, harga=harga, jenis=jenis, moid=moid, source=o.get("source")):
            for _ in range(240):
                time.sleep(30)
                try:
                    if cbkey.startswith(("m_mc", "f_")) or source == "bot-rest":
                        st = rest("GET", "/tasks/" + str(moid))
                        status_m = str(st.get("status", "")).lower()
                        url = (st.get("output") or {}).get("url", "")
                    else:
                        st = mcp("cek_order", {"id": str(moid)})
                        status_m = str(st.get("status", "")).lower()
                        url = st.get("url") or st.get("result_url") or st.get("hasil") or st.get("file_url") or (st.get("output") or {}).get("url", "")
                except Exception:
                    continue
                if status_m in ("selesai", "done", "completed", "success", "berhasil", "succeeded"):
                    dompet.selesai_order(db(), oid, url or "")
                    if chat and source == "bot":
                        kirim_hasil(chat, url, jenis)
                    return
                if status_m in ("gagal", "failed", "error"):
                    if dompet.refund_order(db(), oid, "gagal") and chat and source == "bot":
                        try: api("sendMessage", {"chat_id": chat, "text": f"❌ Generate gagal, {harga:,} kreditmu sudah dikembalikan.".replace(",",".")})
                        except Exception: pass
                    return
            if dompet.refund_order(db(), oid, "timeout") and chat and source == "bot":
                try: api("sendMessage", {"chat_id": chat, "text": f"⏳ Render melewati batas waktu, {harga:,} kreditmu sudah dikembalikan.".replace(",",".")})
                except Exception: pass
        threading.Thread(target=kerja, daemon=True).start()


# ===== Contoh asli model (admin): generate via Muller, cek stok dulu =====
CONTOH_ASLI = [
 ("Nano Banana","g_nb3v17","Foto produk serum skincare neon blue di atas meja kayu, cahaya pagi lembut, latar dapur Indonesia blur, realistis"),
 ("GPT Image","g_gpt26","Poster promo serum skincare neon blue, teks besar PIN MEDIA AI rapi terbaca, realistis"),
 ("Seedream","g_sd55","Ilustrasi warna kaya wanita Indonesia memegang serum neon blue, artistik, detail"),
 ("Muse","m_muse","Wanita Indonesia tersenyum memegang botol serum neon blue, kamera mendekat perlahan, cahaya pagi, realistis"),
 ("Omni Flash","m_omni","Iklan sinematik botol serum neon blue berputar perlahan, tetes air, gerak halus"),
 ("Veo 3.1 Lite","m_veolite","Presenter wanita Indonesia berbicara ke kamera memegang serum neon blue, realistis stabil"),
 ("Grok","m_groklite","Skateboarder melompat di kota neon malam, kontras berani, gerak cepat"),
 ("Seedance","m_seedmini","Penari Indonesia menari dinamis di panggung neon blue, gerak kompleks"),
 ("Kling","m_kling21","Close-up wajah wanita Indonesia tersenyum alami, ekspresi realistis, cahaya lembut"),
 ("Wan / HappyWan","m_wan","Karakter anime gadis berjalan di jalan Tokyo neon saat hujan, konsisten"),
 ("Lyria / Studio Suara","f_voice","Jingle pop ceria Indonesia tentang serum neon blue, vokal wanita"),
]
CONTOH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contoh_asli.json")
def _contoh_baca():
    try:
        with open(CONTOH_FILE) as f: return json.load(f)
    except Exception: return {}
def _contoh_simpan(d):
    with open(CONTOH_FILE,"w") as f: json.dump(d,f)
def generate_contoh_asli(chat):
    total = sum(MODELS[k][2] for _,k,_ in CONTOH_ASLI)
    try: stok = mcp("cek_saldo", {}).get("balance", 0)
    except Exception: stok = 0
    if stok < total:
        kirim(chat, f"⚠️ Contoh asli batal: stok Muller {stok:,} kredit, butuh ±{total:,} kredit (batas atas harga jual). Top-up stok dulu, tidak ada kredit terpotong.".replace(",","."), [[("⬅️ Menu Utama","menu")]]); return
    kirim(chat, f"🎬 Generate contoh asli {len(CONTOH_ASLI)} model dimulai. Stok {stok:,}, estimasi maks {total:,} kredit.".replace(",","."))
    def kerja():
        hasil = _contoh_baca(); ok = gagal = 0
        for nama, cbkey, prompt in CONTOH_ASLI:
            model, jenis, harga, durasi = MODELS[cbkey]
            try:
                if jenis == "video":
                    r = mcp("buat_video", {"model": model, "prompt": prompt, "duration": durasi, "aspect_ratio": "9:16", "setuju_biaya": True})
                else:
                    r = mcp("buat_gambar", {"model": model, "prompt": prompt, "aspect_ratio": "9:16", "setuju_biaya": True})
                oid = r.get("id") or r.get("order_id") or r.get("orderId")
                if not oid: raise RuntimeError(str(r)[:160])
                url = ""
                for _ in range(240):
                    time.sleep(15)
                    try: st = mcp("cek_order", {"id": str(oid)})
                    except Exception: continue
                    status = str(st.get("status","")).lower()
                    if status in ("selesai","done","completed","success","berhasil"):
                        url = st.get("url") or st.get("result_url") or st.get("hasil") or st.get("file_url") or (st.get("output") or {}).get("url",""); break
                    if status in ("gagal","failed","error"): raise RuntimeError(status)
                if not url: raise RuntimeError("timeout/url kosong")
                hasil[nama] = {"url": url, "model": model, "harga_jual": harga, "jenis": jenis, "status": "succeeded"}
                ok += 1
            except Exception as e:
                hasil[nama] = {"model": model, "harga_jual": harga, "jenis": jenis, "status": "failed", "error": str(e)[:160]}
                gagal += 1
            _contoh_simpan(hasil)
            try: api("sendMessage", {"chat_id": chat, "text": f"Contoh asli {nama}: {hasil[nama]['status']}"})
            except Exception: pass
        try: api("sendMessage", {"chat_id": chat, "text": f"✅ Contoh asli selesai: {ok} berhasil, {gagal} gagal. Hasil tampil di pinmedia.biz.id/#model"})
        except Exception: pass
    threading.Thread(target=kerja, daemon=True).start()

MC_KEYS = {"m_mc26std","m_mc26pro","m_mc30std","m_mc30pro","m_mcv8","m_wanmotion"}
def rest(method, path, body=None, headers=None):
    h = {"Authorization":"Bearer "+MULLER_KEY, "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"}
    data = None
    if body is not None:
        data = json.dumps(body).encode(); h["Content-Type"] = "application/json"
    if headers: h.update(headers)
    req = urllib.request.Request("https://mullerai.id/api/open/v1"+path, data=data, headers=h, method=method)
    return json.loads(urllib.request.urlopen(req, timeout=120).read())

def unduh_tg(file_id):
    info = api("getFile", {"file_id": file_id})["result"]
    url = f"https://api.telegram.org/file/bot{TOKEN}/" + info["file_path"]
    return urllib.request.urlopen(url, timeout=120).read(), info["file_path"].split("/")[-1]

def unggah_muller(data, nama):
    import uuid
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{nama}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request("https://mullerai.id/api/open/v1/uploads", data=body, method="POST",
        headers={"Authorization":"Bearer "+MULLER_KEY, "Content-Type": f"multipart/form-data; boundary={b}",
                 "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"})
    return json.loads(urllib.request.urlopen(req, timeout=180).read())["id"]

def generate_mc(chat, uid, cbkey, foto_id, video_id):
    model, jenis, harga, durasi = MODELS[cbkey]
    oid, status = dompet.buat_order(db(), uid, chat, cbkey, "video", harga,
                                    "", "bot-rest", _idem_bot(uid, cbkey, f"{foto_id}|{video_id}"))
    if status == "sudah_ada":
        kirim(chat, "⏳ Motion Control yang sama sedang berjalan. Kredit tidak dipotong dua kali."); return
    if status != "baru":
        kirim(chat, f"💰 Saldo kamu {saldo(uid):,} kredit, butuh {harga:,} kredit. Top up dulu ya.".replace(",","."), [[("⚡ Top Up","topup")],[("⬅️ Menu Utama","menu")]]); return
    kirim(chat, f"🎬 Motion Control dimulai ({harga:,} kredit dipotong). Tunggu beberapa menit, hasil kukirim ke sini.".replace(",","."))
    def kerja():
        try:
            fdata, fnama = unduh_tg(foto_id); upl_foto = unggah_muller(fdata, fnama)
            vdata, vnama = unduh_tg(video_id); upl_video = unggah_muller(vdata, vnama)
            r = rest("POST", "/tasks", {"model": model, "images": [upl_foto], "video": upl_video, "send_to_telegram": False},
                     {"Idempotency-Key": "pin-" + oid})
            moid = r["id"]; dompet.tandai_processing(db(), oid, moid)
            for _ in range(240):
                time.sleep(15)
                try: st = rest("GET", "/tasks/" + str(moid))
                except Exception: continue
                if st.get("status") == "succeeded":
                    url = (st.get("output") or {}).get("url","")
                    dompet.selesai_order(db(), oid, url); kirim_hasil(chat, url, "video"); return
                if st.get("status") == "failed":
                    raise RuntimeError(str(st.get("error"))[:200])
            if dompet.refund_order(db(), oid, "timeout"):
                api("sendMessage", {"chat_id": chat, "text": f"⏳ Motion Control melewati batas waktu, {harga:,} kreditmu sudah dikembalikan.".replace(",",".")})
            return
        except Exception:
            if dompet.refund_order(db(), oid, "gagal"):
                try: api("sendMessage", {"chat_id": chat, "text": f"❌ Motion Control gagal, {harga:,} kreditmu sudah dikembalikan. Pastikan foto jelas & video acuan satu adegan, lalu coba lagi.".replace(",",".")})
                except Exception: pass
    threading.Thread(target=kerja, daemon=True).start()

def generate_ref(chat, uid, cbkey, prompt, file_ids):
    # Fitur referensi via Muller REST /tasks: images[] / video dari unggahan Telegram
    model, jenis, harga, durasi = MODELS[cbkey]
    bahan = prompt + "|" + "|".join(f for f, _ in file_ids)
    oid, status = dompet.buat_order(db(), uid, chat, cbkey, jenis, harga,
                                    prompt, "bot-rest", _idem_bot(uid, cbkey, bahan))
    if status == "sudah_ada":
        kirim(chat, "⏳ Proses yang sama sedang berjalan. Kredit tidak dipotong dua kali."); return
    if status != "baru":
        kirim(chat, f"💰 Saldo kamu {saldo(uid):,} kredit, butuh {harga:,} kredit. Top up dulu ya.".replace(",","."), [[("⚡ Top Up","topup")],[("⬅️ Menu Utama","menu")]]); return
    kirim(chat, f"🎬 Proses dimulai ({harga:,} kredit dipotong). Tunggu beberapa menit, hasil kukirim ke sini.".replace(",","."))
    def kerja():
        try:
            body = {"model": model, "prompt": prompt, "aspect_ratio": "9:16", "send_to_telegram": False}
            if durasi: body["duration"] = durasi
            if cbkey == "f_ref": body["mode"] = "reference"
            imgs = []
            for fid, kind in file_ids:
                data, nama = unduh_tg(fid); upl = unggah_muller(data, nama)
                if kind == "video": body["video"] = upl
                else: imgs.append(upl)
            if imgs: body["images"] = imgs
            r = rest("POST", "/tasks", body, {"Idempotency-Key": "pin-" + oid})
            moid = r["id"]; dompet.tandai_processing(db(), oid, moid)
            for _ in range(240):
                time.sleep(15)
                try: st = rest("GET", "/tasks/" + str(moid))
                except Exception: continue
                if st.get("status") == "succeeded":
                    url = (st.get("output") or {}).get("url","")
                    dompet.selesai_order(db(), oid, url); kirim_hasil(chat, url, jenis); return
                if st.get("status") == "failed":
                    raise RuntimeError(str(st.get("error"))[:200])
            if dompet.refund_order(db(), oid, "timeout"):
                api("sendMessage", {"chat_id": chat, "text": f"⏳ Proses melewati batas waktu, {harga:,} kreditmu sudah dikembalikan.".replace(",",".")})
            return
        except Exception:
            if dompet.refund_order(db(), oid, "gagal"):
                try: api("sendMessage", {"chat_id": chat, "text": f"❌ Gagal, {harga:,} kreditmu sudah dikembalikan. Coba lagi ya.".replace(",",".")})
                except Exception: pass
    threading.Thread(target=kerja, daemon=True).start()

KATEGORI = {
 "gaya": ("🎨 Gaya", ["Modern Kekinian","Klasik Elegan","Streetwear Urban","Minimalis Bersih","Vintage Retro","Editorial Fashion"]),
 "wajah": ("👤 Wajah & Dagu", ["Oval Lembut","Tirus Elegan","Bulat Imut","Rahang Tegas","Hati Manis"]),
 "hidung": ("👃 Hidung", ["Mancung Ramping","Hidung Kancing Imut","Mancung Lurus Elegan","Alami Lembut Khas Asia","Mancung Tegas Klasik","Mancung Ujung Naik","Mungil Ramping Halus","Mancung Berwibawa"]),
 "mata": ("👁 Mata & Alis", ["Alis Alami Berserat","Alis Lurus Lembut Korea","Alis Melengkung Anggun","Alis Tebal Tegas","Alis Lebat Maskulin","Cokelat Tua Alami","Hitam Pekat","Dark Hazel","Cokelat Madu"]),
 "bibir": ("👄 Bibir", ["Senyum Tipis Manis","Senyum Berlesung Pipi","Tenang Berwibawa","Tawa Lepas Ceria","Bibir Tebal Berisi","Pout Imut Alami","Senyum Gigi Rapi Manis","Senyum Flirty Tipis","Cupid Bow Terdefinisi Indah"]),
 "tubuh": ("💃 Bentuk Tubuh", ["Berisi","Standar","Langsing Anggun","Fit & Atletis Kencang","Mungil Imut (Petite)","Chubby Manis"]),
 "rambut": ("🧕 Rambut / Hijab", ["Pakai Hijab","Rambut Terurai","Pashmina Silk","Paris Segiempat","Bergo Instan","Syar'i Flowy","Turban Modern Chic","Voile Biru Langit","Satin Putih Bersih","Voile Lilac Lembut"]),
 "baju": ("👗 Pilihan Baju", ["Blazer Modern","Dress Midi Elegan","Kemeja Putih Bersih","Knit Sweater Lembut","Kebaya Modern","Setelan Kasual Chic"]),
 "latar": ("☕ Latar Belakang", ["Kafe Outdoor Sore","Dalam Mobil","Kamar Estetik","Trotoar Jalanan Kota","Ruang Kerja / Kantor","Balkon Apartemen","Toko Buku & Perpustakaan","Pantai Senja","Cermin Lift Mewah","Dapur Mewah Minimalis","Galeri Seni & Museum","Kereta Api / KRL","Supermarket Estetik","Rooftop Lounge","Taman Hijau","Lobi Hotel Mewah","Kafe Putih Minimalis","Lobi Kaca Modern","Pusat Kota Siang Hari","Apartemen Putih Terang","Mall Modern Terang","Studio Warna Solid"]),
 "cahaya": ("💡 Cahaya", ["Direct On-Camera Flash","Sinar Matahari Masuk","Sunset Golden Hour","Cahaya Siang Lembut","Sinematik Rembrandt","Studio Softbox Beauty","Cahaya Rindang (Dappled)","Cahaya Neon Malam Kota","Alami Seimbang"]),
 "kamera": ("📷 Kamera & Framing", ["iPhone 15 Pro","Samsung S24","Sony A7IV 85mm","Fujifilm Film","Canon 5D DSLR","Leica M6 Analog","f/1.4 Bokeh Lebat","f/1.8 Natural","f/2.8 Semi-Bokeh","f/5.6 Latar Jelas","Selfie HP","Close-Up","1/2 Badan","3/4 Knee","Full Body"]),
 "efek": ("✨ Efek Sinematik", ["Cinematic Haze","Golden Lens Flare","Depth of Field (Bokeh)","Soft Pro-Mist Glow","Subtle Film Grain"]),
}
KARAKTER = {}
def karakter_state(uid):
    return KARAKTER.setdefault(uid, {"pilihan":{k:v[1][0] for k,v in KATEGORI.items()}, "res":"2K", "jumlah":1, "rasio":"9:16", "model":"g_nb21"})
def layar_karakter(chat, uid):
    st = karakter_state(uid)
    rows = [[("🎲 [ AUTO-REMIX ACAK BARU ] 🎲","kar_remix")],[("🔓 Mode Gembok: Bebas Acak (0 Terkunci)","kar_gembok")]]
    keys = list(KATEGORI)
    for i in range(0, len(keys), 2):
        rows.append([(f"{KATEGORI[k][0]}: {st['pilihan'][k][:18]}", f"kar_{k}") for k in keys[i:i+2]])
    rows += [[("🤖 Model AI: Nano Banana 2.1","kar_model")],
      [("⚪ 1K (Standar)" if st["res"]=="1K" else "1K (Standar)","kar_res_1K"), ("⚪ 2K (Ultra HD ⭐)" if st["res"]=="2K" else "2K (Ultra HD ⭐)","kar_res_2K")],
      [(f"{'⚪ ' if st['jumlah']==n else ''}{n} Foto", f"kar_jml_{n}") for n in (1,2,3,4)],
      [(f"{'⚪ ' if st['rasio']==r else ''}{r}", f"kar_rasio_{r}") for r in ("9:16","1:1","16:9")],
      [("📝 Custom Tambahan (di Luar Kategori)","kar_custom")],
      [("🚀 [ MULAI BUAT KARAKTER ] 🚀","kar_mulai")],
      [("🔄 Reset Setelan","kar_reset"),("⬅️ Menu Utama","menu")]]
    kirim(chat, f"🧑 PEMBUAT KARAKTER AI\n💰 {saldo(uid):,} Kredit\n\nResolusi: {st['res']}\nJumlah Output: {st['jumlah']} Foto Sekaligus\nRasio Gambar: {st['rasio']}\n\n💰 Estimasi Biaya: Est. 220 – 440 Kredit\n(Biaya final menyesuaikan hasil; kelebihan otomatis dikembalikan)".replace(",","."), rows)

def unduh_video(chat, uid, url):
    import subprocess, glob, os, threading
    def kerja():
        try:
            kirim(chat, "⏳ Mengunduh video, tunggu sebentar...")
            out = f"/tmp/dl-{uid}-%(id)s.%(ext)s"
            r = subprocess.run([os.environ.get("YT_DLP_BIN","yt-dlp"),"--no-playlist","-f","mp4/best[height<=1080]/best","--max-filesize","50M","-o",out,url], capture_output=True, text=True, timeout=300)
            files = sorted(glob.glob(f"/tmp/dl-{uid}-*"), key=os.path.getmtime, reverse=True)
            if not files:
                kirim(chat, "❌ Gagal mengunduh. Pastikan link publik dan benar, lalu coba lagi.", [[("⬇️ Download Lagi","download")],[("⬅️ Menu Utama","menu")]])
                return
            f = files[0]
            with open(f,"rb") as fh:
                SESI.post(f"https://api.telegram.org/bot{TOKEN}/sendVideo", data={"chat_id":chat,"caption":"✅ Selesai! Diunduh via PIN MEDIA AI"}, files={"video":fh}, timeout=600)
            os.remove(f)
            kirim(chat, "Mau unduh video lain?", [[("⬇️ Download Lagi","download")],[("⬅️ Menu Utama","menu")]])
        except Exception as e:
            kirim(chat, "❌ Gagal mengunduh. Coba link lain ya.", [[("⬇️ Download Lagi","download")],[("⬅️ Menu Utama","menu")]])
    threading.Thread(target=kerja, daemon=True).start()

def main():
    pulihkan_order()
    if not TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN belum diisi")
    offset = 0
    api("setMyCommands", {"commands": [
        {"command": "start", "description": "🏠 Menu Utama"},
        {"command": "videoekonomis", "description": "💰 Buat Video AI — Ekonomis"},
        {"command": "videopremium", "description": "👑 Buat Video AI — Premium"},
        {"command": "gambarekonomis", "description": "💰 Buat Gambar AI — Ekonomis"},
        {"command": "gambarpremium", "description": "👑 Buat Gambar AI — Premium"},
        {"command": "saldo", "description": "💰 Profil & Saldo Saya"},
        {"command": "harga", "description": "🏷 Daftar Harga"},
        {"command": "topup", "description": "⚡ Top Up Kredit dan Langganan"},
        {"command": "web", "description": "🌐 Sambungkan ke Web"},
        {"command": "poin", "description": "🪙 Poin Saya"},
        {"command": "admin", "description": "🛠 Panel Admin"},
    ]})
    print("Bot jalan (uji coba)...")
    while True:
        try:
            upd = api("getUpdates", {"offset": offset, "timeout": 50})
        except Exception as e:
            print("getUpdates error:", e); time.sleep(5); continue
        for u in upd.get("result", []):
            offset = u["update_id"] + 1
            msg = u.get("message") or {}
            cb = u.get("callback_query") or {}
            chat = (msg.get("chat") or cb.get("message", {}).get("chat") or {}).get("id")
            uid = (msg.get("from") or cb.get("from") or {}).get("id")
            if not chat or not uid:
                continue
            teks = (msg.get("text") or "").strip()
            data = cb.get("data", "")
            if data and cb.get("message", {}).get("message_id"):
                PESAN_AKTIF[chat] = cb["message"]["message_id"]
            try: api("answerCallbackQuery", {"callback_query_id": cb["id"]})
            except Exception: pass
            if teks.startswith(("/videoekonomis", "/videopremium", "/gambarekonomis", "/gambarpremium")):
                kirim(chat, "Fitur generate aktif setelah kunci API generator tersambung. Saldo & harga sudah bisa dicek di menu.", [[("⬅️ Menu Utama", "menu")]])
            elif teks.startswith("/contoh_asli") and uid in ADMIN_IDS:
                generate_contoh_asli(chat)
            elif teks.startswith("/web"):
                kirim_kode_web(chat, uid)
            elif teks.startswith("/saldo"):
                kirim(chat, f"💰 Saldo kamu: {_rp(saldo(uid))} kredit • 🪙 {_rp(saldo_poin(uid))} poin",
                      [[("🪙 Poin Saya", "poin")], [("⬅️ Menu Utama", "menu")]])
            elif teks.startswith("/poin"):
                layar_poin(chat, uid)
            elif teks.startswith("/admin"):
                layar_admin(chat, uid)
            elif teks.startswith("/harga"):
                daftar_harga(chat)
            elif teks.startswith("/topup"):
                layar_topup(chat, uid)
            elif teks.startswith("/start") or data == "menu":
                bagian = teks.split()
                if len(bagian) > 1 and bagian[1].startswith("ref_"):
                    try:
                        pengajak = int(bagian[1][4:])
                        c = db(); saldo(uid)
                        ada = c.execute("SELECT pengajak FROM users WHERE id=?", (uid,)).fetchone()[0]
                        if pengajak != uid and not ada:
                            c.execute("UPDATE users SET pengajak=? WHERE id=?", (pengajak, uid)); c.commit()
                    except Exception:
                        pass
                menu_utama(chat, uid)
            elif data == "saldo":
                kirim(chat, f"💰 Saldo kamu: {saldo(uid):,} kredit", [[("⬅️ Kembali", "menu")]])
            elif data == "harga":
                daftar_harga(chat)
            elif data == "contoh_model":
                kirim(chat, "🖼 CONTOH KARAKTER TIAP MODEL\n━━━━━━━━━━━━━━\nKatalog model di web: pinmedia.biz.id/#model\n(Karakter tiap model di bawah; hasil nyata tergantung prompt.)\n\n🍌 Nano Banana — produk bersih & cepat, konten harian\n🔷 GPT Image — teks di gambar rapi, poster promo\n🎼 Seedream — warna kaya & artistik, ilustrasi\n🌟 Muse — video hemat, gerak ringan, Reels\n⚡ Omni Flash — sinematik, gerak halus, iklan\n🔷 Veo 3.1 Lite — realistis & stabil\n⚫ Grok — berani & kontras, konten viral\n🎼 Seedance — gerak kompleks & dinamis, aksi/tarian\n🎥 Kling — fisika & ekspresi paling realistis, premium\n🟣 Wan/HappyWan — karakter konsisten, anime kuat\n🔥 Motion Control — tiru gerakan video acuan\n🎙 Lipsync — bibir sinkron suara, presenter\n🎵 Lyria/Studio Suara — musik & backsound\n🔎 Video Upscaler — perjelas video buram", [[("🎬 Buat Video AI", "video")], [("🖼 Buat Gambar AI", "gambar")], [("⬅️ Menu Utama", "menu")]])
            elif data == "harga_video":
                daftar_harga_jenis(chat, "video")
            elif data == "harga_gambar":
                daftar_harga_jenis(chat, "gambar")
            elif data == "topup":
                layar_topup(chat, uid)
            elif data.startswith("tu_") and data[3:].isdigit():
                hasil = pembayaran.buat_invoice(db(), uid, int(data[3:]))
                if hasil["status"] == "menunggu":
                    kirim(chat, f"⚡ Invoice top up Rp{_rp(hasil['jumlah_rp'])} dibuat. "
                                "Bayar QRIS lewat tombol di bawah; kredit masuk "
                                "otomatis setelah pembayaran terkonfirmasi.",
                          [[("💳 Bayar QRIS", hasil["payment_url"])],
                           [("⬅️ Kembali", "topup")]])
                else:
                    kirim(chat, "⚡ " + hasil.get("error", "Top up belum tersedia."),
                          [[("⬅️ Kembali", "topup")]])
            elif data == "video":
                kirim(chat, f"🎬 PILIH KATEGORI MODEL VIDEO AI\n💰 {saldo(uid):,} Kredit\n\n💰 MODEL EKONOMIS\n• Harga bisa berubah sewaktu-waktu.\n• Ketersediaan model tidak dijamin, sewaktu-waktu bisa tutup sementara.\n\n👑 MODEL PREMIUM\n• Jauh lebih stabil, harga juga stabil.\n• Kualitas hasil tetap tergantung skill kreator. Harga mahal bukan jaminan hasil pasti bagus.".replace(",","."), [[("💰 MODEL EKONOMIS", "video_eko")], [("👑 MODEL PREMIUM", "video_prem")], [("⬅️ Menu Utama", "menu")]])
            elif data == "video_eko":
                kirim(chat, f"💰 MODEL VIDEO EKONOMIS\n💰 {saldo(uid):,} Kredit\n\nℹ️ Harga bisa berubah sewaktu-waktu, ketersediaan model tidak dijamin.\n\nPilih jenis model. Angka di tombol = harga termurah dalam Kredit.".replace(",","."),
                  [[("💰 Lihat Semua Harga","harga_video")],
                   [("🔥 Motion Control · 1.440+","eko_mc")],
                   [("⚡ Omni Flash & Veo · 500+","eko_omni")],
                   [("🎥 Kling · 5.190+","eko_kling")],
                   [("🎼 Seedance · 5.190+","eko_seed")],
                   [("🟣 Wan & HappyWan · 5.000+","eko_wan")],
                   [("⚫ Grok & Muse · 380+","eko_grok")],
                   [("🎙 Lipsync & Perjelas · 210/detik","eko_lip")],
                   [("⬅️ Kembali","video")]])
            elif data == "eko_mc":
                kirim(chat, f"🔥 MOTION CONTROL · 6 model\n💰 {saldo(uid):,} Kredit\n\nHarga dalam Kredit. Tanda + = harga mulai dari (tergantung durasi/resolusi).".replace(",","."),
                  [[("🎥 MC Kling 2.6 STD 30s · 1.440","m_mc26std")],
                   [("🎥 Kling MC 2.6 Std · 2.810","m_mcv8")],
                   [("🎥 MC Kling 2.6 PRO 30s · 2.380","m_mc26pro")],
                   [("🎥 MC Kling 3.0 STD 30s · 3.310","m_mc30std")],
                   [("🎥 MC Kling 3.0 PRO 30s · 3.750","m_mc30pro")],
                   [("🟣 Wan Motion 15s · 1.880","m_wanmotion")],
                   [("Jenis Lain","video_eko"),("💰 Semua Harga","harga_video")]])
            elif data in ("eko_omni","eko_kling","eko_seed","eko_wan","eko_grok","eko_lip"):
                grup = {
                 "eko_omni": ("⚡ OMNI FLASH & VEO", [("⚡ Omni Flash 10s · 500","m_omni"),("⚡ Omni Flash 15s · 620","m_omni15"),("🔷 Veo 3.1 Lite · 1.440","m_veolite")]),
                 "eko_kling": ("🎥 KLING", [("🎥 Kling 2.5 Turbo 10s · 5.190","m_kling25t"),("🎥 Kling 2.1 Pro 10s · 5.190","m_kling21"),("🎥 Kling 4 20s · 8.440","m_kling4v5")]),
                 "eko_seed": ("🎼 SEEDANCE", [("🎼 Seedance 2 15s · 5.190","m_seed2")]),
                 "eko_wan": ("🟣 WAN & HAPPYWAN", [("🟣 Wan 3.0 Video · 5.000","m_wanv1")]),
                 "eko_grok": ("⚫ GROK & MUSE", [("🌟 Muse AI 10s · 380","m_muse"),("⚫ Grok 1.5 Lite · 560","m_groklite"),("⚫ Grok 1.5 · 1.440","m_grok15")]),
                 "eko_lip": ("🎙 LIPSYNC & PERJELAS", [("🎙 Lipsync HD · 320/detik","m_lipsync"),("⚡ Motion Control · 310/detik","m_motion")]),
                }[data]
                kirim(chat, f"{grup[0]}\n💰 {saldo(uid):,} Kredit\n\nHarga dalam Kredit, sudah termasuk margin layanan kami.".replace(",","."),
                  [[(t,d)] for t,d in grup[1]] + [[("Jenis Lain","video_eko"),("💰 Semua Harga","harga_video")]])
            elif data == "video_prem":
                kirim(chat, "👑 VIDEO PREMIUM\nPilih model, lalu kirim prompt (dan foto jika perlu):", [[("Wan 3.0 — 4.860 kredit", "m_wan")], [("Seedance 2.0 Mini — 5.180 kredit", "m_seedmini")], [("Kling 2.5 Turbo Pro — 5.400 kredit", "m_kling25")], [("Kling 3.0 — 9.060 kredit", "m_kling3")], [("Kling 3.0 Turbo — 11.660 kredit", "m_kling3t")], [("Seedance 2.5 — 14.240 kredit", "m_seed25")], [("Kling 4.0 — 18.450 kredit", "m_kling4")], [("⬅️ Kembali", "video")]])
            elif data == "gambar":
                kirim(chat, f"🖼 PILIH KATEGORI MODEL GAMBAR AI\n💰 {saldo(uid):,} Kredit\n\n💰 MODEL GAMBAR EKONOMIS\n• Harga bisa berubah sewaktu-waktu.\n• Ketersediaan model tidak dijamin, sewaktu-waktu bisa tutup sementara.\n\n👑 MODEL GAMBAR PREMIUM\n• Jauh lebih stabil, harga juga stabil.\n• Kualitas hasil tetap tergantung skill kreator. Harga mahal bukan jaminan hasil pasti bagus.".replace(",","."),
                  [[("💰 MODEL GAMBAR EKONOMIS","gambar_eko")],[("👑 MODEL GAMBAR PREMIUM","gambar_prem")],[("⬅️ Menu Utama","menu")]])
            elif data == "gambar_eko":
                kirim(chat, f"💰 PILIH MODEL GAMBAR EKONOMIS:\n💰 {saldo(uid):,} Kredit\n\nℹ️ Harga bisa berubah sewaktu-waktu, ketersediaan model tidak dijamin.".replace(",","."),
                  [[("🍌 Nano Banana 3 · 190 Kredit","g_nb3v17")],
                   [("🍌 Nano Banana Pro · 190 Kredit","g_nbpv17")],
                   [("🍌 Nano Banana 3 V7 · 250 Kredit","g_nb3v7")],
                   [("🔷 GPT Image 2.6 1K · 270 Kredit","g_gpt26")],
                   [("⬅️ Kembali","gambar")]])
            elif data == "gambar_prem":
                kirim(chat, f"👑 PILIH MODEL GAMBAR PREMIUM:\n💰 {saldo(uid):,} Kredit\n\nBiaya final menyesuaikan resolusi & detail render; kelebihan otomatis dikembalikan ke Kredit Anda.".replace(",","."),
                  [[("🍌 Nano Banana 2.1 · 410 Kredit","g_nb21")],
                   [("🎼 Seedream 5.5 · 430 Kredit","g_sd55")],
                   [("🍌 Nano Banana 3 · 620 Kredit","g_nb3")],
                   [("🎼 Seedream 5.0 Pro · 880 Kredit","g_sd50p")],
                   [("🍌 Nano Banana Pro · 1.090 Kredit","g_nbp")],
                   [("⬅️ Kembali","gambar")]])
            elif data == "prompt":
                kirim(chat, "🗒 BUAT PROMPT AI\n\n🎬 Video ke Prompt\nKirim video (maks 1 menit), AI menulis prompt siap pakai per klip: gerakan, sudut kamera, narasi. Prompt keluar dalam Bahasa Indonesia & Inggris, tinggal salin.\n\n🖼 Gambar ke Prompt\nKirim foto, AI menulis prompt yang meniru gambar itu: pose, letak, framing, sudut kamera, cahaya, gaya.\n\n✍️ Ide ke Prompt (gratis)\nKirim ide kasarmu, kubantu ubah jadi prompt siap pakai.", [[("🎬 Video ke Prompt","prompt_video")],[("🖼 Gambar ke Prompt","prompt_gambar")],[("✍️ Ide ke Prompt (Gratis)","prompt_ide")],[("⬅️ Menu Utama", "menu")]])
            elif data == "prompt_video":
                kirim(chat, "🎬 Kirim videonya sekarang\n\n• Kirim file video, atau tempel link TikTok / YouTube / FB / IG.\n• Maksimal 1 menit.", [[("❌ Batal","prompt")]])
            elif data == "prompt_gambar":
                kirim(chat, "🖼 Kirim fotonya sekarang\n\nKirim sebagai foto atau file (JPG/PNG). AI akan meniru pose, letak, framing, sudut kamera, cahaya, dan gayanya.", [[("❌ Batal","prompt")]])
            elif data == "prompt_ide":
                kirim(chat, "✍️ IDE KE PROMPT (GRATIS)\nPilih gaya, lalu kirim ide kasarmu 1 kalimat.", [[("🛍 Jualan Produk","gaya_Jualan Produk"),("👗 Outfit Try-On","gaya_Outfit Try-On")],[("🎂 Ucapan & Greeting","gaya_Ucapan & Greeting"),("🎭 Drama Pendek","gaya_Drama Pendek")],[("✍️ Bebas","gaya_Bebas")],[("⬅️ Kembali","prompt")]])
            elif data.startswith("gaya_"):
                gaya = data[5:]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS sesi(id INTEGER PRIMARY KEY, gaya TEXT)")
                c.execute("INSERT OR REPLACE INTO sesi(id,gaya) VALUES(?,?)", (uid, gaya)); c.commit()
                kirim(chat, f"✍️ Gaya: {gaya}\nKirim ide kasarmu dalam 1 kalimat (Bahasa Indonesia bebas).", [[("❌ Batal","prompt")]])
            elif data == "faceless":
                kirim(chat, f"📲 VIDEO FACELESS\n💰 {saldo(uid):,} Kredit\n\nVideo tanpa wajah: gambar & video yang nyambung dengan kalimat, suara narasi, teks muncul per kata, dan musik latar. Cocok untuk TikTok, Reels, dan Shorts.\n\n1️⃣ Pilih jenis konten (tidak yakin? pilih Otomatis):\n30 dtk — 1.250 kredit • 60 dtk — 1.880 kredit".replace(",","."),
                  [[("Otomatis","fl_Otomatis"),("Kata motivasi","fl_Kata motivasi")],[("Fakta unik","fl_Fakta unik"),("Daftar (5 hal...)","fl_Daftar")],[("Tips & cara","fl_Tips & cara"),("Cerita singkat","fl_Cerita singkat")],[("Edukasi","fl_Edukasi"),("Sejarah / tokoh","fl_Sejarah")],[("Renungan","fl_Renungan")],[("⬅️ Menu Utama", "menu")]])
            elif data.startswith("fl_"):
                jenis = data[3:]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,?)", (uid, "faceless", "topik", jenis)); c.commit()
                kirim(chat, f"Jenis: {jenis}\n2️⃣ Tulis tema videonya dalam satu kalimat.\n\nContoh:\n• 5 kebiasaan pagi orang produktif\n• Kenapa madu tidak pernah basi\n• Berani memulai walau belum siap", [[("❌ Batal","faceless")]])
            elif data == "motion":
                kirim(chat, f"✨ MOTION GRAFIS\n💰 {saldo(uid):,} Kredit\n\nVideo animasi: tulisan bergerak, kartu & grafik, ikon 3D, logo aplikasi, suara narasi, dan teks per kata. Info di naskah dicari dulu dari internet, jadi topik terbaru pun nyambung. Cocok untuk konten edukasi, teknologi, tutorial, dan perbandingan.\n\n1️⃣ Pilih gaya di bawah (tidak yakin? pilih Otomatis):\n30 dtk — 1.250 kredit".replace(",","."),
                  [[("Otomatis (dipilih AI)","mg_Otomatis")],[("Flat Teknologi · tutorial aplikasi, AI, workflow","mg_Flat Teknologi")],[("Isometrik 3D · cara kerja, proses, sains, bisnis","mg_Isometrik 3D")],[("Grafik & Angka · data, laporan, perbandingan angka","mg_Grafik Angka")],[("Papan Tulis Kapur · pelajaran, sejarah","mg_Papan Tulis Kapur")],[("Spidol Papan Putih · tips, cara kerja, penjelasan bisnis","mg_Spidol Papan Putih")],[("Teks Berita · berita viral, info terkini","mg_Teks Berita")],[("Neon Malam · promo, kuliner, hiburan","mg_Neon Malam")],[("Piksel Retro · fakta unik, gaming, anak muda","mg_Piksel Retro")],[("Kartun · tokoh imut menjelaskan","mg_Kartun")],[("Kartun Cerita · kisah & sejarah bertutur","mg_Kartun Cerita")],[("Stickman · orang lidi lucu menjelaskan","mg_Stickman")],[("⬅️ Menu Utama", "menu")]])
            elif data.startswith("mg_"):
                gaya = data[3:]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,?)", (uid, "motion", "topik", gaya)); c.commit()
                kirim(chat, f"Gaya: {gaya}\n2️⃣ Tulis tema videonya dalam satu kalimat.\n\nContoh:\n• Perbandingan Gemini 4 Argon, Carbon dan Hydrogen\n• Cara kerja transfer bank dalam 5 langkah\n• Laporan penjualan toko online naik 40% bulan ini", [[("❌ Batal","motion")]])
            elif data == "remake":
                kirim(chat, f"🔁 REMAKE VIDEO\n💰 {saldo(uid):,} Kredit\n\nMau remake yang mana?\n\n🛍 Remake Affiliate: untuk video jualan. Kamu kirim foto produk supaya produknya sama persis.\n🎬 Remake Biasa: tiru videonya saja, tanpa foto produk.\n\nHarga: 940 Kredit per 15 detik.".replace(",","."), [[("🛍 Remake Affiliate","remake_aff")],[("🎬 Remake Biasa (tanpa produk)","remake_biasa")],[("❌ Batal", "menu")]])
            elif data in ("remake_aff","remake_biasa"):
                kirim(chat, "🔁 Kirim video acuan yang mau di-remake sekarang" + (" + foto produkmu." if data=="remake_aff" else "."), [[("❌ Batal","remake")]])
            elif data == "removewm":
                kirim(chat, f"🌈 REMOVE WM\n💰 {saldo(uid):,} Kredit\n\nKhusus watermark bintang Omni Flash (logo bintang di pojok kanan bawah video).\n\n💰 60 Kredit per video\n📩 Kirim file video atau tempel link-nya sekarang (maks 16 detik).\n\nLogo dicek dulu sebelum bayar. Video tanpa watermark bintang tidak diproses dan Kredit tidak terpotong. Watermark lain (TikTok, CapCut, tulisan, logo lain) tidak bisa dihapus.".replace(",","."), [[("❌ Batal", "menu")]])
            elif data == "download":
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,NULL)", (uid, "download", "link")); c.commit()
                kirim(chat, "⬇️ DOWNLOAD VIDEO\n————————————\nKirim link video dari:\n• TikTok (vt.tiktok.com/...)\n• YouTube Shorts\n• Facebook Reel\n• Instagram Reel\n\nℹ️ TikTok tanpa watermark. YouTube kualitas maks 1080p, durasi maks 20 menit. Facebook & Instagram hanya video publik (bukan akun privat).\n\n👉 Kirimkan link-nya sekarang untuk langsung mengunduh!", [[("🚫 Beli Layanan Tanpa Iklan (6.250 Kredit/Bulan)","download_noads")],[("❌ Batal","menu")]])
            elif data == "download_noads":
                kirim(chat, "🚫 LAYANAN TANPA IKLAN\n6.250 Kredit/Bulan\n\nFitur ini segera aktif. Sementara download tetap bisa dipakai gratis.", [[("⬅️ Kembali","download")]])
            elif data in ("multi_foto","video_acuan","ubah_foto","foto_model","suara","perjelas","klip_yt"):
                info = {
                 "multi_foto": ("🧩 MULTI FOTO KE VIDEO", "Gabungkan beberapa foto jadi satu video bergerak (transisi halus antar foto). Cocok untuk katalog produk & slideshow premium.\n\n💰 Harga usul: mulai 520 kredit/video\n📩 Kirim 2–6 foto sekarang, urut sesuai alur video."),
                 "video_acuan": ("🎞 VIDEO ACUAN", "Buat video baru mengikuti gaya, gerakan & sudut kamera video acuanmu.\n\n💰 Harga usul: mulai 940 kredit/15 detik\n📩 Kirim video acuannya sekarang."),
                 "ubah_foto": ("✨ UBAH FOTO AI", "Ubah foto jadi gaya lain: anime, kartun, lukisan, vintage, dan lainnya.\n\n💰 Harga usul: 200–450 kredit/foto\n📩 Kirim fotonya sekarang."),
                 "foto_model": ("📸 FOTO MODEL AI", "Foto produkmu dipakai model AI: baju, tas, aksesoris tampil seperti photoshoot.\n\n💰 Harga usul: 260–640 kredit/foto\n📩 Kirim foto produkmu sekarang."),
                 "suara": ("🎙 STUDIO SUARA", "Buat lagu AI, narasi suara, dan kloning suara untuk kontenmu.\n\n💰 Harga usul: lagu 1.560 kredit • kloning suara 810 kredit\n📩 Tulis lirik/tema lagunya sekarang."),
                 "perjelas": ("🔎 PERJELAS VIDEO", "Tingkatkan ketajaman & resolusi video buram jadi jernih untuk TikTok/Reels/Shorts.\n\n💰 Harga usul: 400 kredit/video\n📩 Kirim videonya sekarang (MP4/MOV, maks 3 menit/50 MB)."),
                 "klip_yt": ("✂️ KLIP YOUTUBE", "Ubah video YouTube panjang jadi klip pendek 9:16 siap posting, lengkap subtitle.\n\n💰 Harga usul: 500 kredit/klip\n📩 Tempel link YouTube-nya sekarang."),
                }[data]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                peta = {"multi_foto":"f_multi","video_acuan":"f_ref","ubah_foto":"f_transform","foto_model":"f_model","suara":"f_voice","perjelas":"f_sharpen"}
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,NULL)", (uid, peta.get(data,"intake_"+data), "media")); c.commit()
                akhir = "\n\n🚧 Fitur ini SEGERA HADIR — kirimanmu daftar tunggu, kredit TIDAK dipotong." if data=="klip_yt" else "\n\nKredit dipotong saat proses dimulai; gagal = kembali otomatis."
                kirim(chat, f"{info[0]}\n💰 {saldo(uid):,} Kredit\n\n{info[1]}{akhir}".replace(",","."), [[("⬅️ Menu Utama","menu")]])
            elif data == "storyboard":
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,NULL)", (uid, "storyboard", "tema")); c.commit()
                kirim(chat, "🎬 STORYBOARD (GRATIS)\nTulis tema/ide videomu 1 kalimat, kubuatkan papan cerita 6 adegan siap generate.", [[("❌ Batal","menu")]])
            elif data == "tpl_prompt":
                kirim(chat, "📝 TEMPLATE PROMPT (GRATIS)\nPilih template siap pakai, tinggal ganti bagian dalam [kurung]:",
                  [[("🛍 Jualan Produk","tpl_jualan"),("👗 Try-On Outfit","tpl_tryon")],
                   [("🍜 Kuliner","tpl_kuliner"),("🏠 Properti","tpl_properti")],
                   [("🎂 Ucapan","tpl_ucapan"),("🎭 Drama","tpl_drama")],
                   [("⬅️ Menu Utama","menu")]])
            elif data.startswith("tpl_"):
                tpl = {
                 "tpl_jualan": "Product showcase: [produk] on clean background, slow push-in, soft studio light, gentle rotation, premium ad style, vertical 9:16, 10 seconds.",
                 "tpl_tryon": "Outfit try-on: model wearing [outfit], smiles at camera, gentle spin, natural daylight, cozy room, vertical 9:16, 10 seconds.",
                 "tpl_kuliner": "Food video: [makanan] steaming hot, cheese pull / sauce drizzle close-up, warm light, appetizing, vertical 9:16, 10 seconds.",
                 "tpl_properti": "Property tour: [jenis properti], smooth gimbal walkthrough, bright windows, modern interior, vertical 9:16, 15 seconds.",
                 "tpl_ucapan": "Warm greeting: [ucapan], friendly smile, golden bokeh, festive background, vertical 9:16, 10 seconds.",
                 "tpl_drama": "Short drama: [situasi], emotional close-up, cinematic light, realistic expression, vertical 9:16, 10 seconds.",
                }.get(data, "")
                kirim(chat, f"📝 TEMPLATE SIAP PAKAI:\n\n{tpl}\n\nSalin, ganti [kurung], lalu pakai di Buat Video AI.", [[("🎞 Buat Video AI","video")],[("📝 Template Lain","tpl_prompt")]])
            elif data == "bahasa":
                kirim(chat, "🌐 BAHASA / LANGUAGE\nPilih bahasa bot:", [[("🇮🇩 Bahasa Indonesia","lang_id"),("🇬🇧 English","lang_en")],[("⬅️ Menu Utama","menu")]])
            elif data in ("lang_id","lang_en"):
                c = db()
                try: c.execute("ALTER TABLE users ADD COLUMN bahasa TEXT DEFAULT 'id'")
                except Exception: pass
                saldo(uid); c.execute("UPDATE users SET bahasa=? WHERE id=?", (data[5:], uid)); c.commit()
                kirim(chat, "✅ Bahasa tersimpan: Bahasa Indonesia." if data=="lang_id" else "✅ Language saved: English. (Menu translation rolls out gradually.)", [[("⬅️ Menu Utama","menu")]])
            elif data == "grup":
                kirim(chat, "👥 GRUP DISKUSI\nGrup komunitas PIN MEDIA AI segera dibuka. Pantau pengumuman di bot ini.", [[("⬅️ Menu Utama", "menu")]])
            elif data == "cs":
                kirim(chat, "🎧 CS 24 JAM\nTulis kendalamu di sini, admin akan membalas. Sertakan ID Telegram-mu (menu Profil Saya → Cek ID).", [[("⬅️ Menu Utama", "menu")]])
            elif data == "galeri":
                kirim(chat, "🗂 GALERI KREATOR\nKarya kreator lain: template video & foto siap pakai ulang.\n\nFilter: Semua • Affiliate • Template Baru • Video • Foto\nUrut: Terbaru • Populer • Gratis • Tersimpan\n\nGaleri sedang diisi karya pertama PIN MEDIA. Nanti karya user bisa dijual di sini dan kreatornya dapat bagian.", [[("⬅️ Menu Utama", "menu")]])
            elif data == "booster":
                kirim(chat, f"🔥 BOOSTER VIDEO FYP (STUDIO READY)\n\nOptimasi resolusi, bitrate & encoding video agar jernih dan optimal saat diunggah ke TikTok, Reels & Shorts.\n\n📌 1 akun = 1 nomor server yang sama, konsisten. Beda akun/niche = nomor server terpisah.\n⚠️ Bukan jaminan FYP; hasil tetap tergantung kualitas & hook kontenmu.\n\n⚡ Server Aktif: Server 1\n💰 Tarif: 400 Kredit/video\n👛 Kredit Anda: {saldo(uid):,} Kredit\n\n👇 Kirim video Anda (MP4/MOV, maks 3 menit/50 MB).".replace(",", "."), [[("⬆️ Kirim Video Sekarang", "booster_kirim")], [("🔢 Ganti Nomor Server (sekarang: Server 1)", "booster_server")], [("⬅️ Menu Utama", "menu")]])
            elif data == "booster_server":
                tombol=[[("✅ ⚡ Server 1", "srv1"), ("⚡ Server 2", "srv2")],[("⚡ Server 3", "srv3"), ("⚡ Server 4", "srv4")],[("⚡ Server 5", "srv5"), ("⚡ Server 6", "srv6")],[("⚡ Server 7", "srv7"), ("⚡ Server 8", "srv8")],[("⚡ Server 9", "srv9"), ("⚡ Server 10", "srv10")],[("📄 Hal 1/10", "srvhal"), ("Maju ➡️", "srvnext")],[("⬅️ Kembali", "booster")]]
                kirim(chat, "🔢 PILIH NOMOR SERVER\nPakai 1 nomor yang sama untuk 1 akun. Server aktif Anda: Server 1.", tombol)
            elif data == "karakter":
                kirim(chat, f"🧑 STUDIO KARAKTER\n💰 {saldo(uid):,} Kredit\n\nStudio kreasi & transformasi karakter AI presisi tinggi:\n\n👤 Pembuat Karakter AI:\nCiptakan karakter AI original unik (Multi-output 1–4 foto!).\n\n🖼 Background Swap:\nPindahkan subjek dari Foto 1 ke latar belakang Foto 2 dengan pencahayaan alami.\n\n👗 Outfit & Product Swap:\nGanti busana/pakaian model Foto 1 dengan pakaian dari Foto 2.\n\n💃 Swap Position & Pose:\nSamakan postur & sudut kamera karakter Anda dari Foto atau Video acuan.\n\n💰 Tarif Transparan: Est. 410 – 940 Kredit\n(kelebihan otomatis dikembalikan)".replace(",","."),
                  [[("👤 Pembuat Karakter AI","karakter_buat")],[("😊 Face Swap (Ganti Wajah)","swap_face")],[("🖼 Background Swap (Ganti Latar)","swap_bg")],[("👕 Outfit & Product Swap (Ganti Busana)","swap_outfit")],[("💃 Swap Position & Pose (Foto / Video)","swap_pose")],[("⬅️ Menu Utama","menu")]])
            elif data == "karakter_buat":
                layar_karakter(chat, uid)
            elif data == "kar_remix":
                import random
                st = karakter_state(uid)
                st["pilihan"] = {k: random.choice(v[1]) for k,v in KATEGORI.items()}
                layar_karakter(chat, uid)
            elif data == "kar_reset":
                KARAKTER.pop(uid, None); layar_karakter(chat, uid)
            elif data.startswith("kar_res_"):
                karakter_state(uid)["res"] = data[8:]; layar_karakter(chat, uid)
            elif data.startswith("kar_jml_"):
                karakter_state(uid)["jumlah"] = int(data[8:]); layar_karakter(chat, uid)
            elif data.startswith("kar_rasio_"):
                karakter_state(uid)["rasio"] = data[10:]; layar_karakter(chat, uid)
            elif data == "kar_model":
                kirim(chat, "🤖 PILIH ENGINE MODEL GAMBAR AI\n\nPilih model generator gambar untuk merender karakter baru:\n💡 Biaya final menyesuaikan model; kelebihan otomatis dikembalikan setelah render.",
                  [[("💎 Grok Image 2.0 (~530 Kredit)","karmodel_g_grok")],[("💎 Seedream 5.0 Pro (~940 Kredit) • Rekomendasi ⭐","karmodel_g_sd50p")],[("💎 Seedream 5.5 (~430 Kredit)","karmodel_g_sd55")],[("💎 Nano Banana 2.1 (~410 Kredit) • Termurah ⚡","karmodel_g_nb21")],[("💎 Nano Banana Pro (~1.090 Kredit)","karmodel_g_nbp")],[("💎 GPT Image 2.6 (~270 Kredit)","karmodel_g_gpt26")],[("⬅️ Kembali","karakter_buat")]])
            elif data.startswith("karmodel_"):
                karakter_state(uid)["model"] = data[9:]; layar_karakter(chat, uid)
            elif data == "kar_custom":
                kirim(chat, "📝 Kirim custom tambahanmu (di luar kategori), contoh: memegang kopi, senyum ke kamera.", [[("⬅️ Kembali","karakter_buat")]])
            elif data == "kar_mulai":
                st = karakter_state(uid)
                prompt = "Original AI character portrait, " + ", ".join(st["pilihan"].values()) + f", photorealistic, {st['rasio']} aspect ratio"
                threading.Thread(target=generate, args=(chat, uid, st["model"], prompt), daemon=True).start()
            elif data == "kar_wajah":
                st = karakter_state(uid); p = st["pilihan"]
                def tanda(k,v): return ("⚪ " if p.get(k)==v else "")+v
                rows = [[("——— 👤 JENIS KELAMIN ———","karakter_buat")],
                  [(tanda("kelamin","Wanita"),"karpil_kelamin_0"),(tanda("kelamin","Pria"),"karpil_kelamin_1")],
                  [("——— ⏳ RENTANG USIA ———","karakter_buat")],
                  [(tanda("usia","18–21 th"),"karpil_usia_0"),(tanda("usia","22–25 th"),"karpil_usia_1"),(tanda("usia","26–30 th"),"karpil_usia_2")],
                  [(tanda("usia","31–38 th"),"karpil_usia_3"),(tanda("usia","40+ th"),"karpil_usia_4")],
                  [("——— 🎨 WARNA KULIT ———","karakter_buat")],
                  [(tanda("kulit","Kuning Langsat"),"karpil_kulit_0"),(tanda("kulit","Sawo Matang"),"karpil_kulit_1")],
                  [(tanda("kulit","Putih Cerah"),"karpil_kulit_2"),(tanda("kulit","Sun Tan"),"karpil_kulit_3"),(tanda("kulit","Caramel"),"karpil_kulit_4")],
                  [("——— 💎 BENTUK WAJAH & DAGU ———","karakter_buat")],
                  [(tanda("wajah","Oval Proporsional"),"karpil_wajah_0"),(tanda("wajah","Bulat / Cute"),"karpil_wajah_1")],
                  [(tanda("wajah","Tirus V-Shape"),"karpil_wajah_2"),(tanda("wajah","Heart-Shape"),"karpil_wajah_3")],
                  [(tanda("wajah","Rahang Tegas Model"),"karpil_wajah_4"),(tanda("wajah","Dagu Belah Cleft"),"karpil_wajah_5")],
                  [(tanda("wajah","Rahang Persegi Maskulin"),"karpil_wajah_6"),(tanda("wajah","Dagu Bulat Manis"),"karpil_wajah_7")],
                  [("✏️ CUSTOM (MENGGANTIKAN PILIHAN)","karakter_buat")],
                  [("✏️ Tulis Sendiri: ⏳ Usia","karpil_usia_custom")],
                  [("✏️ Tulis Sendiri: 🎨 Warna Kulit","karpil_kulit_custom")],
                  [("✏️ Tulis Sendiri: 💎 Bentuk Wajah","karpil_wajah_custom")],
                  [("Selesai & Kembali","karakter_buat")]]
                kirim(chat, "👤 WAJAH & DAGU\nSilakan sesuaikan jenis kelamin, rentang usia, warna kulit eksotis, dan bentuk wajah:", rows)
            elif data.startswith("kar_") and data[4:] in KATEGORI:
                k = data[4:]; nama, opsi = KATEGORI[k]; st = karakter_state(uid)
                rows = [[(f"——— {nama.upper()} ———","karakter_buat")]]
                for i in range(0, len(opsi), 2):
                    rows.append([(f"{'⚪ ' if st['pilihan'][k]==o else ''}{o}", f"karpil_{k}_{i+j}") for j,o in enumerate(opsi[i:i+2])])
                rows += [[(f"✏️ Tulis Sendiri: {nama}", f"karpil_{k}_custom")],[("⬅️ Selesai & Kembali","karakter_buat")]]
                kirim(chat, f"{nama.upper()}\n————————————\nPilih yang proporsional & natural:", rows)
            elif data.startswith("karpil_"):
                _, k, idx = data.split("_", 2)
                OPSI_BARU = {"kelamin":["Wanita","Pria"],"usia":["18–21 th","22–25 th","26–30 th","31–38 th","40+ th"],"kulit":["Kuning Langsat","Sawo Matang","Putih Cerah","Sun Tan","Caramel"],"wajah":["Oval Proporsional","Bulat / Cute","Tirus V-Shape","Heart-Shape","Rahang Tegas Model","Dagu Belah Cleft","Rahang Persegi Maskulin","Dagu Bulat Manis"]}
                if idx != "custom":
                    karakter_state(uid)["pilihan"][k] = OPSI_BARU.get(k, KATEGORI.get(k,("",[]))[1])[int(idx)]
                if k in OPSI_BARU:
                    # tetap di layar wajah: panggil ulang lewat data tiruan
                    data = "kar_wajah"
                    st = karakter_state(uid); p = st["pilihan"]
                    kirim(chat, "👤 WAJAH & DAGU\nPilihan tersimpan. Tekan Selesai & Kembali untuk lanjut.", [[("⬅️ Selesai & Kembali","karakter_buat")],[("👤 Ubah Lagi","kar_wajah")]])
                else:
                    layar_karakter(chat, uid)
            elif data in ("swap_face","swap_bg","swap_outfit","swap_pose"):
                judul = {"swap_face":"😊 Face Swap (Ganti Wajah)","swap_bg":"🖼 Background Swap (Ganti Latar)","swap_outfit":"👗 Outfit & Product Swap (Ganti Busana)","swap_pose":"💃 Swap Position & Pose (Foto / Video)"}[data]
                langkah = {"swap_face":"Kirimkan foto awal: orang yang ingin diganti wajahnya. Rambut, hijab, baju, warna kulit tubuh, dan latar foto ini akan dipertahankan.","swap_bg":"Kirimkan foto orang / subjek utama yang ingin dipindahkan latarnya.","swap_outfit":"Kirimkan foto orang / model utama yang ingin diganti busana/pakaiannya.","swap_pose":"Kirimkan foto karakter utama (wajah, busana, dan background foto ini akan dipertahankan sepenuhnya)."}[data]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,?)", (uid, data, "foto1", "")); c.commit()
                kirim(chat, f"{judul}\n————————————\n🖼 LANGKAH 1/2: FOTO UTAMA / SUMBER\n\n{langkah}\n\nSilakan kirim 1 file Foto (JPG/PNG/WEBP):", [[("📁 Ambil dari Aset Saya","aset")],[("⬅️ Kembali","karakter")]])
            elif data == "saldo":
                kirim(chat, "🙂 PROFIL SAYA\nKredit, riwayat, aset, gudang prompt, dan akun kamu ada di sini.\n\n🌐 Mau login di web pinmedia.biz.id? Tap tombol SAMBUNGKAN KE WEB di bawah untuk dapat kode login.", [[("💰 KREDIT", "profil_kredit"), ("🕐 RIWAYAT", "profil_riwayat")], [("🌐 SAMBUNGKAN KE WEB — KODE LOGIN", "profil_web")], [("📁 ASET SAYA", "profil_aset")], [("🗄 GUDANG PROMPT", "prompt")], [("🪪 CEK ID", "profil_id")], [("⬅️ Menu Utama", "menu")]])
            elif data == "profil_kredit":
                kirim(chat, f"💰 INFORMASI KREDIT ANDA\n————————————\n👤 User ID: {uid}\n⭐ Status: Member\n📦 Paket: Basic • Storage 1 GB\n🪪 Telegram ID: {uid}\n🌐 Web Studio: belum terhubung\n\n💰 TOTAL KREDIT:\n👉 {saldo(uid):,} Kredit\n🪙 Poin: {saldo_poin(uid):,} poin (1 poin = Rp1; tukar ke kredit 1:1 / cair mulai Rp50.000)\n————————————\n💡 Top Up & Paket Langganan tersedia di tombol ⚡ Top Up Kredit dan Langganan.".replace(",", "."), [[("⚡ Top Up & Langganan","topup")],[("🪙 POIN SAYA","poin"),("📜 RIWAYAT KREDIT","profil_mutasi")],[("⬅️ Menu Utama","menu")]])
            elif data == "profil_riwayat":
                c = db(); rows = c.execute("SELECT oid,cbkey,harga,status,prompt FROM orders WHERE uid=? ORDER BY rowid DESC LIMIT 10", (uid,)).fetchall()
                if rows:
                    isi = "\n\n".join(f"{i+1}. {'✅' if r[3]=='succeeded' else '❌' if r[3]=='failed' else '⏳'} {r[1]} | {r[2]:,} Kredit | {'Selesai' if r[3]=='succeeded' else 'Gagal (kredit kembali)' if r[3]=='failed' else 'Menunggu...'}\n🧾 {r[0]}" + (f"\n✍️ Prompt: {r[4]}" if len(r)>4 and r[4] and uid in ADMIN_IDS else "") for i,r in enumerate(rows)).replace(",",".")
                else:
                    isi = "Belum ada riwayat generate."
                kirim(chat, f"🕐 RIWAYAT GENERATE\n————————————\n{isi}", [[("⬅️ Menu Utama","menu")]])
            elif data == "profil_mutasi":
                c = db(); rows = c.execute("SELECT jumlah,ket FROM trx WHERE user=? ORDER BY id DESC LIMIT 10", (uid,)).fetchall()
                if rows:
                    isi = "\n\n".join(f"{i+1}. {'📥' if r[0]>0 else '📤'} {r[0]:+,} Kredit • {r[1]}".replace(",",".") for i,r in enumerate(rows))
                else:
                    isi = "Belum ada mutasi kredit."
                kirim(chat, f"📜 TRANSPARANSI MUTASI KREDIT\nAlur mutasi Kredit, biaya per tugas, & pengembalian Kredit\n————————————\n{isi}\n————————————\n💰 Saldo sekarang: {saldo(uid):,} Kredit".replace(",","."), [[("⬅️ Kembali","profil_kredit")],[("⬅️ Menu Utama","menu")]])
            elif data == "profil_web":
                kirim_kode_web(chat, uid)
            elif data == "profil_id":
                kirim(chat, f"🪪 ID Telegram Anda: {uid}", [[("⬅️ Kembali", "saldo")]])
            elif data == "afiliasi":
                c = db(); saldo(uid)
                bawaan = c.execute("SELECT COUNT(*) FROM users WHERE pengajak=?", (uid,)).fetchone()[0]
                komisi = c.execute("SELECT komisi FROM users WHERE id=?", (uid,)).fetchone()[0]
                kirim(chat, f"🧳 AFILIASI PIN MEDIA AI\n\nAjak temanmu dan dapatkan poin 10% dari nilai top-up mereka!\n\n🔗 Link afiliasimu:\nhttps://t.me/pinmediaai_bot?start=ref_{uid}\n\n👥 Total bawaan: {bawaan} user\n🪙 Saldo poin: {saldo_poin(uid):,} poin\n\nPoin bisa ditukar ke kredit 1:1 atau dicairkan ke rupiah mulai Rp50.000.".replace(",", "."), [[("🪙 Poin Saya", "poin")], [("⬅️ Kembali", "menu")]])
            elif data == "poin":
                layar_poin(chat, uid)
            elif data == "poin_tukar":
                layar_tukar_poin(chat, uid)
            elif data.startswith("poin_tukar_"):
                pilihan = data[len("poin_tukar_"):]
                jumlah = saldo_poin(uid) if pilihan == "semua" else (int(pilihan) if pilihan.isdigit() else 0)
                ref = f"bot-tukar:{uid}:{jumlah}:{int(time.time()) // 30}"
                if jumlah > 0 and dompet.tukar_poin(db(), uid, jumlah, ref):
                    kirim(chat, f"✅ {_rp(jumlah)} poin ditukar jadi {_rp(jumlah)} kredit.\n"
                                f"🪙 Poin: {_rp(saldo_poin(uid))} • 💰 Kredit: {_rp(saldo(uid))}",
                          [[("🪙 Poin Saya", "poin")], [("⬅️ Menu Utama", "menu")]])
                else:
                    kirim(chat, "❌ Poin tidak cukup untuk ditukar.",
                          [[("⬅️ Kembali", "poin")]])
            elif data == "poin_cair":
                layar_cair_poin(chat, uid)
            elif data.startswith("poin_cair_"):
                pilihan = data[len("poin_cair_"):]
                jumlah = saldo_poin(uid) if pilihan == "semua" else (int(pilihan) if pilihan.isdigit() else 0)
                ref = f"bot-cair:{uid}:{jumlah}:{int(time.time()) // 30}"
                cair_id = dompet.ajukan_cair(db(), uid, jumlah, ref) if jumlah else None
                if cair_id:
                    for a in ADMIN_IDS:
                        try: api("sendMessage", {"chat_id": a, "text": f"💸 Pengajuan cair #{cair_id}: user {uid} Rp{_rp(jumlah)}. Putuskan di /admin."})
                        except Exception: pass
                    kirim(chat, f"✅ Pengajuan cair #{cair_id} sebesar Rp{_rp(jumlah)} diterima.\n"
                                "Poin ditahan selama diperiksa admin; bila ditolak poin kembali utuh.",
                          [[("📜 Riwayat Poin", "poin_riwayat")], [("⬅️ Menu Utama", "menu")]])
                else:
                    kirim(chat, f"❌ Pencairan minimal Rp{_rp(dompet.CAIR_MINIMAL)} dan saldo poin harus cukup.",
                          [[("⬅️ Kembali", "poin")]])
            elif data == "poin_riwayat":
                layar_riwayat_poin(chat, uid)
            elif data == "admin":
                layar_admin(chat, uid)
            elif data.startswith("admin_") and uid not in ADMIN_IDS:
                kirim(chat, "Panel admin hanya untuk admin PIN MEDIA.",
                      [[("⬅️ Menu Utama", "menu")]])
            elif data == "admin_saldo":
                r = dompet.ringkasan_admin(db())
                isi = "\n".join(f"👤 {x['user']} — 💰 {_rp(x['kredit'])} kredit • 🪙 {_rp(x['poin'])} poin"
                                for x in r["saldo_teratas"]) or "Belum ada user."
                kirim(chat, f"💰 SALDO TERATAS\nTotal kredit beredar {_rp(r['total_kredit'])}, poin {_rp(r['total_poin'])}\n————————————\n{isi}",
                      [[("⬅️ Admin", "admin")]])
            elif data == "admin_order":
                r = dompet.ringkasan_admin(db())
                isi = "\n".join(f"{'✅' if x['status']=='succeeded' else '❌' if x['status']=='failed' else '⏳'} {x['model']} • {_rp(x['harga'])} kredit • {x['status']} • user {x['user']} ({x['source']})"
                                for x in r["order_terbaru"]) or "Belum ada order."
                kirim(chat, f"🧾 ORDER TERBARU\nPer status: {r['order_per_status']}\n————————————\n{isi}",
                      [[("⬅️ Admin", "admin")]])
            elif data == "admin_cair":
                daftar = dompet.daftar_pencairan(db(), "menunggu", 10)
                if not daftar:
                    kirim(chat, "💸 Tidak ada pencairan menunggu.", [[("⬅️ Admin", "admin")]])
                else:
                    tombol = []
                    for x in daftar:
                        tombol.append([(f"✅ Bayar #{x['id']} Rp{_rp(x['jumlah'])} (user {x['user']})", f"admin_cair_ok_{x['id']}"),
                                       (f"❌ Tolak #{x['id']}", f"admin_cair_no_{x['id']}")])
                    tombol.append([("⬅️ Admin", "admin")])
                    kirim(chat, "💸 PENCAIRAN MENUNGGU\nBayar dulu ke user di luar bot, lalu tekan Bayar. Tolak = poin kembali ke user.", tombol)
            elif data.startswith("admin_cair_ok_") or data.startswith("admin_cair_no_"):
                dibayar = data.startswith("admin_cair_ok_")
                cair_id = int(data.rsplit("_", 1)[1])
                info = dompet.ambil_pencairan(db(), cair_id)
                if info and dompet.putuskan_cair(db(), cair_id, dibayar):
                    if info["user"] and info["user"] > 0:
                        try: api("sendMessage", {"chat_id": info["user"], "text": f"💸 Pencairan #{cair_id} Rp{_rp(info['jumlah'])} {'sudah dibayar ✅' if dibayar else 'ditolak, poin kembali utuh.'}"})
                        except Exception: pass
                    kirim(chat, f"✅ Pencairan #{cair_id} Rp{_rp(info['jumlah'])} ditandai {'dibayar' if dibayar else 'ditolak (poin kembali)'}.",
                          [[("💸 Pencairan Menunggu", "admin_cair")], [("⬅️ Admin", "admin")]])
                else:
                    kirim(chat, "Pencairan itu sudah diputuskan / tidak ditemukan.",
                          [[("⬅️ Admin", "admin")]])
            elif data == "admin_harga":
                tertahan = katalog.daftar_tertahan()
                if not tertahan:
                    kirim(chat, "🏷 Tidak ada perubahan harga besar yang ditahan. Katalog mengikuti Muller + margin.",
                          [[("⬅️ Admin", "admin")]])
                else:
                    isi = "\n".join(f"• {k} ({v['model']}): biaya {_rp(v['biaya_lama'])} → {_rp(v['biaya_baru'])}, jual {_rp(v['jual_lama'])} → {_rp(v['jual_baru'])}"
                                    for k, v in tertahan.items())
                    kirim(chat, f"🏷 HARGA TERTAHAN (>20%)\nHarga jual lama masih dipakai:\n{isi}",
                          [[("✅ Setujui Semua", "admin_harga_setujui")], [("⬅️ Admin", "admin")]])
            elif data == "admin_harga_setujui":
                diterapkan = katalog.setujui_tertahan()
                kirim(chat, f"✅ {len(diterapkan)} perubahan harga diterapkan ke katalog web & bot.",
                      [[("⬅️ Admin", "admin")]])
            elif data in MODELS:
                model, jenis, harga, durasi = MODELS[data]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,NULL)", (uid, data, "foto" if data in MC_KEYS else "prompt")); c.commit()
                if data in MC_KEYS:
                    batas = "15 detik / 10 MB" if data == "m_wanmotion" else "30 detik / 20 MB"
                    kirim(chat, f"✅ 🔥 MOTION CONTROL\n━━━━━━━━━━━━━━\n🖼 Langkah 1: Kirim GAMBAR Referensi\nSilakan kirimkan foto karakter yang ingin digerakkan.\n\n💡 Tips: tubuh terlihat jelas & terang (maks 10 MB), video referensi maks {batas}, satu adegan tanpa potongan (hasil berhenti di pergantian adegan).\n\nBiaya: {harga:,} kredit • Saldo: {saldo(uid):,} kredit".replace(",","."), [[("⬅️ Kembali","video_eko"),("🔄 Ulang",data),("⬅️ Menu Utama","menu")]])
                else:
                    kirim(chat, f"✅ KONFIRMASI GENERATE\n━━━━━━━━━━━━━━\nModel: {model}\nJenis: {jenis}" + (f" • Durasi {durasi} detik" if durasi else "") + f"\n💰 Biaya: {harga:,} kredit\n👛 Saldo sekarang: {saldo(uid):,} kredit\n👛 Saldo sesudah: {saldo(uid)-harga:,} kredit\n\nKredit baru dipotong setelah kamu kirim prompt. Gagal render = kredit kembali otomatis.".replace(",","."),
                      [[(f"🚀 LANJUTKAN · {harga:,} Kredit".replace(",","."), "gen_"+data)],[("⬅️ Batal","menu")]])
            elif data.startswith("gen_") and data[4:] in MODELS:
                key = data[4:]; model, jenis, harga, durasi = MODELS[key]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,NULL)", (uid, key, "prompt")); c.commit()
                kirim(chat, f"✍️ Kirim prompt {jenis} kamu sekarang (Bahasa Indonesia/Inggris bebas).\nBiaya: {harga:,} kredit • Saldo: {saldo(uid):,} kredit".replace(",","."), [[("🗒 Bantu Buat Prompt","prompt")],[("⬅️ Batal","menu")]])
            elif data == "buat_lagi":
                if uid in TERAKHIR:
                    k, p = TERAKHIR[uid]; generate(chat, uid, k, p)
                else:
                    kirim(chat, "Belum ada generate sebelumnya.", [[("⬅️ Menu Utama","menu")]])
            elif data == "ubah_prompt":
                if uid in TERAKHIR:
                    k, p = TERAKHIR[uid]
                    c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                    c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,NULL)", (uid, k, "prompt")); c.commit()
                    kirim(chat, f"✏️ Prompt sebelumnya:\n{p}\n\nKirim prompt barunya sekarang.", [[("⬅️ Batal","menu")]])
            elif data == "panduan":
                kirim(chat, "🌱 BARU DI SINI? MULAI 30 DETIK\n\n1️⃣ Top up mulai Rp5.000 (dapat 5.000 kredit)\n2️⃣ Coba model termurah: gambar 190 kredit / video 400 kredit\n3️⃣ Contoh prompt siap pakai:\n• \"Cewek hijab tersenyum di kafe sore hari, cahaya golden hour, sinematik\"\n• \"Produk skincare di meja marmer, tetesan air, iklan premium\"\n\nGagal render? Kredit kembali otomatis.", [[("🖼 Coba Gambar 190 Kredit","g_nb3v17")],[("🎞 Coba Video 400 Kredit","m_muse")],[("⚡ Top Up Dulu","topup")],[("⬅️ Menu Utama","menu")]])
            elif data in ("booster", "api", "m_muse", "m_omni", "m_omni15", "m_motion", "m_lipsync", "m_wan", "m_seedmini", "m_kling25", "m_kling3", "m_kling3t", "m_seed25", "m_kling4", "g_nb3v7", "g_gpt26", "g_nb21", "g_sd55", "g_nb3", "g_sd50p", "g_nbp", "faceless_topik", "motion_buat", "booster_kirim", "karakter_buat", "karakter_face", "karakter_bg", "karakter_outfit", "karakter_pose", "profil_aset", "srv1", "srv2", "srv3", "srv4", "srv5", "srv6", "srv7", "srv8", "srv9", "srv10", "srvhal", "srvnext"):
                kirim(chat, "Fitur ini sedang disiapkan dan aktif setelah kunci API generator tersambung. Saldo & harga sudah bisa dicek di menu.", [[("⬅️ Kembali", "menu")]])
            elif data == "partner":
                if AFFILIATE_URL:
                    kirim(chat, "🤝 Partner generate AI kami — video mulai Rp400/generate. Daftar lewat link resmi partner:", [[("🚀 Buka Partner", "partner_url")], [("⬅️ Kembali", "menu")]])
                else:
                    kirim(chat, "🤝 Partner generate sedang disiapkan.", [[("⬅️ Kembali", "menu")]])
            elif data == "bantuan":
                kirim(chat, "Cara pakai: top up kredit → pilih Buat Video/Gambar AI → kirim prompt → hasil dikirim ke chat ini.", [[("⬅️ Kembali", "menu")]])
            elif msg.get("photo") or msg.get("video"):
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                grow = c.execute("SELECT cbkey,tahap,foto FROM gen_sesi WHERE id=?", (uid,)).fetchone()
                if grow and grow[0] in MC_KEYS and grow[1] == "foto" and msg.get("photo"):
                    fid = msg["photo"][-1]["file_id"]
                    c.execute("UPDATE gen_sesi SET tahap='video', foto=? WHERE id=?", (fid, uid)); c.commit()
                    kirim(chat, "✅ Foto diterima.\n\n🎞 Langkah 2: Kirim VIDEO Referensi\nKirim video gerakan yang ingin ditiru (satu adegan, tanpa potongan).", [[("⬅️ Batal","menu")]])
                elif grow and grow[0] in MC_KEYS and grow[1] == "video" and msg.get("video"):
                    vid = msg["video"]["file_id"]; cbkey, foto = grow[0], grow[2]
                    c.execute("DELETE FROM gen_sesi WHERE id=?", (uid,)); c.commit()
                    generate_mc(chat, uid, cbkey, foto, vid)
                elif grow and grow[0].startswith("f_") and grow[1] == "media":
                    fid = msg["photo"][-1]["file_id"] if msg.get("photo") else msg["video"]["file_id"]
                    kind = "foto" if msg.get("photo") else "video"
                    if grow[0] == "f_sharpen":
                        c.execute("DELETE FROM gen_sesi WHERE id=?", (uid,)); c.commit()
                        generate_ref(chat, uid, "f_sharpen", "upscale to sharp HD, keep original content", [(fid, kind)])
                    else:
                        c.execute("UPDATE gen_sesi SET tahap='prompt', foto=? WHERE id=?", (fid+"|"+kind, uid)); c.commit()
                        kirim(chat, "✅ File diterima.\n\n✍️ Sekarang tulis prompt-nya (mau jadi seperti apa).", [[("❌ Batal","menu")]])
                elif grow and grow[0].startswith("intake_"):
                    c.execute("DELETE FROM gen_sesi WHERE id=?", (uid,)); c.commit()
                    kirim(chat, "✅ File diterima & masuk daftar tunggu. Fitur ini segera hadir — kredit tidak dipotong.", [[("⬅️ Menu Utama","menu")]])
                else:
                    kirim(chat, "Foto/video diterima. Pilih dulu modelnya di menu Buat Video AI ya.", [[("🎞 Buat Video AI","video")],[("⬅️ Menu Utama","menu")]])
            elif teks and not teks.startswith("/"):
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT)")
                grow = c.execute("SELECT cbkey,tahap,foto FROM gen_sesi WHERE id=?", (uid,)).fetchone()
                if grow:
                    c.execute("DELETE FROM gen_sesi WHERE id=?", (uid,)); c.commit()
                    if grow[0] == "download":
                        unduh_video(chat, uid, teks.strip())
                    elif grow[0].startswith("f_"):
                        files = []
                        if grow[2]:
                            fid, kind = grow[2].split("|"); files = [(fid, kind)]
                        generate_ref(chat, uid, grow[0], teks.strip(), files)
                    elif grow[0].startswith("intake_"):
                        kirim(chat, "✅ Diterima & masuk daftar tunggu. Fitur ini segera hadir — kredit tidak dipotong. Kami kabari saat aktif!", [[("⬅️ Menu Utama","menu")]])
                    elif grow[0] == "storyboard":
                        tema = teks.strip()
                        adegan = "\n".join(f"{i+1}. {s}" for i,s in enumerate([f"HOOK (0–2s): close-up mengejutkan — {tema}", "MASALAH (2–5s): tunjukkan kesulitan sebelum solusi", "SOLUSI (5–9s): produk/aksi utama tampil jelas", "BUKTI (9–13s): hasil nyata, sebelum vs sesudah", "AJAKAN (13–16s): senyum ke kamera, teks CTA besar", "PENUTUP (16–18s): logo + link, loop ke hook"]))
                        kirim(chat, f"🎬 STORYBOARD: {tema}\n\n{adegan}\n\nGenerate tiap adegan di Buat Video AI, gabungkan di editor favoritmu.", [[("🎞 Buat Video AI","video")],[("🎬 Storyboard Lagi","storyboard")]])
                    elif grow[0] in ("faceless","motion"):
                        kirim(chat, "✅ Tema diterima! Naskah sedang disiapkan, fitur generate-nya menyusul.", [[("⬅️ Menu Utama","menu")]])
                    else:
                        generate(chat, uid, grow[0], teks)
                    continue
                c.execute("CREATE TABLE IF NOT EXISTS sesi(id INTEGER PRIMARY KEY, gaya TEXT)")
                row = c.execute("SELECT gaya FROM sesi WHERE id=?", (uid,)).fetchone()
                if row:
                    gaya = row[0]; c.execute("DELETE FROM sesi WHERE id=?", (uid,)); c.commit()
                    pola = {"Jualan Produk": "Product showcase video: {ide}. Slow cinematic push-in, bright studio lighting, product rotating gently, clean background, ultra detailed, vertical 9:16, 10 seconds.", "Outfit Try-On": "Outfit try-on video: {ide}. Model smiles at camera, gentle spin to show the outfit, natural daylight, cozy room background, vertical 9:16, 10 seconds.", "Ucapan & Greeting": "Warm greeting video: {ide}. Friendly smile, soft golden light, festive bokeh background, gentle camera movement, vertical 9:16, 10 seconds.", "Drama Pendek": "Short drama scene: {ide}. Emotional close-up, cinematic lighting, realistic expressions, shallow depth of field, vertical 9:16, 10 seconds.", "Bebas": "Cinematic video: {ide}. Smooth camera movement, natural lighting, ultra detailed, vertical 9:16, 10 seconds."}
                    hasil = pola.get(gaya, pola["Bebas"]).format(ide=teks)
                    kirim(chat, f"✅ Prompt siap pakai ({gaya}):\n\n{hasil}\n\n🚫 Negative prompt:\nblurry, distorted face, extra fingers, watermark, low quality, shaky camera\n\nSalin prompt ini ke menu Buat Video AI, atau tekan tombol di bawah.", [[("🎬 Buat Video AI", "video")], [("📝 Buat Prompt Lagi", "prompt")]])
                else:
                    menu_utama(chat, uid)
            elif teks.startswith("/tambah") and uid in ADMIN_IDS:
                try:
                    _, target, jumlah = teks.split()
                    hasil = dompet.catat_topup(db(), int(target), int(jumlah),
                                               "manual:" + _uuid.uuid4().hex,
                                               "topup manual admin")
                    ekstra = f" Pengajak dapat {hasil['poin_referral']:,} poin referral." if hasil and hasil["poin_referral"] else ""
                    kirim(chat, f"✅ {int(jumlah):,} kredit ditambahkan ke user {target}.{ekstra}")
                except Exception:
                    kirim(chat, "Format: /tambah <user_id> <jumlah>")


# ===== HTTP gabungan Altare: landing + health + webhook Duitku (placeholder) =====
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# ================= WEB STUDIO TAHAP 1 (terhubung Muller, saldo sama dgn bot) =================
# Login: kode sekali pakai dari bot (Profil > Sambungkan ke Web / perintah /web),
# berlaku 10 menit, disimpan sebagai hash. Sesi web: token acak, hash di DB,
# cookie HttpOnly. Kunci Muller hanya di server (.env), tidak pernah ke browser.
import hashlib as _hashlib, secrets as _secrets, base64 as _b64, hmac as _hmac, re as _re
WEB_MODELS = {  # whitelist tahap 1: model murah teks->gambar/video saja
    "g_nb3v17": "Gambar AI Ekonomis",
    "g_nb3v7": "Gambar AI Standar",
    "m_muse": "Video AI Hemat 10 detik",
    "m_omni": "Video AI Omni Flash 10 detik",
}
WEB_ASPECTS = {"9:16", "16:9", "1:1"}
_RATE = {}
_RATE_LOCK = threading.Lock()
def _hash_rahasia(s):
    return _hashlib.sha256(("pinmedia-web-v1:" + s).encode()).hexdigest()
def _rate_ok(kunci, batas, jendela):
    kini = time.time()
    with _RATE_LOCK:
        lst = [t for t in _RATE.get(kunci, []) if kini - t < jendela]
        if len(lst) >= batas:
            _RATE[kunci] = lst; return False
        lst.append(kini); _RATE[kunci] = lst; return True
def _web_db(c):
    c.execute("CREATE TABLE IF NOT EXISTS web_codes(code_hash TEXT PRIMARY KEY, uid INTEGER, expires INTEGER, used INTEGER DEFAULT 0)")
    c.execute("CREATE TABLE IF NOT EXISTS web_sessions(token_hash TEXT PRIMARY KEY, uid INTEGER, expires INTEGER, created INTEGER)")
    # Akun daftar langsung di web: email+password. uid menunjuk baris users
    # yang sama (saldo sama); uid web negatif agar tidak bentrok ID Telegram.
    c.execute("CREATE TABLE IF NOT EXISTS web_accounts(id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, pw_hash TEXT NOT NULL, uid INTEGER UNIQUE NOT NULL, created INTEGER, last_login INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS web_oauth_states(state_hash TEXT PRIMARY KEY, nonce_hash TEXT, expires INTEGER, used INTEGER DEFAULT 0)")
    for kol, tipe in (("google_sub", "TEXT"), ("nama", "TEXT")):
        try: c.execute(f"ALTER TABLE web_accounts ADD COLUMN {kol} {tipe}")
        except Exception: pass
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_web_accounts_google_sub ON web_accounts(google_sub) WHERE google_sub IS NOT NULL")
    c.execute("CREATE TABLE IF NOT EXISTS orders(oid TEXT PRIMARY KEY, uid INTEGER, chat INTEGER, cbkey TEXT, harga INTEGER, status TEXT)")
    for kol, tipe in (("prompt", "TEXT"), ("source", "TEXT"), ("url", "TEXT"), ("idem", "TEXT")):
        try: c.execute(f"ALTER TABLE orders ADD COLUMN {kol} {tipe}")
        except Exception: pass
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_orders_idem ON orders(uid, idem) WHERE idem IS NOT NULL")
    return c
def buat_kode_web(uid):
    saldo(uid)
    c = _web_db(db()); kini = int(time.time())
    # Bersihkan kode kedaluwarsa; kode lama yang masih berlaku TIDAK dimatikan
    # (dulu tiap minta kode baru, kode sebelumnya langsung tidak bisa dipakai).
    c.execute("DELETE FROM web_codes WHERE expires<?", (kini,))
    # Maksimal 3 kode aktif per user agar tidak menumpuk.
    aktif = [r[0] for r in c.execute("SELECT code_hash FROM web_codes WHERE uid=? AND used=0 ORDER BY expires DESC", (uid,)).fetchall()]
    for h in aktif[2:]:
        c.execute("DELETE FROM web_codes WHERE code_hash=?", (h,))
    for _ in range(20):  # ulangi bila kode bentrok dengan user lain
        kode = "".join(_secrets.choice("0123456789") for _ in range(6))
        try:
            c.execute("INSERT INTO web_codes VALUES(?,?,?,0)", (_hash_rahasia(kode), uid, kini + 1800))
            break
        except Exception:
            continue
    c.commit()
    return kode
def kirim_kode_web(chat, uid):
    kode = buat_kode_web(uid)
    kirim(chat, "🌐 SAMBUNGKAN KE WEB\n\n1. Buka pinmedia.biz.id\n2. Scroll ke panel Studio Web\n3. Masukkan kode ini di kolom \"Kode 6 angka\", lalu tap \"Masuk dengan Kode Bot\":\n\n🔑 " + kode + "\n\nKode berlaku 30 menit, sekali pakai. Jangan berikan ke siapa pun — kode ini membuka saldo kreditmu di web. Saldo web = saldo bot ini, sama persis.", [[("🌐 Buka pinmedia.biz.id", "https://pinmedia.biz.id/#studio-web")], [("⬅️ Menu Utama", "menu")]])
def _tukar_kode_web(kode):
    """Return (token, uid) atau (None, pesan_error)."""
    kode = "".join(ch for ch in str(kode or "") if ch.isdigit())
    if len(kode) != 6:
        return None, "Kode harus 6 angka. Cek lagi kode dari bot (/web)."
    c = _web_db(db()); kini = int(time.time())
    row = c.execute("SELECT uid, expires, used FROM web_codes WHERE code_hash=?", (_hash_rahasia(kode),)).fetchone()
    if not row:
        return None, "Kode tidak ditemukan. Minta kode baru di bot: ketik /web."
    if row[2]:
        return None, "Kode sudah pernah dipakai. Minta kode baru di bot: ketik /web."
    if row[1] < kini:
        return None, "Kode sudah kedaluwarsa (30 menit). Minta kode baru di bot: ketik /web."
    cur = c.execute("UPDATE web_codes SET used=1 WHERE code_hash=? AND used=0", (_hash_rahasia(kode),))
    if cur.rowcount != 1:
        c.commit(); return None, "Kode sudah pernah dipakai. Minta kode baru di bot: ketik /web."
    token = _buat_sesi_web(c, row[0])
    c.commit()
    return token, row[0]
def _buat_sesi_web(c, uid):
    token = _secrets.token_urlsafe(32)
    kini = int(time.time())
    c.execute("INSERT INTO web_sessions VALUES(?,?,?,?)", (_hash_rahasia(token), uid, kini + 7 * 86400, kini))
    return token
# --- Daftar & masuk langsung di web (email + password, tanpa OTP email) ---
_PW_ITER = 600000
def _normal_email(email):
    email = str(email or "").strip().lower()
    if len(email) > 254 or not _re.fullmatch(r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-z0-9-]+(\.[a-z0-9-]+)+", email):
        return None
    return email
def _hash_password(pw):
    salt = _secrets.token_bytes(16)
    dk = _hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, _PW_ITER)
    return "pbkdf2_sha256$%d$%s$%s" % (_PW_ITER, _b64.b64encode(salt).decode(), _b64.b64encode(dk).decode())
def _cek_password(pw, tersimpan):
    try:
        algo, iters, salt_b64, dk_b64 = str(tersimpan).split("$")
        if algo != "pbkdf2_sha256": return False
        dk = _hashlib.pbkdf2_hmac("sha256", pw.encode(), _b64.b64decode(salt_b64), int(iters))
        return _hmac.compare_digest(dk, _b64.b64decode(dk_b64))
    except Exception:
        return False
_DUMMY_PW_HASH = None
def _dummy_cek_password(pw):
    # Samakan waktu respons untuk email tak terdaftar (anti tebak email).
    global _DUMMY_PW_HASH
    if _DUMMY_PW_HASH is None: _DUMMY_PW_HASH = _hash_password(_secrets.token_urlsafe(24))
    _cek_password(pw, _DUMMY_PW_HASH)
def _password_valid(pw):
    return isinstance(pw, str) and 8 <= len(pw) <= 128 and any(ch.isalpha() for ch in pw) and any(ch.isdigit() for ch in pw)
def daftar_web(email, pw):
    """Return (http_code, dict, token|None). Saldo awal 0 di tabel users sama."""
    email = _normal_email(email)
    if not email:
        return 400, {"error": "Format email tidak valid."}, None
    if not _password_valid(pw):
        return 400, {"error": "Password minimal 8 karakter, ada huruf dan angka."}, None
    pw_hash = _hash_password(pw)
    c = _web_db(db())
    try:
        c.execute("BEGIN IMMEDIATE")
        if c.execute("SELECT 1 FROM web_accounts WHERE email=?", (email,)).fetchone():
            c.rollback()
            return 409, {"error": "Email sudah terdaftar. Silakan masuk."}, None
        uid = (c.execute("SELECT MIN(id) FROM users WHERE id<0").fetchone()[0] or 0) - 1
        c.execute("INSERT INTO users(id,kredit) VALUES(?,0)", (uid,))
        kini = int(time.time())
        c.execute("INSERT INTO web_accounts(email,pw_hash,uid,created,last_login) VALUES(?,?,?,?,?)",
                  (email, pw_hash, uid, kini, kini))
        token = _buat_sesi_web(c, uid)
        c.commit()
    except Exception:
        try: c.rollback()
        except Exception: pass
        return 500, {"error": "Pendaftaran gagal, coba lagi."}, None
    return 201, {"uid": uid, "email": email, "saldo": 0}, token
def masuk_web(email, pw):
    email = _normal_email(email)
    if not email or not isinstance(pw, str) or not (1 <= len(pw) <= 128):
        return 401, {"error": "Email atau password salah."}, None
    c = _web_db(db())
    row = c.execute("SELECT pw_hash, uid FROM web_accounts WHERE email=?", (email,)).fetchone()
    if not row:
        _dummy_cek_password(pw)
        return 401, {"error": "Email atau password salah."}, None
    if not _cek_password(pw, row[0]):
        return 401, {"error": "Email atau password salah."}, None
    uid = row[1]
    token = _buat_sesi_web(c, uid)
    c.execute("UPDATE web_accounts SET last_login=? WHERE email=?", (int(time.time()), email))
    c.commit()
    return 200, {"uid": uid, "email": email, "saldo": saldo(uid)}, token

# --- Masuk dengan Google (OAuth 2.0 web, scope openid email profile) ---
def google_aktif():
    return bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET)
def _buat_state_google():
    state = _secrets.token_urlsafe(32); nonce = _secrets.token_urlsafe(24)
    c = _web_db(db()); kini = int(time.time())
    c.execute("DELETE FROM web_oauth_states WHERE expires<?", (kini,))
    c.execute("INSERT INTO web_oauth_states VALUES(?,?,?,0)", (_hash_rahasia(state), _hash_rahasia(nonce), kini + 600))
    c.commit()
    return state, nonce
def _pakai_state_google(state):
    """Return nonce_hash bila state sah & belum dipakai (sekali pakai)."""
    if not state: return None
    c = _web_db(db()); kini = int(time.time())
    row = c.execute("SELECT nonce_hash, expires, used FROM web_oauth_states WHERE state_hash=?", (_hash_rahasia(state),)).fetchone()
    if not row or row[2] or row[1] < kini: return None
    cur = c.execute("UPDATE web_oauth_states SET used=1 WHERE state_hash=? AND used=0", (_hash_rahasia(state),))
    c.commit()
    return row[0] if cur.rowcount == 1 else None
def _tukar_code_google(code):
    """Tukar authorization code -> claims id_token terverifikasi Google.
    Verifikasi via endpoint tokeninfo resmi Google (aud/iss/exp dicek di sini).
    Return dict claims atau None. Secret hanya dipakai server->Google."""
    try:
        r = SESI.post("https://oauth2.googleapis.com/token", timeout=20, data={
            "code": code, "client_id": GOOGLE_CLIENT_ID,
            "client_secret": GOOGLE_CLIENT_SECRET,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code"})
        if r.status_code != 200: return None
        id_token = r.json().get("id_token") or ""
        if not id_token: return None
        v = SESI.get("https://oauth2.googleapis.com/tokeninfo",
                     params={"id_token": id_token}, timeout=20)
        if v.status_code != 200: return None
        claims = v.json()
    except Exception:
        return None
    if claims.get("aud") != GOOGLE_CLIENT_ID: return None
    if claims.get("iss") not in ("accounts.google.com", "https://accounts.google.com"): return None
    try:
        if int(claims.get("exp") or 0) < int(time.time()): return None
    except Exception:
        return None
    return claims
def masuk_google(claims, nonce_hash=None):
    """Return (http_code, dict, token|None) dari claims Google terverifikasi.
    Akun baru: uid negatif, saldo 0, tabel users sama. Email yang sudah
    terdaftar pakai password TIDAK ditautkan otomatis (anti pre-hijack):
    pemiliknya masuk pakai email dulu."""
    if nonce_hash and _hash_rahasia(str(claims.get("nonce") or "")) != nonce_hash:
        return 401, {"error": "Sesi login Google tidak valid. Coba lagi."}, None
    sub = str(claims.get("sub") or "").strip()
    email = _normal_email(claims.get("email"))
    terverifikasi = claims.get("email_verified") in (True, "true")
    if not sub or not email or not terverifikasi:
        return 401, {"error": "Email Google belum terverifikasi."}, None
    nama = str(claims.get("name") or "")[:120]
    c = _web_db(db()); kini = int(time.time())
    try:
        c.execute("BEGIN IMMEDIATE")
        row = c.execute("SELECT uid FROM web_accounts WHERE google_sub=?", (sub,)).fetchone()
        if row:
            uid = row[0]
            c.execute("UPDATE web_accounts SET last_login=?, nama=? WHERE google_sub=?", (kini, nama, sub))
        else:
            ada = c.execute("SELECT google_sub FROM web_accounts WHERE email=?", (email,)).fetchone()
            if ada:
                c.rollback()
                return 409, {"error": "Email ini sudah terdaftar pakai password. Masuk pakai email + password dulu."}, None
            uid = (c.execute("SELECT MIN(id) FROM users WHERE id<0").fetchone()[0] or 0) - 1
            c.execute("INSERT INTO users(id,kredit) VALUES(?,0)", (uid,))
            # pw_hash sentinel "!google": tidak pernah cocok password mana pun.
            c.execute("INSERT INTO web_accounts(email,pw_hash,uid,created,last_login,google_sub,nama) VALUES(?,?,?,?,?,?,?)",
                      (email, "!google", uid, kini, kini, sub, nama))
        token = _buat_sesi_web(c, uid)
        c.commit()
    except Exception:
        try: c.rollback()
        except Exception: pass
        return 500, {"error": "Login Google gagal, coba lagi."}, None
    return 200, {"uid": uid, "email": email, "saldo": saldo(uid)}, token
def _uid_dari_sesi(token):
    if not token: return None
    c = _web_db(db())
    row = c.execute("SELECT uid, expires FROM web_sessions WHERE token_hash=?", (_hash_rahasia(token),)).fetchone()
    if not row or row[1] < int(time.time()): return None
    return row[0]
def _potong_atomik(uid, harga, ket):
    return dompet.potong_kredit(db(), uid, harga, ket)
def _refund_order_web(oid, uid, harga, model):
    return dompet.refund_order(db(), oid, "gagal")
def _selesai_order_web(oid, url):
    dompet.selesai_order(db(), oid, url)
def _cek_order_web(uid, oid):
    o = dompet.ambil_order(db(), oid)
    if not o or o["uid"] != uid: return None
    status, url = o["status"], o.get("url")
    if status in ("dibuat", "processing") and o.get("muller_oid"):
        try:
            st = mcp("cek_order", {"id": str(o["muller_oid"])})
            sm = str(st.get("status", "")).lower()
            if sm in ("selesai", "done", "completed", "success", "berhasil", "succeeded"):
                url = st.get("url") or st.get("result_url") or st.get("hasil") or st.get("file_url") or (st.get("output") or {}).get("url", "")
                if url and str(url).startswith("https://"):
                    _selesai_order_web(oid, url); status = "succeeded"
            elif sm in ("gagal", "failed", "error"):
                if dompet.refund_order(db(), oid, "gagal"): status = "failed"
        except Exception:
            pass
    if status in ("dibuat", "processing") and dompet.order_kedaluwarsa(o):
        if dompet.refund_order(db(), oid, "timeout"): status = "failed"
    return {"order_id": oid, "model": o["cbkey"], "harga": o["harga"], "status": status,
            "url": url if status == "succeeded" else None,
            "saldo": saldo(uid), "poin": saldo_poin(uid)}
def _pantau_order_web(uid, oid, cbkey, harga):
    for _ in range(240):
        time.sleep(15)
        hasil = _cek_order_web(uid, oid)
        if not hasil or hasil["status"] not in ("dibuat", "processing"):
            return
    # Batas pantau habis: refund tepat sekali (timeout).
    dompet.refund_order(db(), oid, "timeout")
def web_generate(uid, cbkey, prompt, aspect, idem):
    """Return (http_code, dict). Harga & model ditentukan server."""
    if cbkey not in WEB_MODELS:
        return 400, {"error": "Model tidak tersedia di web tahap 1."}
    prompt = " ".join(str(prompt or "").split())
    if not (3 <= len(prompt) <= 1000):
        return 400, {"error": "Prompt harus 3-1000 karakter."}
    if aspect not in WEB_ASPECTS:
        return 400, {"error": "Rasio tidak valid."}
    if not MULLER_KEY:
        return 503, {"error": "Server generate belum tersambung. Kredit tidak dipotong."}
    c = _web_db(db())
    if idem:
        lama = c.execute("SELECT oid FROM orders WHERE uid=? AND idem=?", (uid, idem)).fetchone()
        if lama:
            return 200, _cek_order_web(uid, lama[0])
    jalan = c.execute("SELECT COUNT(*) FROM orders WHERE uid=? AND status IN ('dibuat','processing') AND source='web'", (uid,)).fetchone()[0]
    if jalan >= 2:
        return 429, {"error": "Masih ada 2 generate berjalan. Tunggu selesai dulu."}
    if not _rate_ok(f"gen:{uid}", 5, 3600):
        return 429, {"error": "Batas 5 generate per jam di web tahap 1. Coba lagi nanti / lewat bot."}
    model, jenis, harga, durasi = MODELS[cbkey]
    try:
        stok = mcp("cek_saldo", {}).get("balance", 0)
    except Exception:
        return 503, {"error": "Server generate tidak terjangkau. Kredit tidak dipotong."}
    if stok < harga:
        for a in ADMIN_IDS:
            try: api("sendMessage", {"chat_id": a, "text": f"⚠️ Stok Muller menipis: {stok} kredit. Segera top-up stok."})
            except Exception: pass
        return 503, {"error": "Stok generate sedang menipis/antre. Kredit tidak dipotong, coba lagi nanti."}
    # Order dibuat + kredit dipotong atomik SEBELUM Muller dimulai.
    oid, status = dompet.buat_order(db(), uid, uid, cbkey, jenis, harga,
                                    prompt, "web", idem or ("web:" + _uuid.uuid4().hex))
    if status == "sudah_ada":
        return 200, _cek_order_web(uid, oid)
    if status != "baru":
        return 402, {"error": f"Saldo {saldo(uid):,} kredit; butuh {harga:,} kredit. Top up lewat bot ya.".replace(",", "."), "saldo": saldo(uid)}
    try:
        if jenis == "video":
            r = mcp("buat_video", {"model": model, "prompt": prompt, "duration": durasi, "aspect_ratio": aspect, "setuju_biaya": True})
        else:
            r = mcp("buat_gambar", {"model": model, "prompt": prompt, "aspect_ratio": aspect, "setuju_biaya": True})
        moid = r.get("id") or r.get("order_id") or r.get("orderId")
        if not moid:
            raise RuntimeError("order tanpa id")
    except Exception:
        dompet.refund_order(db(), oid, "gagal mulai")
        return 502, {"error": "Generate gagal dimulai, kredit sudah dikembalikan.", "saldo": saldo(uid)}
    dompet.tandai_processing(db(), oid, moid)
    threading.Thread(target=_pantau_order_web, args=(uid, oid, cbkey, harga), daemon=True).start()
    return 202, {"order_id": oid, "status": "processing", "harga": harga, "saldo": saldo(uid)}

ADMIN_EMAILS = {e.strip().lower() for e in os.environ.get("ADMIN_EMAILS", "").split(",") if e.strip()}
def _email_web(uid):
    row = _web_db(db()).execute("SELECT email FROM web_accounts WHERE uid=?", (uid,)).fetchone()
    return row[0] if row else None
def _is_admin_web(uid):
    if uid in ADMIN_IDS:
        return True
    email = _email_web(uid)
    return bool(email and email.lower() in ADMIN_EMAILS)
def _data_poin_web(uid):
    c = db()
    return {"saldo": saldo(uid), "poin": saldo_poin(uid),
            "cair_minimal": dompet.CAIR_MINIMAL,
            "qris_aktif": pembayaran.aktif(),
            "riwayat_poin": dompet.riwayat_poin(c, uid, 10),
            "pencairan": dompet.pencairan_user(c, uid, 5)}
def _data_admin_web():
    r = dompet.ringkasan_admin(db())
    r["pencairan_menunggu"] = dompet.daftar_pencairan(db(), "menunggu", 20)
    r["harga_tertahan"] = katalog.daftar_tertahan()
    r["qris_aktif"] = pembayaran.aktif()
    return r


WEB_PANEL = """
<section id="studio-web" style="max-width:980px;margin:48px auto;padding:0;border:1px solid rgba(41,199,255,.5);border-radius:22px;overflow:hidden;background:#050914;color:#eaf6ff;font-family:'Plus Jakarta Sans',system-ui,sans-serif;box-shadow:0 0 42px rgba(41,199,255,.16)">
<div style="display:flex;align-items:center;gap:12px;padding:16px 20px;border-bottom:1px solid rgba(41,199,255,.25);background:rgba(10,18,38,.9)">
<span style="width:40px;height:40px;flex:none;display:grid;place-items:center;border-radius:12px;background:linear-gradient(145deg,#55e7ff,#2fd4ff 42%,#0a7cff);box-shadow:0 8px 22px rgba(47,212,255,.3),inset 0 1px 0 rgba(255,255,255,.55)"><span style="width:27px;height:27px;display:block"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M14 38V10h12.2a10 10 0 1 1 0 20H20v8z" fill="#fff"/><path d="M20 16.2v7.6h6a3.8 3.8 0 0 0 0-7.6z" fill="#087fd6"/><path d="m29.6 17.1 4.2 2.9-4.2 2.9z" fill="#b9f3ff"/><circle cx="37.5" cy="10.5" r="2.4" fill="#dff8ff"/></svg></span></span><span style="line-height:1.15"><b style="font-family:Sora,system-ui,sans-serif;font-size:1.02rem;letter-spacing:.035em">PIN MEDIA <span style="color:#2fd4ff">AI</span></b><small style="display:block;margin-top:3px;font-family:monospace;font-size:.62rem;font-weight:700;letter-spacing:.24em;color:#8fdcff">STUDIO WEB</small></span>
<span style="margin-left:auto;font-family:monospace;text-align:right">Saldo <b id="pmSaldo">-</b> kredit<br>🪙 <b id="pmPoin">-</b> poin</span></div>
<div id="pmLogin" style="padding:24px 20px">
<div style="display:flex;gap:8px;margin-bottom:16px">
<button id="pmTabMasuk" style="padding:11px 18px;border-radius:10px;border:1px solid #29c7ff;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">Masuk</button>
<button id="pmTabDaftar" style="padding:11px 18px;border-radius:10px;border:1px solid rgba(41,199,255,.5);background:transparent;color:#eaf6ff;cursor:pointer">Daftar</button></div>
<p id="pmAuthJudul" style="line-height:1.65;margin-top:0">Masuk dengan email dan password akun PIN MEDIA AI kamu.</p>
<div style="display:flex;flex-direction:column;gap:10px;max-width:380px">
<input id="pmEmail" type="email" autocomplete="email" maxlength="254" placeholder="Email" style="padding:13px;border-radius:11px;border:1px solid #29c7ff;background:#0a1226;color:#fff;font-size:1rem">
<input id="pmPassword" type="password" autocomplete="current-password" maxlength="128" placeholder="Password (min. 8 karakter, huruf + angka)" style="padding:13px;border-radius:11px;border:1px solid #29c7ff;background:#0a1226;color:#fff;font-size:1rem">
<button id="pmAuthBtn" style="padding:14px 20px;border-radius:11px;border:0;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">Masuk Studio</button>
<a id="pmGoogle" href="/auth/google" style="display:none;text-align:center;padding:13px 20px;border-radius:11px;border:1px solid rgba(234,246,255,.55);background:#fff;color:#1f1f1f;font-weight:800;text-decoration:none">Masuk dengan Google</a></div>
<p style="line-height:1.65;opacity:.9">Sudah punya saldo di bot? Masuk pakai kode dari <a style="color:#29c7ff" href="https://t.me/pinmediaai_bot" target="_blank" rel="noopener">@pinmediaai_bot</a> (Profil Saya → Sambungkan ke Web, atau ketik <b>/web</b>) agar saldo bot terbawa. Akun daftar web mulai saldo 0.</p>
<input id="pmKode" inputmode="numeric" maxlength="12" autocomplete="one-time-code" placeholder="Kode 6 angka" style="padding:13px;border-radius:11px;border:1px solid #29c7ff;background:#0a1226;color:#fff;width:200px;font-size:1rem">
<button id="pmMasuk" style="padding:13px 20px;border-radius:11px;border:0;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">Masuk dengan Kode Bot</button></div>
<div id="pmStudio" style="display:none">
<div style="display:flex;flex-wrap:wrap">
<nav style="flex:0 0 168px;padding:16px 12px;border-right:1px solid rgba(41,199,255,.2);display:flex;flex-direction:column;gap:8px">
<button data-tab="gen" class="pmTab" style="text-align:left;padding:11px 13px;border-radius:10px;border:1px solid #29c7ff;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">🎬 Generate</button>
<button data-tab="riwayat" class="pmTab" style="text-align:left;padding:11px 13px;border-radius:10px;border:1px solid rgba(41,199,255,.5);background:transparent;color:#eaf6ff;cursor:pointer">🕐 Riwayat</button>
<button data-tab="poin" class="pmTab" style="text-align:left;padding:11px 13px;border-radius:10px;border:1px solid rgba(41,199,255,.5);background:transparent;color:#eaf6ff;cursor:pointer">🪙 Poin &amp; Top Up</button>
<button data-tab="admin" id="pmTabAdminBtn" class="pmTab" style="display:none;text-align:left;padding:11px 13px;border-radius:10px;border:1px solid rgba(41,199,255,.5);background:transparent;color:#eaf6ff;cursor:pointer">🛠 Admin</button>
<button id="pmKeluar" style="text-align:left;padding:11px 13px;border-radius:10px;border:1px solid rgba(41,199,255,.5);background:transparent;color:#eaf6ff;cursor:pointer">🚪 Keluar</button>
<p style="font-size:.82rem;line-height:1.55;opacity:.85">Top up & model lengkap tetap di bot. Web tahap 1: model ekonomis teks → gambar/video.</p></nav>
<div style="flex:1 1 320px;padding:18px 20px;min-width:280px">
<div id="pmTabGen">
<div id="pmModels" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px"></div>
<textarea id="pmPrompt" rows="4" maxlength="1000" placeholder="Deskripsikan gambar/video yang ingin dibuat..." style="width:100%;box-sizing:border-box;padding:13px;border-radius:12px;background:#0a1226;color:#fff;border:1px solid rgba(41,199,255,.6)"></textarea>
<div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:12px">
<select id="pmRasio" style="padding:12px;border-radius:10px;background:#0a1226;color:#fff;border:1px solid rgba(41,199,255,.6)"><option>9:16</option><option>16:9</option><option>1:1</option></select>
<span id="pmBiaya" style="font-family:monospace"></span>
<button id="pmGen" style="margin-left:auto;padding:14px 24px;border-radius:12px;border:0;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">Generate</button></div>
<p id="pmStatus" style="line-height:1.6"></p>
<div id="pmHasil" style="border:1px dashed rgba(41,199,255,.45);border-radius:14px;padding:18px;text-align:center;min-height:90px;display:flex;align-items:center;justify-content:center">Hasil generate tampil di sini.</div>
</div>
<div id="pmTabRiwayat" style="display:none"><div id="pmRiwayat">Memuat...</div></div>
<div id="pmTabPoin" style="display:none">
<p style="line-height:1.65;margin-top:0">🪙 Saldo poin <b id="pmPoinSaldo">-</b> (1 poin = Rp1) • 💰 Kredit <b id="pmPoinKredit">-</b><br>
Poin dari referral 10% top up rujukan &amp; generate berhasil. Tukar ke kredit 1:1, atau cairkan ke rupiah mulai Rp50.000.</p>
<div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:12px 0">
<input id="pmTukarJumlah" type="number" min="1" placeholder="Jumlah poin" style="padding:12px;border-radius:10px;background:#0a1226;color:#fff;border:1px solid rgba(41,199,255,.6);width:160px">
<button id="pmTukar" style="padding:12px 18px;border-radius:10px;border:0;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">Tukar ke Kredit</button>
<button id="pmTukarSemua" style="padding:12px 18px;border-radius:10px;border:1px solid rgba(41,199,255,.5);background:transparent;color:#eaf6ff;font-weight:800;cursor:pointer">Tukar Semua</button></div>
<div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:12px 0">
<input id="pmCairJumlah" type="number" min="50000" step="1000" placeholder="Cair Rp (min 50.000)" style="padding:12px;border-radius:10px;background:#0a1226;color:#fff;border:1px solid rgba(41,199,255,.6);width:190px">
<button id="pmCair" style="padding:12px 18px;border-radius:10px;border:0;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">Ajukan Cair</button></div>
<p id="pmPoinStatus" style="line-height:1.6"></p>
<h4 style="margin:18px 0 6px">⚡ Top Up Kredit</h4>
<p id="pmQrisInfo" style="line-height:1.65">Top up QRIS <b>segera hadir</b> — pembayaran otomatis sedang disiapkan. Untuk sekarang isi kredit lewat admin PIN MEDIA.</p>
<div id="pmTopupBtns" style="display:none;gap:10px;flex-wrap:wrap"></div>
<h4 style="margin:18px 0 6px">📜 Riwayat Poin</h4><div id="pmRiwayatPoin">Memuat...</div>
<h4 style="margin:18px 0 6px">💸 Pencairan</h4><div id="pmPencairan">-</div>
</div>
<div id="pmTabAdmin" style="display:none"><div id="pmAdminIsi">Memuat...</div></div>
</div></div></div>
<p id="pmPesan" style="padding:0 20px 16px;line-height:1.6;margin:0"></p></section>
<script>
(function(){var H={'Content-Type':'application/json','X-Pinmedia-Web':'1'},modelPilih=null,hargaPilih=0;
function el(id){return document.getElementById(id)}
function pesan(t){el('pmPesan').textContent=t||''}
function fmt(n){return Number(n).toLocaleString('id-ID')}
function esc(t){return String(t==null?'':t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
async function muat(){try{var r=await fetch('/api/web/me');if(!r.ok)return;var d=await r.json();
el('pmLogin').style.display='none';el('pmStudio').style.display='block';el('pmSaldo').textContent=fmt(d.saldo);el('pmPoin').textContent=fmt(d.poin||0);if(d.is_admin)el('pmTabAdminBtn').style.display='block';
var m=await (await fetch('/api/web/models')).json();
el('pmModels').innerHTML=m.models.map(function(x,i){return '<button data-k="'+x.key+'" data-h="'+x.harga+'" class="pmModel" style="text-align:left;padding:13px;border-radius:13px;cursor:pointer;background:#0a1226;color:#eaf6ff;border:2px solid '+(i===0?'#29c7ff':'rgba(41,199,255,.3)')+'"><b>'+x.nama+'</b><br><small>'+x.jenis+' · '+fmt(x.harga)+' kredit</small></button>'}).join('');
modelPilih=m.models[0].key;hargaPilih=m.models[0].harga;el('pmBiaya').textContent='Biaya '+fmt(hargaPilih)+' kredit';
document.querySelectorAll('.pmModel').forEach(function(b){b.onclick=function(){modelPilih=b.dataset.k;hargaPilih=+b.dataset.h;
document.querySelectorAll('.pmModel').forEach(function(x){x.style.borderColor='rgba(41,199,255,.3)'});b.style.borderColor='#29c7ff';
el('pmBiaya').textContent='Biaya '+fmt(hargaPilih)+' kredit';};});
}catch(e){}}
async function riwayat(){var d=await (await fetch('/api/web/orders')).json();
el('pmRiwayat').innerHTML=d.orders.length?d.orders.map(function(o){return '<p style="border-bottom:1px solid rgba(41,199,255,.2);padding:10px 0;margin:0">'+(o.status==='succeeded'?'✅':o.status==='failed'?'❌':'⏳')+' '+o.model+' · '+fmt(o.harga)+' kredit · '+o.status+(o.url?' · <a style="color:#29c7ff" href="'+o.url+'" target="_blank" rel="noopener">hasil</a>':'')+'</p>'}).join(''):'Belum ada riwayat generate di web.';}
async function muatPoin(){var d=await (await fetch('/api/web/points')).json();
el('pmPoinSaldo').textContent=fmt(d.poin);el('pmPoinKredit').textContent=fmt(d.saldo);
el('pmSaldo').textContent=fmt(d.saldo);el('pmPoin').textContent=fmt(d.poin);
el('pmRiwayatPoin').innerHTML=d.riwayat_poin.length?d.riwayat_poin.map(function(r){return '<p style="border-bottom:1px solid rgba(41,199,255,.2);padding:8px 0;margin:0">'+(r.jumlah>0?'📥 +':'📤 ')+fmt(r.jumlah)+' poin • '+esc(r.ket)+'</p>'}).join(''):'Belum ada mutasi poin.';
el('pmPencairan').innerHTML=d.pencairan.length?d.pencairan.map(function(x){return '<p style="margin:6px 0">#'+x.id+' Rp'+fmt(x.jumlah)+' — '+esc(x.status)+'</p>'}).join(''):'Belum ada pencairan.';
if(d.qris_aktif){el('pmQrisInfo').innerHTML='Bayar QRIS, kredit masuk otomatis setelah pembayaran terkonfirmasi (1 kredit = Rp1).';
var tb=el('pmTopupBtns');tb.style.display='flex';
tb.innerHTML=[5000,10000,20000,50000,100000].map(function(n){return '<button data-n="'+n+'" class="pmTopup" style="padding:12px 16px;border-radius:10px;border:1px solid rgba(41,199,255,.5);background:#0a1226;color:#eaf6ff;font-weight:800;cursor:pointer">Rp'+fmt(n)+'</button>'}).join('');
document.querySelectorAll('.pmTopup').forEach(function(b){b.onclick=async function(){
var r=await fetch('/api/web/topup',{method:'POST',headers:H,body:JSON.stringify({jumlah:+b.dataset.n})});
var d2=await r.json();if(r.ok&&d2.payment_url){location.href=d2.payment_url}else{el('pmPoinStatus').textContent=d2.error||'Top up belum tersedia.'}};});}}
async function aksiPoin(url,jumlah){var r=await fetch(url,{method:'POST',headers:H,body:JSON.stringify({jumlah:jumlah,idempotency_key:Date.now()+'-'+Math.random().toString(36).slice(2)})});
var d=await r.json();el('pmPoinStatus').textContent=r.ok?(d.pesan||'Berhasil.'):(d.error||'Gagal.');muatPoin();}
el('pmTukar').onclick=function(){aksiPoin('/api/web/points/exchange',+el('pmTukarJumlah').value)};
el('pmTukarSemua').onclick=function(){aksiPoin('/api/web/points/exchange',+el('pmPoinSaldo').textContent.replace(/[^0-9]/g,''))};
el('pmCair').onclick=function(){aksiPoin('/api/web/points/payout',+el('pmCairJumlah').value)};
async function muatAdmin(){var r=await fetch('/api/web/admin');if(!r.ok){el('pmAdminIsi').textContent='Khusus admin.';return}
var d=await r.json();var h='<p style="line-height:1.7;margin-top:0">👥 User '+fmt(d.total_user)+' • 💰 Kredit beredar '+fmt(d.total_kredit)+' • 🪙 Poin '+fmt(d.total_poin)+'<br>🧾 Order: '+esc(JSON.stringify(d.order_per_status))+'<br>⚡ QRIS: '+(d.qris_aktif?'AKTIF':'segera hadir (nonaktif)')+'</p>';
h+='<h4>💰 Saldo Teratas</h4>'+d.saldo_teratas.map(function(x){return '<p style="margin:6px 0">User '+x.user+' — '+fmt(x.kredit)+' kredit • '+fmt(x.poin)+' poin</p>'}).join('');
h+='<h4>🧾 Order Terbaru</h4>'+d.order_terbaru.map(function(x){return '<p style="margin:6px 0">'+esc(x.model)+' • '+fmt(x.harga)+' kredit • '+esc(x.status)+' • user '+x.user+' ('+esc(x.source)+')</p>'}).join('');
h+='<h4>💸 Pencairan Menunggu ('+d.cair_menunggu+')</h4>'+(d.pencairan_menunggu.length?d.pencairan_menunggu.map(function(x){return '<p style="margin:8px 0">#'+x.id+' user '+x.user+' Rp'+fmt(x.jumlah)+' <button data-cair="'+x.id+'" data-bayar="1" class="pmCairPutus" style="padding:8px 12px;border-radius:8px;border:0;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">Sudah Dibayar</button> <button data-cair="'+x.id+'" data-bayar="0" class="pmCairPutus" style="padding:8px 12px;border-radius:8px;border:1px solid rgba(41,199,255,.5);background:transparent;color:#eaf6ff;font-weight:800;cursor:pointer">Tolak</button></p>'}).join(''):'<p>Tidak ada.</p>');
var tk=Object.keys(d.harga_tertahan||{});
h+='<h4>🏷 Harga Tertahan ('+tk.length+')</h4>'+(tk.length?tk.map(function(k){var v=d.harga_tertahan[k];return '<p style="margin:6px 0">'+esc(k)+' ('+esc(v.model)+'): biaya '+fmt(v.biaya_lama)+' → '+fmt(v.biaya_baru)+', jual '+fmt(v.jual_lama)+' → '+fmt(v.jual_baru)+'</p>'}).join('')+'<button id="pmSetujuiHarga" style="padding:12px 18px;border-radius:10px;border:0;background:#29c7ff;color:#04121f;font-weight:800;cursor:pointer">Setujui Semua Harga</button>':'<p>Tidak ada perubahan besar tertahan.</p>');
el('pmAdminIsi').innerHTML=h;
document.querySelectorAll('.pmCairPutus').forEach(function(b){b.onclick=async function(){
await fetch('/api/web/admin/payout-decision',{method:'POST',headers:H,body:JSON.stringify({id:+b.dataset.cair,dibayar:b.dataset.bayar==='1'})});muatAdmin();};});
var sh=el('pmSetujuiHarga');if(sh)sh.onclick=async function(){
await fetch('/api/web/admin/approve-prices',{method:'POST',headers:H,body:'{}'});muatAdmin();};}
document.querySelectorAll('.pmTab').forEach(function(b){b.onclick=function(){
document.querySelectorAll('.pmTab').forEach(function(x){x.style.background='transparent';x.style.color='#eaf6ff'});
b.style.background='#29c7ff';b.style.color='#04121f';
['gen','riwayat','poin','admin'].forEach(function(t){
el('pmTab'+t.charAt(0).toUpperCase()+t.slice(1)).style.display=b.dataset.tab===t?'block':'none';});
if(b.dataset.tab==='riwayat')riwayat();
if(b.dataset.tab==='poin')muatPoin();
if(b.dataset.tab==='admin')muatAdmin();};});
el('pmMasuk').onclick=async function(){pesan('Memeriksa kode...');
var r=await fetch('/api/web/login',{method:'POST',headers:H,body:JSON.stringify({code:el('pmKode').value.trim()})});
var d=await r.json();if(!r.ok){pesan(d.error||'Kode salah.');return}pesan('');muat();};
var modeAuth='masuk';
function setModeAuth(m){modeAuth=m;
el('pmTabMasuk').style.background=m==='masuk'?'#29c7ff':'transparent';el('pmTabMasuk').style.color=m==='masuk'?'#04121f':'#eaf6ff';
el('pmTabDaftar').style.background=m==='daftar'?'#29c7ff':'transparent';el('pmTabDaftar').style.color=m==='daftar'?'#04121f':'#eaf6ff';
el('pmAuthJudul').textContent=m==='masuk'?'Masuk dengan email dan password akun PIN MEDIA AI kamu.':'Daftar akun baru — saldo awal 0 kredit, langsung bisa masuk Studio.';
el('pmAuthBtn').textContent=m==='masuk'?'Masuk Studio':'Daftar & Masuk Studio';
el('pmPassword').autocomplete=m==='masuk'?'current-password':'new-password';}
el('pmTabMasuk').onclick=function(){setModeAuth('masuk')};
el('pmTabDaftar').onclick=function(){setModeAuth('daftar')};
window.pmOpenAuth=function(m){setModeAuth(m==='daftar'?'daftar':'masuk');
var panel=el('studio-web');if(panel)panel.scrollIntoView({behavior:'smooth',block:'start'});
setTimeout(function(){if(el('pmLogin').style.display!=='none')el('pmEmail').focus({preventScroll:true});},650);};
document.querySelectorAll('[data-open-auth]').forEach(function(a){
a.addEventListener('click',function(e){e.preventDefault();
history.replaceState(null,'','#studio-web');window.pmOpenAuth(a.dataset.openAuth);});});
el('pmAuthBtn').onclick=async function(){pesan(modeAuth==='masuk'?'Memeriksa...':'Membuat akun...');
var r=await fetch(modeAuth==='masuk'?'/api/web/login-email':'/api/web/register',{method:'POST',headers:H,body:JSON.stringify({email:el('pmEmail').value.trim(),password:el('pmPassword').value})});
var d=await r.json();if(!r.ok){pesan(d.error||'Gagal.');return}pesan('');muat();};
el('pmKeluar').onclick=async function(){await fetch('/api/web/logout',{method:'POST',headers:H,body:'{}'});location.reload();};
el('pmGen').onclick=async function(){el('pmGen').disabled=true;el('pmStatus').textContent='Memulai generate...';
el('pmHasil').textContent='Render berjalan...';
var idem=Date.now()+'-'+Math.random().toString(36).slice(2);
var r=await fetch('/api/web/generate',{method:'POST',headers:H,body:JSON.stringify({model:modelPilih,prompt:el('pmPrompt').value,aspect_ratio:el('pmRasio').value,idempotency_key:idem})});
var d=await r.json();if(!r.ok){el('pmStatus').textContent=d.error||'Gagal.';el('pmHasil').textContent='Hasil generate tampil di sini.';el('pmGen').disabled=false;muat();return}
el('pmSaldo').textContent=fmt(d.saldo);var oid=d.order_id;
el('pmStatus').textContent='Render berjalan, biasanya beberapa menit. Halaman boleh ditinggal — cek Riwayat.';
var iv=setInterval(async function(){var s=await (await fetch('/api/web/order?id='+encodeURIComponent(oid))).json();
if(s.saldo!==undefined)el('pmSaldo').textContent=fmt(s.saldo);
if(s.status==='succeeded'){clearInterval(iv);el('pmGen').disabled=false;el('pmStatus').textContent='Selesai!';
el('pmHasil').innerHTML='<a style="color:#29c7ff;font-weight:800" href="'+s.url+'" target="_blank" rel="noopener">Buka / unduh hasil generate</a>';}
else if(s.status==='failed'){clearInterval(iv);el('pmGen').disabled=false;el('pmStatus').textContent='Generate gagal, kredit sudah dikembalikan.';el('pmHasil').textContent='Hasil generate tampil di sini.';}
},15000);};
fetch('/api/web/auth-config').then(function(r){return r.json()}).then(function(d){if(d.google)el('pmGoogle').style.display='block';}).catch(function(){});
var q=new URLSearchParams(location.search);if(q.get('pm_auth_error'))pesan(q.get('pm_auth_error'));
muat();})();
</script>
"""

LANDING = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0' stop-color='%2345e3ff'/%3E%3Cstop offset='1' stop-color='%230a7cff'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='64' height='64' rx='16' fill='url(%23g)'/%3E%3Cpath d='M18 51V13h16.3a13.4 13.4 0 1 1 0 26.8H26V51z' fill='white'/%3E%3Cpath d='M26 21.3v10.2h8a5.1 5.1 0 0 0 0-10.2z' fill='%23087fd6'/%3E%3Cpath d='m38.8 22.5 5.6 3.9-5.6 3.9z' fill='%23b9f3ff'/%3E%3Ccircle cx='50' cy='14' r='3.2' fill='%23dff8ff'/%3E%3C/svg%3E">
<link rel="apple-touch-icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='16' fill='%230a9be8'/%3E%3Cpath d='M18 51V13h16.3a13.4 13.4 0 1 1 0 26.8H26V51z' fill='white'/%3E%3Cpath d='M26 21.3v10.2h8a5.1 5.1 0 0 0 0-10.2z' fill='%23087fd6'/%3E%3C/svg%3E">
<meta name="theme-color" content="#04070f">
<title>PIN MEDIA AI — Studio Video &amp; Gambar AI</title>
<meta name="description" content="Puluhan model AI video, gambar, musik, dan motion karakter dalam satu akun. Isi kredit mulai Rp5.000 via QRIS (segera hadir), tanpa langganan wajib.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@600;700&display=swap" rel="stylesheet">
<style>
:root{
  --bg:#04070f; --bg2:#070d1d; --panel:#0a1226; --panel2:#0e1834;
  --line:rgba(140,190,255,.14); --line2:rgba(140,190,255,.26);
  --ink:#f2f7ff; --muted:#a9bcdf; --faint:#7288ad;
  --neon:#2fd4ff; --neon-deep:#0a7cff; --neon-soft:rgba(47,212,255,.12);
  --ok:#3ee6a8;
  --r:18px;
  --cut:polygon(0 0,calc(100% - 18px) 0,100% 18px,100% 100%,18px 100%,0 calc(100% - 18px));
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Plus Jakarta Sans",system-ui,sans-serif;line-height:1.55;overflow-x:hidden;
  padding-bottom:max(env(safe-area-inset-bottom,0px),var(--bottom-padding,0px))}
body::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
  background:
   linear-gradient(rgba(47,212,255,.035) 1px,transparent 1px),
   linear-gradient(90deg,rgba(47,212,255,.035) 1px,transparent 1px);
  background-size:56px 56px;
  mask-image:radial-gradient(120% 70% at 50% 0%,#000 30%,transparent 78%)}
h1,h2,h3{font-family:Sora,sans-serif;line-height:1.12;margin:0}
p{margin:0}
a{color:inherit;text-decoration:none}
button{font:inherit;cursor:pointer;color:inherit}
:focus-visible{outline:2px solid var(--neon);outline-offset:3px;border-radius:6px}
.wrap{width:min(1160px,100% - 40px);margin-inline:auto;position:relative;z-index:1}
.accent{color:var(--neon);font-family:Georgia,"Times New Roman",serif;font-style:italic;font-weight:600;letter-spacing:0}
.mono{font-family:"JetBrains Mono",monospace}

/* ---------- buttons ---------- */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:11px 22px;border-radius:999px;
  font-weight:800;font-size:.95rem;border:1px solid transparent;transition:transform .15s,box-shadow .15s,background .15s,border-color .15s}
.btn:active{transform:scale(.98)}
.btn-white{background:#fff;color:#04101f}
.btn-white:hover{box-shadow:0 8px 30px rgba(47,212,255,.45)}
.btn-neon{background:linear-gradient(92deg,var(--neon-deep),var(--neon));color:#02141f;box-shadow:0 6px 26px rgba(47,212,255,.35)}
.btn-neon:hover{box-shadow:0 8px 36px rgba(47,212,255,.55)}
.btn-ghost{background:rgba(47,212,255,.04);border-color:var(--line2);color:var(--ink)}
.btn-ghost:hover{border-color:var(--neon)}
.btn-sm{min-height:42px;padding:8px 17px;font-size:.9rem}
.btn-lg{min-height:54px;padding:13px 28px;font-size:1rem}

/* ---------- header / nav ---------- */
header{position:sticky;top:0;z-index:60;background:rgba(4,7,15,.86);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.bar{display:flex;align-items:center;gap:14px;min-height:66px}
.logo{display:inline-flex;align-items:center;gap:12px;font-family:Sora,sans-serif;font-weight:800;letter-spacing:.035em;font-size:1.04rem;line-height:1.05;white-space:nowrap}
.logo .p{width:42px;height:42px;flex:none;display:grid;place-items:center;border-radius:13px;position:relative;overflow:hidden;
  background:linear-gradient(145deg,#55e7ff 0%,var(--neon) 38%,var(--neon-deep) 100%);
  box-shadow:0 8px 24px rgba(47,212,255,.34),inset 0 1px 0 rgba(255,255,255,.55),inset 0 -8px 16px rgba(0,55,120,.22)}
.logo .p::after{content:"";position:absolute;inset:0;background:linear-gradient(115deg,rgba(255,255,255,.28),transparent 42%)}
.logo .p svg{width:29px;height:29px;position:relative;z-index:1;filter:drop-shadow(0 2px 3px rgba(0,45,90,.28))}
.logo .ai{color:var(--neon)}
.logo small{display:block;margin-top:3px;font-family:"JetBrains Mono",monospace;font-weight:700;font-size:.57rem;letter-spacing:.24em;color:#8fdcff}
nav.main{display:none;gap:6px;margin-left:auto;font-weight:600;font-size:.94rem;color:var(--muted)}
.nav-item{position:relative}
.nav-btn{display:inline-flex;align-items:center;gap:6px;background:none;border:0;padding:12px 13px;font-weight:600;color:var(--muted);border-radius:10px;min-height:44px}
.nav-btn svg{width:13px;height:13px;transition:transform .15s}
.nav-item.open .nav-btn,.nav-btn:hover{color:#fff}
.nav-item.open .nav-btn svg{transform:rotate(180deg)}
.drop{position:absolute;top:calc(100% + 10px);left:50%;transform:translate(-50%,6px);width:340px;padding:10px;
  background:linear-gradient(170deg,var(--panel2),var(--panel));border:1px solid var(--line2);border-radius:18px;
  box-shadow:0 30px 60px rgba(0,0,0,.6),0 0 40px rgba(47,212,255,.08);
  opacity:0;visibility:hidden;transition:opacity .16s,transform .16s,visibility .16s}
.nav-item.open .drop{opacity:1;visibility:visible;transform:translate(-50%,0)}
.drop a{display:flex;gap:12px;padding:12px;border-radius:13px;align-items:flex-start}
.drop a:hover{background:var(--neon-soft)}
.drop .ic{width:38px;height:38px;flex:none;border-radius:11px;display:grid;place-items:center;background:var(--neon-soft);
  color:var(--neon);box-shadow:inset 0 0 0 1px var(--line2)}
.drop .ic svg{width:19px;height:19px}
.drop b{display:block;color:#fff;font-size:.95rem}
.drop span{color:var(--muted);font-size:.85rem;line-height:1.4;display:block;margin-top:2px}
.head-cta{margin-left:auto;display:flex;align-items:center;gap:10px}
.burger{width:44px;height:44px;border-radius:12px;background:rgba(47,212,255,.05);border:1px solid var(--line);display:grid;place-items:center}
.burger svg{width:22px;height:22px;stroke:#fff}
.drawer{position:fixed;inset:0;z-index:70;visibility:hidden}
.drawer .scrim{position:absolute;inset:0;background:rgba(2,5,12,.66);opacity:0;transition:opacity .2s}
.drawer .sheet{position:absolute;top:0;right:0;bottom:0;width:min(340px,88vw);background:linear-gradient(180deg,var(--panel2),var(--bg2));
  border-left:1px solid var(--line2);transform:translateX(102%);transition:transform .24s;display:flex;flex-direction:column;
  padding:18px 20px calc(18px + max(env(safe-area-inset-bottom,0px),var(--bottom-padding,0px)))}
.drawer.open{visibility:visible}
.drawer.open .scrim{opacity:1}
.drawer.open .sheet{transform:none}
.drawer-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:8px}
.drawer nav{overflow-y:auto}
.drawer h5{font-family:"JetBrains Mono",monospace;font-size:.68rem;letter-spacing:.26em;color:var(--faint);margin:20px 0 6px}
.drawer nav a{display:flex;justify-content:space-between;align-items:center;padding:13px 2px;font-weight:700;font-size:1.02rem;
  border-bottom:1px solid rgba(140,190,255,.08);min-height:48px}
.drawer nav a small{color:var(--faint);font-weight:600;font-size:.78rem}
.drawer-foot{margin-top:auto;padding-top:18px;display:grid;gap:10px}
@media(min-width:960px){
  nav.main{display:flex}
  .head-cta{margin-left:22px}
  .burger{display:none}
  .drawer{display:none}
}
@media(max-width:560px){.head-cta .btn-ghost{display:none}.logo{font-size:.94rem}}

/* ---------- hero ---------- */
.hero{position:relative;padding:54px 0 70px;overflow:hidden}
.hero::before{content:"";position:absolute;inset:0;pointer-events:none;
  background:
   radial-gradient(620px 360px at 14% -8%,rgba(10,124,255,.30),transparent 65%),
   radial-gradient(680px 400px at 88% 2%,rgba(47,212,255,.20),transparent 65%),
   radial-gradient(760px 440px at 52% 112%,rgba(10,124,255,.16),transparent 65%)}
.hero-grid{position:relative;display:grid;gap:42px}
.eyebrow{display:inline-flex;align-items:center;gap:8px;font-family:"JetBrains Mono",monospace;font-size:.71rem;font-weight:700;
  letter-spacing:.22em;color:var(--neon);border:1px solid var(--line2);border-radius:999px;padding:7px 14px;background:var(--neon-soft)}
.eyebrow i{width:7px;height:7px;border-radius:50%;background:var(--neon);box-shadow:0 0 10px var(--neon)}
.hero h1{font-size:clamp(2.2rem,7.4vw,4.1rem);font-weight:800;letter-spacing:-.015em;margin:22px 0 16px}
.hero .sub{color:var(--muted);font-size:clamp(1rem,2.6vw,1.18rem);max-width:34em}
.hero .sub b{color:#fff}
.trust{display:flex;flex-wrap:wrap;gap:9px;margin:26px 0 0}
.trust span{display:inline-flex;align-items:center;gap:7px;font-size:.86rem;font-weight:700;padding:8px 14px;border-radius:999px;
  background:rgba(47,212,255,.05);border:1px solid var(--line)}
.trust svg{width:15px;height:15px;color:var(--neon);flex:none}
.hero-note{margin-top:16px;color:var(--faint);font-size:.9rem}
.hero-note b{color:var(--muted)}
.hero-note a{color:var(--neon);font-weight:700}

/* prompt action box */
.actionbox{margin-top:28px;background:linear-gradient(165deg,var(--panel2),var(--panel) 65%);border:1px solid var(--line2);
  border-radius:22px;padding:16px;box-shadow:0 26px 60px rgba(0,0,0,.5),0 0 50px rgba(47,212,255,.10)}
.actionbox label{font-family:"JetBrains Mono",monospace;font-size:.68rem;font-weight:700;letter-spacing:.22em;color:var(--faint)}
.actionbox textarea{width:100%;margin-top:9px;background:rgba(0,0,0,.34);border:1px solid var(--line);border-radius:14px;
  color:var(--ink);font:inherit;font-size:.96rem;padding:13px 15px;resize:vertical;min-height:64px}
.actionbox textarea::placeholder{color:var(--faint)}
.actionbox textarea:focus{outline:2px solid var(--neon);outline-offset:1px}
.goal-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.goal{font-size:.83rem;font-weight:700;padding:9px 14px;border-radius:999px;background:rgba(47,212,255,.05);
  border:1px solid var(--line);color:var(--muted);min-height:40px}
.goal:hover{border-color:var(--neon);color:#fff}
.goal.on{background:linear-gradient(92deg,var(--neon-deep),var(--neon));color:#02141f;border-color:transparent}
.action-foot{display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-top:14px}
.action-foot .btn{flex:1;min-width:190px}
.est{font-size:.8rem;color:var(--faint);line-height:1.35}
.est b{display:block;font-family:"JetBrains Mono",monospace;color:var(--neon);font-size:.98rem}

/* studio preview */
.studio{position:relative;background:linear-gradient(165deg,var(--panel2),var(--panel) 60%);border:1px solid var(--line2);
  border-radius:24px;padding:18px;box-shadow:0 30px 70px rgba(0,0,0,.55),0 0 60px rgba(47,212,255,.13)}
.studio-top{display:flex;align-items:center;gap:8px;margin-bottom:14px}
.dot{width:11px;height:11px;border-radius:50%}
.studio-top .title{margin-left:6px;font-family:"JetBrains Mono",monospace;font-size:.73rem;letter-spacing:.16em;color:var(--faint)}
.balance{margin-left:auto;display:flex;align-items:center;gap:7px;font-family:"JetBrains Mono",monospace;font-weight:700;font-size:.84rem;
  color:var(--neon);background:var(--neon-soft);border:1px solid var(--line2);padding:6px 12px;border-radius:999px}
.canvas{position:relative;border-radius:16px;overflow:hidden;aspect-ratio:16/10;
  background:
   radial-gradient(300px 200px at 78% 16%,rgba(47,212,255,.55),transparent 60%),
   radial-gradient(340px 240px at 16% 86%,rgba(10,124,255,.6),transparent 62%),
   radial-gradient(260px 200px at 46% 42%,rgba(140,220,255,.32),transparent 60%),
   linear-gradient(150deg,#0a1e46,#050a1c)}
.canvas::after{content:"";position:absolute;inset:0;
  background:repeating-linear-gradient(0deg,transparent 0 3px,rgba(0,0,0,.12) 3px 4px)}
.play{position:absolute;inset:0;margin:auto;width:64px;height:64px;border-radius:50%;z-index:2;display:grid;place-items:center;
  background:rgba(3,14,30,.55);border:1px solid rgba(160,225,255,.55);backdrop-filter:blur(4px);box-shadow:0 0 36px rgba(47,212,255,.5)}
.play svg{width:24px;height:24px;fill:#fff;margin-left:3px}
.canvas-tag{position:absolute;left:12px;bottom:12px;z-index:2;font-family:"JetBrains Mono",monospace;font-size:.7rem;font-weight:700;
  letter-spacing:.1em;background:rgba(4,10,22,.76);border:1px solid var(--line2);padding:6px 10px;border-radius:8px}
.canvas-tag.r{left:auto;right:12px;color:var(--neon)}
.prompt-view{margin-top:14px;background:rgba(0,0,0,.32);border:1px solid var(--line);border-radius:14px;padding:13px 15px;
  color:var(--muted);font-size:.93rem;min-height:52px}
.prompt-view .caret{display:inline-block;width:8px;height:16px;background:var(--neon);vertical-align:-3px;margin-left:2px;animation:blink 1.1s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.chip{font-size:.82rem;font-weight:700;padding:8px 13px;border-radius:999px;background:rgba(47,212,255,.05);
  border:1px solid var(--line);color:var(--muted);min-height:38px}
.chip.on{background:linear-gradient(92deg,var(--neon-deep),var(--neon));color:#02141f;border-color:transparent}
.studio-row{display:flex;gap:12px;margin-top:14px;align-items:center}
.studio-row .btn{flex:1}
.progress{display:none;height:6px;border-radius:99px;background:rgba(140,190,255,.14);margin-top:14px;overflow:hidden}
.progress i{display:block;height:100%;width:0;border-radius:99px;background:linear-gradient(92deg,var(--neon-deep),var(--neon))}
.gen-status{display:none;margin-top:10px;font-size:.87rem;color:var(--neon);font-weight:600}
@media(min-width:980px){
  .hero{padding:78px 0 92px}
  .hero-grid{grid-template-columns:1.04fr .96fr;align-items:center;gap:56px}
}

/* ---------- sections ---------- */
section{padding:66px 0;position:relative}
.sec-head{max-width:44em;margin-bottom:34px}
.sec-kicker{font-family:"JetBrains Mono",monospace;font-size:.72rem;font-weight:700;letter-spacing:.26em;color:var(--neon);margin-bottom:12px}
.sec-head h2{font-size:clamp(1.72rem,5vw,2.55rem);font-weight:800;letter-spacing:-.01em}
.sec-head p{color:var(--muted);margin-top:12px;font-size:1.02rem}
.alt{background:linear-gradient(180deg,transparent,rgba(10,124,255,.055) 18%,rgba(10,124,255,.055) 82%,transparent)}
.grid{display:grid;gap:16px}
@media(min-width:640px){.grid.c2{grid-template-columns:repeat(2,1fr)}}
@media(min-width:980px){.grid.c3{grid-template-columns:repeat(3,1fr)}.grid.c4{grid-template-columns:repeat(4,1fr)}}

/* catalog */
.cat-bar{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between;margin-bottom:24px}
.tabs{display:flex;gap:9px;flex-wrap:wrap}
.tab{min-height:44px;padding:9px 17px;border-radius:999px;font-weight:700;font-size:.92rem;color:var(--muted);
  background:rgba(47,212,255,.04);border:1px solid var(--line)}
.tab small{font-family:"JetBrains Mono",monospace;font-size:.72rem;color:var(--faint);margin-left:5px}
.tab.on{color:#02141f;background:linear-gradient(92deg,var(--neon-deep),var(--neon));border-color:transparent}
.tab.on small{color:rgba(2,20,31,.7)}
.tier-toggle{display:inline-flex;background:rgba(0,0,0,.34);border:1px solid var(--line);border-radius:999px;padding:4px}
.tier-toggle button{border:0;background:none;padding:9px 18px;border-radius:999px;font-weight:800;font-size:.88rem;color:var(--muted);min-height:40px}
.tier-toggle button.on{background:#fff;color:#04101f}
.model{background:linear-gradient(170deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:var(--r);padding:20px;
  display:flex;flex-direction:column;gap:10px;transition:border-color .15s,transform .15s}
.model:hover{border-color:var(--neon);transform:translateY(-3px)}
.model .ic{width:46px;height:46px;display:grid;place-items:center;background:var(--neon-soft);color:var(--neon);
  box-shadow:inset 0 0 0 1px var(--line2);clip-path:var(--cut)}
.model .ic svg{width:23px;height:23px}
.model h3{font-size:1.08rem}
.model p{color:var(--muted);font-size:.92rem;flex:1}
.model .meta{display:flex;align-items:center;justify-content:space-between;gap:10px;border-top:1px solid rgba(140,190,255,.1);padding-top:13px}
.tag{font-family:"JetBrains Mono",monospace;font-size:.66rem;font-weight:700;letter-spacing:.14em;padding:5px 9px;border-radius:7px;
  background:rgba(140,190,255,.09);color:var(--muted)}
.tag.hot{color:#02141f;background:var(--neon)}
.tag.new{color:var(--neon);background:var(--neon-soft)}
.tag.eco{color:var(--ok);background:rgba(62,230,168,.12)}
.from{font-size:.8rem;color:var(--faint);text-align:right}
.from b{display:block;font-family:"JetBrains Mono",monospace;color:var(--neon);font-size:.95rem}
.cat-note{margin-top:16px;color:var(--faint);font-size:.9rem}
.cat-note b{color:var(--muted)}

/* steps */
.steps{display:grid;gap:16px;counter-reset:step}
@media(min-width:860px){.steps{grid-template-columns:repeat(3,1fr)}}
.step{position:relative;background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:26px 22px 22px;overflow:hidden}
.step::before{counter-increment:step;content:"0" counter(step);position:absolute;top:4px;right:16px;
  font-family:Sora,sans-serif;font-weight:800;font-size:3.4rem;color:transparent;-webkit-text-stroke:1.5px rgba(47,212,255,.28)}
.step .ic{width:48px;height:48px;display:grid;place-items:center;margin-bottom:16px;background:var(--neon-soft);color:var(--neon);
  box-shadow:inset 0 0 0 1px var(--line2);clip-path:var(--cut)}
.step .ic svg{width:24px;height:24px}
.step h3{font-size:1.12rem;margin-bottom:8px}
.step p{color:var(--muted);font-size:.94rem}
.step p b{color:#fff}
.login-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.login-row span{font-size:.8rem;font-weight:700;padding:7px 12px;border-radius:999px;border:1px solid var(--line);background:rgba(47,212,255,.04)}

/* pricing */
.price-hero{display:grid;gap:16px;margin-bottom:16px}
@media(min-width:860px){.price-hero{grid-template-columns:1.12fr .88fr}}
.credit-card{border-radius:22px;padding:28px;border:1px solid var(--line2);
  background:linear-gradient(140deg,rgba(10,124,255,.22),rgba(47,212,255,.10) 60%,rgba(10,124,255,.14))}
.credit-card .big{font-family:Sora,sans-serif;font-weight:800;font-size:clamp(1.9rem,5.5vw,2.7rem);line-height:1.1}
.credit-card p{color:var(--muted);margin-top:10px}
.credit-card p b{color:#fff}
.examples{display:grid;gap:16px;margin-top:16px}
@media(min-width:560px){.examples{grid-template-columns:1fr 1fr}}
.ex{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:20px}
.ex .lbl{font-size:.86rem;color:var(--muted);font-weight:600}
.ex .val{font-family:"JetBrains Mono",monospace;font-weight:700;font-size:1.55rem;color:var(--neon);margin:6px 0 2px}
.ex .val small{font-size:.85rem;color:var(--faint)}
.ex p{font-size:.86rem;color:var(--faint)}
.calc{background:var(--panel);border:1px solid var(--line2);border-radius:22px;padding:26px}
.calc h3{font-size:1.15rem;margin-bottom:4px}
.calc .hint{color:var(--muted);font-size:.92rem;margin-bottom:20px}
.calc-row{margin-bottom:18px}
.calc-row label{display:flex;justify-content:space-between;font-weight:700;font-size:.94rem;margin-bottom:9px}
.calc-row label output{font-family:"JetBrains Mono",monospace;color:var(--neon)}
input[type=range]{width:100%;height:36px;accent-color:var(--neon);cursor:pointer}
.calc-total{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;
  border-top:1px dashed rgba(140,190,255,.25);padding-top:18px}
.calc-total .t{font-size:.9rem;color:var(--muted)}
.calc-total .n{font-family:"JetBrains Mono",monospace;font-weight:700;font-size:1.7rem;color:#fff}
.calc-total .n small{font-size:.9rem;color:var(--neon)}
.plans{display:grid;gap:16px;margin-top:16px}
@media(min-width:860px){.plans{grid-template-columns:repeat(3,1fr);align-items:stretch}}
.plan{background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:26px;display:flex;flex-direction:column;gap:6px;position:relative}
.plan.pop{border-color:var(--neon);background:linear-gradient(175deg,rgba(47,212,255,.14),var(--panel) 55%);
  box-shadow:0 18px 48px rgba(47,212,255,.18)}
.plan .pop-tag{position:absolute;top:-13px;left:24px;font-family:"JetBrains Mono",monospace;font-size:.66rem;font-weight:700;letter-spacing:.16em;
  background:linear-gradient(92deg,var(--neon-deep),var(--neon));color:#02141f;padding:6px 12px;border-radius:999px}
.plan .name{font-family:"JetBrains Mono",monospace;font-size:.78rem;font-weight:700;letter-spacing:.24em;color:var(--neon)}
.plan .price{font-family:Sora,sans-serif;font-weight:800;font-size:2rem}
.plan .price small{font-size:.92rem;color:var(--faint);font-weight:600}
.plan .for{color:var(--muted);font-size:.93rem}
.plan ul{list-style:none;margin:14px 0 20px;padding:0;display:grid;gap:10px;font-size:.93rem;color:var(--muted);flex:1}
.plan li{display:flex;gap:9px}
.plan li svg{width:17px;height:17px;flex:none;margin-top:3px;color:var(--neon)}
.plan li b{color:#fff}
.price-note{margin-top:18px;color:var(--faint);font-size:.9rem;text-align:center}
.price-note b{color:var(--muted)}

/* gallery */
.tpl{border-radius:var(--r);overflow:hidden;border:1px solid var(--line);background:var(--panel);display:flex;flex-direction:column}
.tpl .art{aspect-ratio:16/10;position:relative}
.tpl .art::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 52%,rgba(4,8,18,.6))}
.tpl .art .use{position:absolute;right:12px;bottom:12px;z-index:2;font-size:.78rem;font-weight:800;color:#02141f;
  background:#fff;border:0;padding:9px 14px;border-radius:999px;min-height:38px}
.art.a1{background:radial-gradient(240px 160px at 80% 15%,rgba(47,212,255,.8),transparent 60%),radial-gradient(280px 200px at 15% 90%,rgba(10,124,255,.85),transparent 62%),linear-gradient(145deg,#0a2450,#050a1c)}
.art.a2{background:radial-gradient(240px 160px at 20% 15%,rgba(140,225,255,.75),transparent 60%),radial-gradient(280px 200px at 85% 90%,rgba(10,124,255,.9),transparent 62%),linear-gradient(145deg,#0b2c52,#050a1c)}
.art.a3{background:radial-gradient(240px 160px at 85% 20%,rgba(47,212,255,.85),transparent 60%),radial-gradient(280px 200px at 10% 85%,rgba(10,90,220,.7),transparent 62%),linear-gradient(145deg,#082040,#04070f)}
.art.a4{background:radial-gradient(240px 160px at 50% 0%,rgba(47,212,255,.75),transparent 62%),radial-gradient(280px 200px at 90% 95%,rgba(10,124,255,.6),transparent 62%),linear-gradient(145deg,#0a1e46,#04070f)}
.tpl .body{padding:18px;display:flex;flex-direction:column;gap:7px;flex:1}
.tpl h3{font-size:1.04rem}
.tpl p{color:var(--muted);font-size:.9rem;flex:1}
.tpl .meta{display:flex;justify-content:space-between;align-items:center;font-size:.82rem;color:var(--faint)}
.tpl .meta b{font-family:"JetBrains Mono",monospace;color:var(--neon)}
.royalty{margin-top:16px;border-radius:22px;padding:28px;display:grid;gap:18px;align-items:center;
  background:linear-gradient(130deg,rgba(10,124,255,.20),rgba(47,212,255,.10) 60%);border:1px solid var(--line2)}
@media(min-width:860px){.royalty{grid-template-columns:auto 1fr auto}}
.royalty .pct{font-family:Sora,sans-serif;font-weight:800;font-size:3.4rem;line-height:1;color:var(--neon);
  text-shadow:0 0 34px rgba(47,212,255,.5)}
.royalty h3{font-size:1.25rem;margin-bottom:6px}
.royalty p{color:var(--muted);font-size:.95rem;max-width:38em}
.royalty p b{color:#fff}

/* dashboard preview */
.dash{border:1px solid var(--line2);border-radius:24px;overflow:hidden;background:linear-gradient(170deg,var(--panel2),var(--panel));
  box-shadow:0 30px 70px rgba(0,0,0,.5),0 0 50px rgba(47,212,255,.08)}
.dash-top{display:flex;align-items:center;gap:12px;padding:14px 18px;border-bottom:1px solid var(--line);flex-wrap:wrap}
.dash-top .title{font-family:"JetBrains Mono",monospace;font-size:.74rem;letter-spacing:.18em;color:var(--faint)}
.dash-top .spacer{flex:1}
.wallet{display:inline-flex;align-items:center;gap:8px;font-family:"JetBrains Mono",monospace;font-weight:700;font-size:.84rem;
  color:var(--neon);background:var(--neon-soft);border:1px solid var(--line2);padding:7px 13px;border-radius:999px;min-height:38px}
.avatar{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;font-family:Sora,sans-serif;font-weight:800;
  background:linear-gradient(140deg,var(--neon),var(--neon-deep));color:#02141f}
.dash-body{display:grid}
@media(min-width:900px){.dash-body{grid-template-columns:248px 1fr}}
.side{border-bottom:1px solid var(--line);padding:16px}
@media(min-width:900px){.side{border-bottom:0;border-right:1px solid var(--line)}}
.side h5{font-family:"JetBrains Mono",monospace;font-size:.66rem;letter-spacing:.26em;color:var(--faint);margin:16px 0 7px}
.side h5:first-child{margin-top:0}
.side-btn{display:flex;align-items:center;gap:10px;width:100%;text-align:left;background:none;border:1px solid transparent;
  padding:10px 11px;border-radius:12px;font-weight:700;font-size:.92rem;color:var(--muted);min-height:44px}
.side-btn svg{width:18px;height:18px;flex:none}
.side-btn .bdg{margin-left:auto;font-family:"JetBrains Mono",monospace;font-size:.6rem;font-weight:700;letter-spacing:.12em;
  color:var(--neon);border:1px solid var(--line2);padding:3px 7px;border-radius:6px}
.side-btn:hover{color:#fff;background:rgba(47,212,255,.05)}
.side-btn.on{color:#fff;background:var(--neon-soft);border-color:var(--line2)}
.side-foot{margin-top:18px;padding-top:16px;border-top:1px solid var(--line);display:grid;gap:10px}
.side-foot .btn{width:100%}
.dash-main{padding:20px;min-height:380px}
.dash-panel{display:none}
.dash-panel.on{display:block}
.dash-panel h3{font-size:1.18rem;margin-bottom:6px}
.dash-panel .lede{color:var(--muted);font-size:.93rem;margin-bottom:18px;max-width:38em}
.mini-grid{display:grid;gap:12px}
@media(min-width:640px){.mini-grid{grid-template-columns:repeat(2,1fr)}}
.mini{border:1px solid var(--line);border-radius:16px;padding:16px;background:rgba(0,0,0,.22)}
.mini b{display:block;font-size:.98rem}
.mini p{color:var(--muted);font-size:.87rem;margin-top:4px}
.mini .row{display:flex;justify-content:space-between;align-items:center;margin-top:12px;font-size:.82rem;color:var(--faint)}
.mini .row b{font-family:"JetBrains Mono",monospace;color:var(--neon);font-size:.88rem}
.studio-split{display:grid;gap:16px}
@media(min-width:760px){.studio-split{grid-template-columns:1fr 1fr}}
.field{margin-bottom:14px}
.field label{display:block;font-weight:700;font-size:.88rem;margin-bottom:7px}
.field select,.field input[type=text],.field textarea{width:100%;background:rgba(0,0,0,.32);border:1px solid var(--line);
  border-radius:12px;color:var(--ink);font:inherit;font-size:.94rem;padding:12px 13px;min-height:46px}
.field textarea{resize:vertical;min-height:74px}
.field select:focus,.field input:focus,.field textarea:focus{outline:2px solid var(--neon);outline-offset:1px}
.cost-line{display:flex;justify-content:space-between;align-items:center;border:1px dashed var(--line2);border-radius:12px;
  padding:11px 14px;font-size:.88rem;color:var(--muted);margin-bottom:12px}
.cost-line b{font-family:"JetBrains Mono",monospace;color:var(--neon)}
.result-canvas{border-radius:16px;aspect-ratio:4/3;display:grid;place-items:center;text-align:center;padding:20px;
  border:1px dashed var(--line2);color:var(--muted);font-size:.92rem;
  background:radial-gradient(260px 180px at 70% 20%,rgba(47,212,255,.28),transparent 62%),linear-gradient(150deg,#0a1e46,#050a1c)}
.result-canvas b{color:#fff;display:block;margin-bottom:5px}
.lib-search{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}
.lib-search input{flex:1;min-width:200px;background:rgba(0,0,0,.32);border:1px solid var(--line);border-radius:999px;
  color:var(--ink);font:inherit;font-size:.94rem;padding:12px 18px;min-height:48px}
.lib-search input:focus{outline:2px solid var(--neon);outline-offset:1px}
.empty{display:none;text-align:center;padding:34px 18px;border:1px dashed var(--line2);border-radius:16px;color:var(--muted)}
.empty b{color:#fff;display:block;margin-bottom:6px}
.wallet-pop{display:none;margin:0 18px 16px;border:1px solid var(--line2);border-radius:16px;padding:16px;
  background:rgba(0,0,0,.3)}
.wallet-pop.open{display:grid;gap:12px}
@media(min-width:640px){.wallet-pop.open{grid-template-columns:1fr 1fr}}
.wallet-pop .w{border:1px solid var(--line);border-radius:13px;padding:14px}
.wallet-pop .w span{font-size:.82rem;color:var(--muted);font-weight:600}
.wallet-pop .w b{display:block;font-family:"JetBrains Mono",monospace;color:var(--neon);font-size:1.25rem;margin-top:4px}

/* auth split */
.auth{display:grid;border:1px solid var(--line2);border-radius:26px;overflow:hidden;background:var(--panel);
  box-shadow:0 30px 70px rgba(0,0,0,.5)}
@media(min-width:900px){.auth{grid-template-columns:1.05fr .95fr}}
.auth-visual{position:relative;padding:38px 32px;min-height:280px;display:flex;flex-direction:column;justify-content:flex-end;overflow:hidden;
  background:
   radial-gradient(340px 240px at 82% 12%,rgba(47,212,255,.5),transparent 62%),
   radial-gradient(380px 280px at 10% 92%,rgba(10,124,255,.65),transparent 64%),
   linear-gradient(155deg,#0a2450,#04070f)}
.auth-visual::after{content:"";position:absolute;inset:0;
  background:linear-gradient(rgba(47,212,255,.06) 1px,transparent 1px),linear-gradient(90deg,rgba(47,212,255,.06) 1px,transparent 1px);
  background-size:44px 44px}
.auth-visual>*{position:relative;z-index:1}
.auth-visual h3{font-size:clamp(1.6rem,4vw,2.3rem);font-weight:800;max-width:13em}
.auth-visual p{color:#c6dcff;margin-top:10px;max-width:30em;font-size:.96rem}
.auth-visual .trust{margin-top:20px}
.auth-card{padding:32px 28px}
.seg{display:grid;grid-template-columns:1fr 1fr;background:rgba(0,0,0,.34);border:1px solid var(--line);border-radius:999px;padding:4px;margin-bottom:24px}
.seg button{border:0;background:none;padding:11px;border-radius:999px;font-weight:800;color:var(--muted);min-height:46px}
.seg button.on{background:#fff;color:#04101f}
.auth-card h3{font-size:1.35rem;margin-bottom:6px}
.auth-card .lede{color:var(--muted);font-size:.93rem;margin-bottom:20px}
.btn-google{width:100%;background:#fff;color:#1c2733}
.btn-google svg{width:19px;height:19px}
.or{display:flex;align-items:center;gap:14px;color:var(--faint);font-size:.82rem;font-weight:700;margin:18px 0}
.or::before,.or::after{content:"";flex:1;height:1px;background:var(--line)}
.otp-toggle{width:100%}
.otp-box{display:none;margin-top:14px}
.otp-box.open{display:block}
.auth-note{display:none;margin-top:16px;border:1px solid var(--line2);background:var(--neon-soft);border-radius:13px;
  padding:13px 15px;font-size:.9rem;color:var(--muted)}
.auth-note b{color:#fff}
.auth-note a{color:var(--neon);font-weight:800}
.micro{margin-top:18px;color:var(--faint);font-size:.83rem;text-align:center}
.micro a{color:var(--muted);text-decoration:underline;text-underline-offset:3px}

/* apps */
.doors{display:grid;gap:16px}
@media(min-width:640px){.doors{grid-template-columns:repeat(2,1fr)}}
@media(min-width:980px){.doors{grid-template-columns:repeat(4,1fr)}}
.door{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:22px}
.door .ic{width:48px;height:48px;display:grid;place-items:center;margin-bottom:15px;background:var(--neon-soft);color:var(--neon);
  box-shadow:inset 0 0 0 1px var(--line2);clip-path:var(--cut)}
.door .ic svg{width:24px;height:24px}
.door h3{font-size:1.05rem;margin-bottom:7px}
.door p{color:var(--muted);font-size:.91rem}
.door p b{color:#fff}
.sync{margin-top:16px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px;text-align:center;
  border:1px dashed var(--line2);border-radius:var(--r);padding:20px;color:var(--muted);font-weight:600}
.sync b{color:#fff}
.sync .pill{font-family:"JetBrains Mono",monospace;font-size:.72rem;font-weight:700;letter-spacing:.14em;color:var(--neon);
  border:1px solid var(--line2);padding:6px 12px;border-radius:999px}

/* about stats */
.stats{display:grid;gap:16px;margin-top:8px}
@media(min-width:760px){.stats{grid-template-columns:repeat(4,1fr)}}
@media(max-width:759px){.stats{grid-template-columns:1fr 1fr}}
.stat{border-top:2px solid var(--neon);padding-top:16px}
.stat b{font-family:Sora,sans-serif;font-size:1.9rem;font-weight:800;display:block}
.stat span{color:var(--muted);font-size:.9rem}

/* faq + final + footer */
.faq{display:grid;gap:12px;max-width:820px}
details{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:0 20px}
summary{cursor:pointer;font-weight:700;padding:17px 0;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:14px;min-height:44px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-family:Sora,sans-serif;font-size:1.4rem;color:var(--neon);flex:none;line-height:1}
details[open] summary::after{content:"–"}
details p{color:var(--muted);font-size:.95rem;padding:0 0 18px}
details p b{color:#fff}
.final{position:relative;text-align:center;border-radius:28px;padding:54px 26px;overflow:hidden;border:1px solid var(--line2);
  background:radial-gradient(560px 300px at 50% -10%,rgba(47,212,255,.30),transparent 65%),linear-gradient(155deg,rgba(10,124,255,.22),rgba(47,212,255,.08))}
.final h2{font-size:clamp(1.85rem,5.5vw,2.75rem);font-weight:800;max-width:16em;margin-inline:auto}
.final p{color:var(--muted);margin:14px auto 28px;max-width:34em}
.final-cta{display:flex;flex-wrap:wrap;gap:12px;justify-content:center}
footer{border-top:1px solid var(--line);padding:48px 0 34px;margin-top:16px;position:relative;z-index:1}
.foot{display:grid;gap:32px}
@media(min-width:900px){.foot{grid-template-columns:1.5fr 1fr 1fr 1fr}}
.foot p{color:var(--faint);font-size:.9rem;margin-top:12px;max-width:27em}
.foot h4{font-family:"JetBrains Mono",monospace;font-size:.72rem;letter-spacing:.24em;color:var(--muted);margin:0 0 14px}
.foot a{display:block;color:var(--muted);font-size:.93rem;padding:6px 0;min-height:34px}
.foot a:hover{color:#fff}
.foot .contact-line{color:var(--muted);font-size:.93rem;padding:6px 0}
.foot .contact-line b{color:#fff}
.foot-bottom{display:flex;flex-wrap:wrap;gap:8px 22px;justify-content:space-between;border-top:1px solid rgba(140,190,255,.1);
  margin-top:36px;padding-top:20px;color:var(--faint);font-size:.85rem}
.cs-float{position:fixed;right:18px;z-index:55;display:inline-flex;align-items:center;gap:9px;
  bottom:calc(18px + max(env(safe-area-inset-bottom,0px),var(--bottom-padding,0px)));
  background:linear-gradient(92deg,var(--neon-deep),var(--neon));color:#02141f;font-weight:800;font-size:.9rem;
  padding:13px 19px;border-radius:999px;box-shadow:0 12px 34px rgba(47,212,255,.45);min-height:50px}
.cs-float svg{width:19px;height:19px}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
</style>
</head>
<body>

<header>
  <div class="wrap bar">
    <a class="logo" href="#atas" aria-label="PIN MEDIA AI">
      <span class="p"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M14 38V10h12.2a10 10 0 1 1 0 20H20v8z" fill="#fff"/><path d="M20 16.2v7.6h6a3.8 3.8 0 0 0 0-7.6z" fill="#087fd6"/><path d="m29.6 17.1 4.2 2.9-4.2 2.9z" fill="#b9f3ff"/><circle cx="37.5" cy="10.5" r="2.4" fill="#dff8ff"/></svg></span>
      <span>PIN MEDIA <span class="ai">AI</span><small>PINMEDIA.BIZ.ID</small></span>
    </a>
    <nav class="main" aria-label="Menu utama">
      <div class="nav-item">
        <button class="nav-btn" aria-expanded="false" aria-haspopup="true">Model AI
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="m5 9 7 7 7-7"/></svg></button>
        <div class="drop">
          <a href="#model" data-cat-link="video"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10.5 9.5 5 2.5-5 2.5v-5Z" fill="currentColor" stroke="none"/></svg></span>
            <span><b>Video AI</b><span>Kling, Omni Flash, Seedance, Wan, dan Grok untuk video sinematik sampai konten harian.</span></span></a>
          <a href="#model" data-cat-link="motion"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="13" cy="4.5" r="2"/><path d="M13 8v5l-3.5 6M13 13l3 3 1 4.5M9 10.5 13 8l3.5 2"/></svg></span>
            <span><b>Motion Karakter</b><span>Gerakkan karaktermu mengikuti referensi, wajah dan outfit tetap konsisten.</span></span></a>
          <a href="#model" data-cat-link="gambar"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="1.8"/><path d="m4 18 5.5-5.5 3.5 3.5L17 12l3 3"/></svg></span>
            <span><b>Gambar AI</b><span>Nano Banana Pro, GPT Image, dan Seedream untuk poster, thumbnail, dan feed.</span></span></a>
          <a href="#model" data-cat-link="alat"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/></svg></span>
            <span><b>Musik &amp; Alat</b><span>Suno, lipsync, upscale, dan Booster FYP untuk menyelesaikan kontenmu.</span></span></a>
        </div>
      </div>
      <div class="nav-item">
        <button class="nav-btn" aria-expanded="false" aria-haspopup="true">Fitur
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="m5 9 7 7 7-7"/></svg></button>
        <div class="drop">
          <a href="#dashboard"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="3" width="8" height="8" rx="2"/><rect x="13" y="3" width="8" height="8" rx="2"/><rect x="3" y="13" width="8" height="8" rx="2"/><rect x="13" y="13" width="8" height="8" rx="2"/></svg></span>
            <span><b>Studio &amp; Dashboard</b><span>Form generate, canvas hasil, library, dan saldo — semua dalam satu panel.</span></span></a>
          <a href="#galeri"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l2.2 5.3L20 9l-4.2 3.9L17 18.5 12 15.7 7 18.5l1.2-5.6L4 9l5.8-.7L12 3Z"/></svg></span>
            <span><b>Galeri Kreator</b><span>Template siap pakai, dan royalti 80% untuk kreator yang menjual resepnya.</span></span></a>
          <a href="#aplikasi"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M10.5 5h3"/></svg></span>
            <span><b>Satu Akun, Banyak Pintu</b><span>Bot Telegram, web, APK Android, dan PWA iOS dengan saldo yang sama.</span></span></a>
        </div>
      </div>
      <div class="nav-item">
        <button class="nav-btn" aria-expanded="false" aria-haspopup="true">Harga
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="m5 9 7 7 7-7"/></svg></button>
        <div class="drop">
          <a href="#harga"><span class="ic"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M13 2 4.5 13.5H11L9.5 22 19 10h-6.5L13 2Z"/></svg></span>
            <span><b>Kredit Reguler</b><span>1 kredit = Rp1. Isi mulai Rp5.000 via QRIS (segera hadir), aktif 180 hari, tanpa langganan wajib.</span></span></a>
          <a href="#harga"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M3 10h18"/></svg></span>
            <span><b>Paket Bulanan</b><span>Creator Rp75rb, Pro Rp299rb, Ultra Rp500rb — bonus kredit untuk yang produksi rutin.</span></span></a>
        </div>
      </div>
      <div class="nav-item">
        <button class="nav-btn" aria-expanded="false" aria-haspopup="true">Info
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="m5 9 7 7 7-7"/></svg></button>
        <div class="drop">
          <a href="#mulai"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></span>
            <span><b>Cara Mulai</b><span>Tiga langkah dari daftar sampai hasil pertama, semua bisa dari HP.</span></span></a>
          <a href="#faq"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M9.5 9.3A2.6 2.6 0 1 1 12 12.4V14M12 17.2v.1"/></svg></span>
            <span><b>Tanya Jawab</b><span>Kredit, pembayaran QRIS (segera hadir), kegagalan generate, dan saldo antar aplikasi.</span></span></a>
          <a href="#tentang"><span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-3.6 4.5-5.4 8-5.4s6.5 1.8 8 5.4"/></svg></span>
            <span><b>Tentang PIN MEDIA</b><span>Studio AI untuk kreator Indonesia, satu akun dan satu saldo.</span></span></a>
        </div>
      </div>
    </nav>
    <div class="head-cta">
      <a class="btn btn-ghost btn-sm" href="#studio-web" data-open-auth="masuk">Masuk</a>
      <a class="btn btn-white btn-sm" href="#studio-web" data-open-auth="daftar">Mulai Gratis</a>
      <button class="burger" id="burger" aria-label="Buka menu" aria-expanded="false">
        <svg viewBox="0 0 24 24" fill="none" stroke-width="2.2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      </button>
    </div>
  </div>
</header>

<div class="drawer" id="drawer" aria-hidden="true">
  <div class="scrim" id="drawerScrim"></div>
  <div class="sheet" role="dialog" aria-label="Menu">
    <div class="drawer-head">
      <a class="logo" href="#atas"><span class="p"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M14 38V10h12.2a10 10 0 1 1 0 20H20v8z" fill="#fff"/><path d="M20 16.2v7.6h6a3.8 3.8 0 0 0 0-7.6z" fill="#087fd6"/><path d="m29.6 17.1 4.2 2.9-4.2 2.9z" fill="#b9f3ff"/><circle cx="37.5" cy="10.5" r="2.4" fill="#dff8ff"/></svg></span><span>PIN MEDIA <span class="ai">AI</span><small>PINMEDIA.BIZ.ID</small></span></a>
      <button class="burger" id="drawerClose" aria-label="Tutup menu">
        <svg viewBox="0 0 24 24" fill="none" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6 6 18"/></svg>
      </button>
    </div>
    <nav aria-label="Menu mobile">
      <h5>MODEL AI</h5>
      <a href="#model" data-cat-link="video">Video AI <small>mulai 380 kredit</small></a>
      <a href="#model" data-cat-link="motion">Motion Karakter <small>mulai 380 kredit</small></a>
      <a href="#model" data-cat-link="gambar">Gambar AI <small>mulai 250 kredit</small></a>
      <a href="#model" data-cat-link="alat">Musik &amp; Alat <small>Suno · lipsync</small></a>
      <h5>FITUR</h5>
      <a href="#dashboard">Studio &amp; Dashboard</a>
      <a href="#galeri">Galeri Kreator <small>royalti 80%</small></a>
      <a href="#aplikasi">Aplikasi</a>
      <h5>HARGA &amp; INFO</h5>
      <a href="#harga">Harga &amp; Paket <small>mulai Rp5.000</small></a>
      <a href="#mulai">Cara Mulai</a>
      <a href="#faq">Tanya Jawab</a>
      <a href="#tentang">Tentang</a>
    </nav>
    <div class="drawer-foot">
      <a class="btn btn-white" href="#studio-web" data-open-auth="daftar">Mulai Gratis</a>
      <a class="btn btn-ghost" href="#studio-web" data-open-auth="masuk">Masuk / Daftar</a>
    </div>
  </div>
</div>

<main id="atas">

  <!-- HERO -->
  <div class="hero">
    <div class="wrap hero-grid">
      <div>
        <span class="eyebrow"><i></i>STUDIO AI UNTUK KREATOR INDONESIA</span>
        <h1>Video &amp; gambar AI, satu studio untuk semua <span class="accent">idemu</span>.</h1>
        <p class="sub">Puluhan model AI video, gambar, musik, dan motion karakter berkumpul dalam <b>satu akun</b>. Bayar pakai kredit seperlunya — <b>tanpa langganan wajib</b>, tanpa ribet.</p>

        <div class="actionbox">
          <label for="heroPrompt">MAU BUAT APA HARI INI?</label>
          <textarea id="heroPrompt" rows="2">Kreator muda di studio neon blue, kamera mendekat perlahan, cahaya biru menyapu wajah, sinematik</textarea>
          <div class="goal-row" id="goalRow" role="group" aria-label="Pilih tujuan konten">
            <button class="goal on" type="button" data-cost="380" data-model="KLING 4.0 · 16:9"
              data-prompt="Kreator muda di studio neon blue, kamera mendekat perlahan, cahaya biru menyapu wajah, sinematik">Video sinematik</button>
            <button class="goal" type="button" data-cost="380" data-model="OMNI FLASH · 9:16"
              data-prompt="Outfit harian berubah jadi video try-on singkat, hook kuat di detik pertama, format vertikal">Konten jualan</button>
            <button class="goal" type="button" data-cost="380" data-model="MOTION CONTROL · 9:16"
              data-prompt="Karakter mengikuti gerakan dance referensi, wajah dan outfit tetap konsisten">Motion karakter</button>
            <button class="goal" type="button" data-cost="250" data-model="NANO BANANA PRO · 1:1"
              data-prompt="Poster promo produk dengan teks besar yang terbaca jelas, latar neon blue gelap">Gambar &amp; poster</button>
          </div>
          <div class="action-foot">
            <a class="btn btn-neon" href="#studio-web" data-open-auth="daftar">Generate di Web</a>
            <p class="est">Estimasi mulai<b id="heroEst">380 kredit · ± Rp380</b></p>
          </div>
        </div>

        <div class="trust">
          <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><path d="M14 14h3v3h-3zM21 14v.01M14 21v.01M21 21v.01"/></svg>Top-up QRIS mulai Rp5.000 (segera hadir)</span>
          <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>Kredit aktif 180 hari</span>
          <span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 3-6.7"/><path d="M3 4v5h5"/></svg>Kredit kembali jika gagal</span>
        </div>
        <p class="hero-note">Bot resmi kami: <a href="https://t.me/pinmediaai_bot" target="_blank" rel="noopener">@pinmediaai_bot</a> — saldo yang sama juga berlaku di web &amp; aplikasi.</p>
      </div>

      <div class="studio" aria-label="Pratinjau studio generate">
        <div class="studio-top">
          <span class="dot" style="background:#ff5f57"></span>
          <span class="dot" style="background:#febc2e"></span>
          <span class="dot" style="background:#28c840"></span>
          <span class="title">STUDIO · PIN MEDIA AI</span>
          <span class="balance">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13 2 4.5 13.5H11L9.5 22 19 10h-6.5L13 2Z"/></svg>
            <span id="balanceNum">12.500</span></span>
        </div>
        <div class="canvas">
          <span class="play"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5-13-7.5Z"/></svg></span>
          <span class="canvas-tag" id="canvasModel">KLING 4.0 · 16:9</span>
          <span class="canvas-tag r">1080p</span>
        </div>
        <div class="prompt-view"><span id="promptView">Kreator muda di studio neon blue, kamera mendekat perlahan, cahaya biru menyapu wajah, sinematik</span><span class="caret"></span></div>
        <div class="chips" id="modelChips" role="group" aria-label="Pilih model contoh">
          <button class="chip on" type="button" data-model="KLING 4.0 · 16:9" data-cost="380">Kling 4.0</button>
          <button class="chip" type="button" data-model="OMNI FLASH · 9:16" data-cost="380">Omni Flash</button>
          <button class="chip" type="button" data-model="SEEDANCE 2.5 · 9:16" data-cost="380">Seedance 2.5</button>
          <button class="chip" type="button" data-model="NANO BANANA PRO · 1:1" data-cost="250">Nano Banana Pro</button>
        </div>
        <div class="studio-row">
          <button class="btn btn-neon" id="genBtn" type="button">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13 2 4.5 13.5H11L9.5 22 19 10h-6.5L13 2Z"/></svg>
            Generate</button>
          <p class="est">Biaya mulai<b id="genCost">380 kredit</b></p>
        </div>
        <div class="progress" id="genProgress"><i></i></div>
        <p class="gen-status" id="genStatus" role="status"></p>
      </div>
    </div>
  </div>

  <!-- KATALOG MODEL -->
  <section id="model" style="padding-top:26px">
    <div class="wrap">
      <div class="sec-head">
        <p class="sec-kicker">KATALOG MODEL</p>
        <h2>Satu akun, puluhan mesin <span class="accent">kreatif</span>.</h2>
        <p>Tidak perlu daftar dan bayar di banyak tempat. Pilih model sesuai kebutuhan kontenmu — semua memakai saldo kredit yang sama, dan harga tampil sebelum kamu generate.</p>
      </div>
      <div class="cat-bar">
        <div class="tabs" id="tabs" role="group" aria-label="Filter kategori model"></div>
        <div class="tier-toggle" id="tierToggle" role="group" aria-label="Mode harga">
          <button type="button" class="on" data-tier="ekonomis">Ekonomis</button>
          <button type="button" data-tier="semua">Semua Model</button>
        </div>
      </div>
      <div class="grid c2 c3" id="modelGrid"></div>
      <p class="cat-note" id="catNote"></p>
    </div>
  </section>

  <!-- CARA MULAI -->
  <section id="mulai" class="alt">
    <div class="wrap">
      <div class="sec-head">
        <p class="sec-kicker">CARA MULAI</p>
        <h2>Tiga langkah, langsung <span class="accent">berkarya</span>.</h2>
        <p>Dari daftar sampai hasil pertama hanya butuh beberapa menit — semuanya bisa dari HP.</p>
      </div>
      <div class="steps">
        <article class="step">
          <span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-3.6 4.5-5.4 8-5.4s6.5 1.8 8 5.4"/></svg></span>
          <h3>Daftar gratis</h3>
          <p>Buat akun dengan cara yang paling nyaman. Tidak punya Telegram? Tetap bisa masuk dan berkarya.</p>
          <div class="login-row"><span>Google</span><span>Email</span><span>Telegram</span></div>
        </article>
        <article class="step">
          <span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><path d="M14 14h3v3h-3zM21 14v.01M14 21v.01M21 21v.01"/></svg></span>
          <h3>Isi kredit via QRIS (segera hadir)</h3>
          <p>Mulai dari <b>Rp5.000</b> saja. Pembayaran QRIS otomatis sedang disiapkan (segera hadir); untuk sekarang isi kredit lewat admin PIN MEDIA.</p>
        </article>
        <article class="step">
          <span class="ic"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M13 2 4.5 13.5H11L9.5 22 19 10h-6.5L13 2Z"/></svg></span>
          <h3>Generate di studio</h3>
          <p>Tulis prompt atau unggah foto, pilih model, tekan generate. Hasil siap diunduh dan diposting ke platform favoritmu.</p>
        </article>
      </div>
    </div>
  </section>

  <!-- HARGA -->
  <section id="harga">
    <div class="wrap">
      <div class="sec-head">
        <p class="sec-kicker">HARGA</p>
        <h2>Jujur dan sederhana: <span class="accent">1 kredit = Rp1</span>.</h2>
        <p>Tidak ada konversi membingungkan. Kredit yang kamu beli adalah rupiah yang kamu pakai, dan masa aktifnya 180 hari.</p>
      </div>

      <div class="price-hero">
        <div>
          <div class="credit-card">
            <p class="big">Isi mulai <span class="accent">Rp5.000</span>,<br>pakai seperlunya.</p>
            <p>Tanpa langganan wajib dan tanpa komitmen bulanan. Kalau proses generate gagal dari sisi sistem, <b>kreditmu kembali utuh</b> — kamu hanya membayar hasil yang benar-benar jadi.</p>
          </div>
          <div class="examples">
            <div class="ex">
              <p class="lbl">Video ekonomis</p>
              <p class="val">380 <small>kredit</small></p>
              <p>± Rp380 per video — cukup untuk konten harian.</p>
            </div>
            <div class="ex">
              <p class="lbl">Gambar AI</p>
              <p class="val">250 <small>kredit</small></p>
              <p>± Rp250 per gambar untuk thumbnail &amp; feed.</p>
            </div>
          </div>
        </div>

        <div class="calc">
          <h3>Hitung kebutuhanmu</h3>
          <p class="hint">Geser untuk memperkirakan kredit sebulan dengan harga ekonomis.</p>
          <div class="calc-row">
            <label for="vidRange">Video ekonomis / bulan <output id="vidOut">30 video</output></label>
            <input type="range" id="vidRange" min="0" max="300" step="5" value="30">
          </div>
          <div class="calc-row">
            <label for="imgRange">Gambar AI / bulan <output id="imgOut">20 gambar</output></label>
            <input type="range" id="imgRange" min="0" max="300" step="5" value="20">
          </div>
          <div class="calc-total">
            <div>
              <p class="t">Perkiraan kredit</p>
              <p class="n" id="calcTotal">16.400 <small>kredit</small></p>
            </div>
            <p class="t" id="calcRupiah">= Rp16.400 / bulan</p>
          </div>
        </div>
      </div>

      <div class="plans">
        <article class="plan">
          <p class="name">CREATOR</p>
          <p class="price">Rp75rb<small> / bulan</small></p>
          <p class="for">Untuk kreator yang posting tiap hari dan ingin biaya lebih ringan.</p>
          <ul>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span><b>Bonus kredit</b> paket aktif 30 hari</span></li>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span>Akses semua model video &amp; gambar</span></li>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span>Galeri template siap pakai</span></li>
          </ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Pilih Creator</a>
        </article>
        <article class="plan pop">
          <span class="pop-tag">PALING DIPILIH</span>
          <p class="name">PRO</p>
          <p class="price">Rp299rb<small> / bulan</small></p>
          <p class="for">Untuk kreator serius dan pemilik brand yang produksi konten terus-menerus.</p>
          <ul>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span><b>Bonus kredit lebih besar</b>, aktif 30 hari</span></li>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span>Model premium &amp; motion karakter</span></li>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span>Antrean generate prioritas</span></li>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span>Gudang prompt &amp; riwayat aset lengkap</span></li>
          </ul>
          <a class="btn btn-neon" href="#studio-web" data-open-auth="daftar">Pilih Pro</a>
        </article>
        <article class="plan">
          <p class="name">ULTRA</p>
          <p class="price">Rp500rb<small> / bulan</small></p>
          <p class="for">Untuk studio, agensi, dan tim yang generate dalam volume besar.</p>
          <ul>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span><b>Bonus kredit terbesar</b>, aktif 30 hari</span></li>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span>Semua model, termasuk yang terbaru</span></li>
            <li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5 9.5 18 20 6.5"/></svg><span>Prioritas antrean tertinggi</span></li>
          </ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Pilih Ultra</a>
        </article>
      </div>
      <p class="price-note">Langganan bersifat <b>opsional</b> — tanpa paket pun kamu tetap bisa top-up kredit reguler mulai Rp5.000 via QRIS (segera hadir).</p>
    </div>
  </section>

  <!-- GALERI KREATOR -->
  <section id="galeri" class="alt">
    <div class="wrap">
      <div class="sec-head">
        <p class="sec-kicker">GALERI KREATOR</p>
        <h2>Tidak jago prompt? Pakai <span class="accent">template</span> saja.</h2>
        <p>Template menyimpan resep lengkapnya — prompt, model, dan gaya. Kamu cukup isi foto atau teksmu, hasilnya mengikuti gaya contohnya.</p>
      </div>
      <div class="grid c2 c4">
        <article class="tpl">
          <div class="art a1"><a class="use" href="#studio-web" data-open-auth="daftar">Pakai Template</a></div>
          <div class="body">
            <h3>Try-On Outfit</h3>
            <p>Foto outfit berubah jadi video peragaan singkat yang siap untuk spill produk.</p>
            <div class="meta"><span>Video · 9:16</span><b>mulai 380 kredit</b></div>
          </div>
        </article>
        <article class="tpl">
          <div class="art a2"><a class="use" href="#studio-web" data-open-auth="daftar">Pakai Template</a></div>
          <div class="body">
            <h3>Greeting Ucapan</h3>
            <p>Karakter menyapa dengan teks ucapanmu — untuk ulang tahun, promo, dan pengumuman.</p>
            <div class="meta"><span>Motion · 9:16</span><b>mulai 380 kredit</b></div>
          </div>
        </article>
        <article class="tpl">
          <div class="art a3"><a class="use" href="#studio-web" data-open-auth="daftar">Pakai Template</a></div>
          <div class="body">
            <h3>Jualan Produk</h3>
            <p>Foto produk jadi iklan bergerak dengan hook di detik pertama.</p>
            <div class="meta"><span>Video · 9:16</span><b>mulai 380 kredit</b></div>
          </div>
        </article>
        <article class="tpl">
          <div class="art a4"><a class="use" href="#studio-web" data-open-auth="daftar">Pakai Template</a></div>
          <div class="body">
            <h3>Drama Pendek</h3>
            <p>Adegan sinematik singkat dengan karakter konsisten untuk serial kontenmu.</p>
            <div class="meta"><span>Video · 16:9</span><b>mulai 380 kredit</b></div>
          </div>
        </article>
      </div>

      <div class="royalty">
        <p class="pct">80%</p>
        <div>
          <h3>Punya resep yang laku? Jual di galeri kami.</h3>
          <p>Unggah template buatanmu dan terima <b>royalti 80%</b> setiap kali template itu dipakai pengguna lain — tercatat otomatis dan masuk ke saldomu.</p>
        </div>
        <a class="btn btn-white" href="#studio-web" data-open-auth="daftar">Jadi Kreator</a>
      </div>
    </div>
  </section>

  <!-- PRATINJAU DASHBOARD -->
  <section id="dashboard">
    <div class="wrap">
      <div class="sec-head">
        <p class="sec-kicker">DI DALAM STUDIO</p>
        <h2>Panel kerja yang <span class="accent">rapi</span>, harga selalu terlihat.</h2>
        <p>Pratinjau tampilan dashboard PIN MEDIA AI: menu berkelompok, saldo kredit di atas, dan estimasi biaya sebelum kamu menekan generate. Ketuk menu di kiri untuk melihat isinya.</p>
      </div>

      <div class="dash" aria-label="Pratinjau dashboard">
        <div class="dash-top">
          <span class="dot" style="background:#ff5f57"></span>
          <span class="dot" style="background:#febc2e"></span>
          <span class="dot" style="background:#28c840"></span>
          <span class="title" id="dashTitle">BERANDA · DASHBOARD</span>
          <span class="spacer"></span>
          <button class="wallet" id="walletBtn" type="button" aria-expanded="false">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13 2 4.5 13.5H11L9.5 22 19 10h-6.5L13 2Z"/></svg>
            12.500 kredit</button>
          <span class="avatar" aria-hidden="true">P</span>
        </div>
        <div class="wallet-pop" id="walletPop">
          <div class="w"><span>Dompet generate — untuk membuat konten</span><b>12.500 kredit</b></div>
          <div class="w"><span>Dompet kreator — royalti template galeri</span><b>0 kredit</b></div>
        </div>
        <div class="dash-body">
          <aside class="side" aria-label="Menu dashboard">
            <h5>WORKSPACE</h5>
            <button class="side-btn on" type="button" data-panel="home" data-title="BERANDA · DASHBOARD">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 11 12 4l8 7v9h-5.5v-5.5h-5V20H4v-9Z"/></svg>Beranda</button>
            <button class="side-btn" type="button" data-panel="studio" data-title="STUDIO · GENERATE">
              <svg viewBox="0 0 24 24" fill="currentColor"><path d="M13 2 4.5 13.5H11L9.5 22 19 10h-6.5L13 2Z"/></svg>Studio<span class="bdg">BARU</span></button>
            <button class="side-btn" type="button" data-panel="library" data-title="LIBRARY · ASET &amp; RIWAYAT">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="1.8"/><path d="m4 18 5.5-5.5 3.5 3.5L17 12l3 3"/></svg>Library</button>
            <h5>TOOLS</h5>
            <button class="side-btn" type="button" data-panel="tools" data-title="TOOLS · WORKFLOW">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.5 6.5a4 4 0 0 1 5.6-3.7l-3 3 1.4 2.8 3.4-.6a4 4 0 0 1-5.3 4.2L8 20.8a2 2 0 0 1-2.8-2.8l8.6-8.6a4 4 0 0 1 .7-2.9Z"/></svg>Tools Workflow</button>
            <button class="side-btn" type="button" data-panel="galeri" data-title="GALERI KREATOR">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l2.2 5.3L20 9l-4.2 3.9L17 18.5 12 15.7 7 18.5l1.2-5.6L4 9l5.8-.7L12 3Z"/></svg>Galeri Kreator<span class="bdg">80%</span></button>
            <h5>MONETISASI</h5>
            <button class="side-btn" type="button" data-panel="uang" data-title="TOP UP &amp; PAKET">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M3 10h18"/></svg>Top Up &amp; Paket</button>
            <button class="side-btn" type="button" data-panel="afiliasi" data-title="AFILIASI">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="6" cy="12" r="3"/><circle cx="18" cy="6" r="3"/><circle cx="18" cy="18" r="3"/><path d="m8.6 10.6 6.8-3.2M8.6 13.4l6.8 3.2"/></svg>Afiliasi</button>
            <h5>AKUN</h5>
            <button class="side-btn" type="button" data-panel="profil" data-title="PROFIL &amp; PENGATURAN">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-3.6 4.5-5.4 8-5.4s6.5 1.8 8 5.4"/></svg>Profil</button>
            <div class="side-foot">
              <a class="btn btn-ghost btn-sm" href="https://t.me/pinmediaai_bot" target="_blank" rel="noopener">Hubungkan Telegram</a>
            </div>
          </aside>

          <div class="dash-main">
            <div class="dash-panel on" data-panel="home">
              <h3>Beranda</h3>
              <p class="lede">Katalog model dengan filter kategori dan mode Ekonomis — harga kredit tampil di setiap kartu sebelum kamu memakai.</p>
              <div class="mini-grid">
                <div class="mini"><b>Kling 4.0</b><p>Video sinematik generasi terbaru, gerak halus, detail tajam.</p>
                  <div class="row"><span>Video · TERBARU</span><b>mulai 380 kredit</b></div></div>
                <div class="mini"><b>Omni Flash</b><p>Generate super cepat untuk konten harian.</p>
                  <div class="row"><span>Video · EKONOMIS</span><b>mulai 380 kredit</b></div></div>
                <div class="mini"><b>Nano Banana Pro</b><p>Gambar detail tinggi, teks terbaca jelas.</p>
                  <div class="row"><span>Gambar · POPULER</span><b>mulai 250 kredit</b></div></div>
                <div class="mini"><b>Motion Control</b><p>Karakter mengikuti gerakan referensi, tetap konsisten.</p>
                  <div class="row"><span>Motion · KARAKTER</span><b>mulai 380 kredit</b></div></div>
              </div>
            </div>

            <div class="dash-panel" data-panel="studio">
              <h3>Studio Generate</h3>
              <p class="lede">Form di kiri, canvas hasil di kanan. Estimasi biaya selalu tampil di atas tombol generate — tidak ada potongan kejutan.</p>
              <div class="studio-split">
                <div>
                  <div class="field">
                    <label for="dashModel">Model</label>
                    <select id="dashModel">
                      <option value="380">Kling 4.0 — mulai 380 kredit</option>
                      <option value="380">Omni Flash — mulai 380 kredit</option>
                      <option value="380">Seedance 2.5 — mulai 380 kredit</option>
                      <option value="380">Motion Control — mulai 380 kredit</option>
                      <option value="250">Nano Banana Pro — mulai 250 kredit</option>
                    </select>
                  </div>
                  <div class="field">
                    <label for="dashPrompt">Prompt</label>
                    <textarea id="dashPrompt">Kreator muda di studio neon blue, kamera mendekat perlahan, sinematik</textarea>
                  </div>
                  <div class="cost-line"><span>Estimasi biaya</span><b id="dashCost">380 kredit · ± Rp380</b></div>
                  <a class="btn btn-neon" style="width:100%" href="#studio-web" data-open-auth="daftar">Generate di Studio Web</a>
                </div>
                <div class="result-canvas">
                  <div><b>Canvas hasil</b>Hasil generate tampil di sini, lengkap dengan riwayat strip di bawahnya untuk diunduh atau dikirim ke Telegram.</div>
                </div>
              </div>
            </div>

            <div class="dash-panel" data-panel="library">
              <h3>Library</h3>
              <p class="lede">Riwayat, aset, dan gudang prompt dalam satu tempat — cari dengan kata kunci, pakai lagi kapan pun.</p>
              <div class="lib-search">
                <input type="text" id="libSearch" placeholder="Cari aset atau prompt… (mis. outfit, ucapan, drama)" aria-label="Cari di library">
              </div>
              <div class="mini-grid" id="libGrid">
                <div class="mini" data-name="try-on outfit video spill produk"><b>Try-On Outfit</b><p>Template video peragaan outfit.</p>
                  <div class="row"><span>Galeri Kreator</span><b>mulai 380 kredit</b></div></div>
                <div class="mini" data-name="greeting ucapan karakter menyapa"><b>Greeting Ucapan</b><p>Karakter menyapa dengan teks ucapanmu.</p>
                  <div class="row"><span>Galeri Kreator</span><b>mulai 380 kredit</b></div></div>
                <div class="mini" data-name="jualan produk iklan hook"><b>Jualan Produk</b><p>Foto produk jadi iklan bergerak.</p>
                  <div class="row"><span>Galeri Kreator</span><b>mulai 380 kredit</b></div></div>
                <div class="mini" data-name="drama pendek sinematik serial"><b>Drama Pendek</b><p>Adegan sinematik, karakter konsisten.</p>
                  <div class="row"><span>Galeri Kreator</span><b>mulai 380 kredit</b></div></div>
              </div>
              <div class="empty" id="libEmpty">
                <b>Tidak ketemu</b>
                Coba kata kunci lain, atau mulai dari template di galeri kreator.
                <div style="margin-top:14px"><a class="btn btn-ghost btn-sm" href="#galeri">Lihat Galeri</a></div>
              </div>
            </div>

            <div class="dash-panel" data-panel="tools">
              <h3>Tools Workflow</h3>
              <p class="lede">Wizard bernomor untuk pekerjaan bertahap — biaya tiap langkah tampil sebelum kamu menjalankannya.</p>
              <div class="mini-grid">
                <div class="mini"><b>01 · Siapkan bahan</b><p>Unggah foto atau tulis prompt awalmu.</p>
                  <div class="row"><span>Langkah 1</span><b>gratis</b></div></div>
                <div class="mini"><b>02 · Generate</b><p>Pilih model video, gambar, atau motion karakter.</p>
                  <div class="row"><span>Langkah 2</span><b>mulai 250 kredit</b></div></div>
                <div class="mini"><b>03 · Sempurnakan</b><p>Lipsync, upscale, atau tambah musik Suno.</p>
                  <div class="row"><span>Langkah 3</span><b>harga per proses</b></div></div>
                <div class="mini"><b>04 · Posting</b><p>Unduh hasil atau kirim langsung ke Telegram.</p>
                  <div class="row"><span>Langkah 4</span><b>gratis</b></div></div>
              </div>
            </div>

            <div class="dash-panel" data-panel="galeri">
              <h3>Galeri Kreator</h3>
              <p class="lede">Pakai template orang lain untuk hasil cepat, atau jual resepmu dan terima royalti 80% setiap kali dipakai.</p>
              <div class="mini-grid">
                <div class="mini"><b>Pakai template</b><p>Isi foto atau teksmu, gaya mengikuti contohnya.</p>
                  <div class="row"><span>Try-On · Greeting · Jualan · Drama</span><b>mulai 380 kredit</b></div></div>
                <div class="mini"><b>Jual template</b><p>Royalty tercatat otomatis masuk dompet kreator.</p>
                  <div class="row"><span>Royalti kreator</span><b>80%</b></div></div>
              </div>
            </div>

            <div class="dash-panel" data-panel="uang">
              <h3>Top Up &amp; Paket</h3>
              <p class="lede">Kartu nominal top-up QRIS (segera hadir), paket bulanan opsional, dan tabel harga model yang transparan.</p>
              <div class="mini-grid">
                <div class="mini"><b>Kredit reguler</b><p>1 kredit = Rp1, aktif 180 hari, tanpa langganan wajib.</p>
                  <div class="row"><span>Top-up QRIS (segera hadir)</span><b>mulai Rp5.000</b></div></div>
                <div class="mini"><b>Paket bulanan</b><p>Creator, Pro, dan Ultra dengan bonus kredit 30 hari.</p>
                  <div class="row"><span>Opsional</span><b>Rp75rb – Rp500rb</b></div></div>
                <div class="mini"><b>Video ekonomis</b><p>Harga mulai per generate video.</p>
                  <div class="row"><span>Per video</span><b>380 kredit</b></div></div>
                <div class="mini"><b>Gambar AI</b><p>Harga mulai per generate gambar.</p>
                  <div class="row"><span>Per gambar</span><b>250 kredit</b></div></div>
              </div>
            </div>

            <div class="dash-panel" data-panel="afiliasi">
              <h3>Afiliasi</h3>
              <p class="lede">Bagikan PIN MEDIA AI ke sesama kreator dan pantau hasil ajakanmu dari satu halaman.</p>
              <div class="mini-grid">
                <div class="mini"><b>Link afiliasimu</b><p>Tersedia di dashboard setelah kamu masuk — salin dan bagikan ke audiensmu.</p>
                  <div class="row"><span>Status</span><b>setelah masuk</b></div></div>
                <div class="mini"><b>Statistik</b><p>Klik, pendaftaran, dan komisi tercatat di halaman ini.</p>
                  <div class="row"><span>Pencatatan</span><b>otomatis</b></div></div>
              </div>
            </div>

            <div class="dash-panel" data-panel="profil">
              <h3>Profil</h3>
              <p class="lede">Satu akun untuk bot Telegram, web, APK Android, dan PWA iOS — saldo, riwayat, dan aset ikut ke mana pun kamu masuk.</p>
              <div class="mini-grid">
                <div class="mini"><b>Metode masuk</b><p>Google, email OTP, atau Telegram — tanpa password.</p>
                  <div class="row"><span>Keamanan</span><b>tanpa password</b></div></div>
                <div class="mini"><b>Saldo tersinkron</b><p>Top-up di bot, pakai di aplikasi. Satu saldo yang sama.</p>
                  <div class="row"><span>Sinkron</span><b>otomatis</b></div></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- MASUK / DAFTAR -->
  <section id="masuk" class="alt">
    <div class="wrap">
      <div class="sec-head">
        <p class="sec-kicker">MASUK / DAFTAR</p>
        <h2>Daftar &amp; masuk <span class="accent">langsung di web</span>.</h2>
        <p>Buat akun dengan email dan password, lalu generate dari Studio Web. Punya saldo di bot? Masuk pakai kode bot agar saldonya terbawa.</p>
      </div>

      <div class="auth">
        <div class="auth-visual">
          <span class="eyebrow"><i></i>PIN MEDIA AI · PINMEDIA.BIZ.ID</span>
          <h3 style="margin-top:18px">Studio AI untuk kreator <span class="accent">Indonesia</span>.</h3>
          <p>Video, gambar, musik, dan motion karakter dalam satu akun — bayar kredit seperlunya via QRIS (segera hadir).</p>
          <div class="trust">
            <span>Top-up QRIS mulai Rp5.000 (segera hadir)</span>
            <span>Kredit aktif 180 hari</span>
            <span>Kredit kembali jika gagal</span>
          </div>
        </div>
        <div class="auth-card">
          <div class="seg" id="authSeg" role="tablist" aria-label="Masuk atau daftar">
            <button type="button" class="on" data-mode="masuk" role="tab" aria-selected="true">Masuk</button>
            <button type="button" data-mode="daftar" role="tab" aria-selected="false">Daftar</button>
          </div>
          <h3 id="authTitle">Selamat datang kembali</h3>
          <p class="lede" id="authLede">Masuk untuk melanjutkan generate dengan saldo kreditmu.</p>
          <button class="btn btn-google" id="googleBtn" type="button"><span id="googleLbl">Masuk dengan Email</span></button>
          <div class="or">atau</div>
          <button class="btn btn-ghost otp-toggle" id="otpToggle" type="button" aria-expanded="false">Belum punya akun? Daftar gratis</button>
          <form class="otp-box" id="otpForm">
            <div class="field" style="margin-top:2px">
              <label for="otpEmail">Alamat email</label>
              <input type="text" id="otpEmail" inputmode="email" autocomplete="email" placeholder="nama@email.com">
            </div>
            <button class="btn btn-neon" style="width:100%" type="submit" id="otpSubmit">Kirim Kode OTP</button>
          </form>
          <p class="auth-note" id="authNote" role="status"></p>
          <p class="micro">Password tersimpan ter-hash, tidak pernah tampil di halaman.<br>
            Dengan melanjutkan, kamu menyetujui <a href="#faq">Syarat &amp; Ketentuan</a> dan <a href="#faq">Kebijakan Privasi</a> PIN MEDIA AI.</p>
        </div>
      </div>
    </div>
  </section>

  <!--STUDIO-->

  <!-- APLIKASI -->
  <section id="aplikasi">
    <div class="wrap">
      <div class="sec-head">
        <p class="sec-kicker">SATU AKUN, BANYAK PINTU</p>
        <h2>Berkarya dari <span class="accent">mana saja</span>.</h2>
        <p>Mulai dari pintu yang paling dekat denganmu — semuanya terhubung ke akun dan saldo yang sama.</p>
      </div>
      <div class="doors">
        <article class="door">
          <span class="ic"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M21.9 4.4 19 19.1c-.2 1-.8 1.2-1.7.8l-4.6-3.4-2.2 2.1c-.3.3-.5.5-1 .5l.4-5.1L19 5.8c.4-.4-.1-.6-.6-.2L7 12.6 2.2 11.1c-1-.3-1-1 .2-1.5l18.8-7.2c.9-.3 1.6.2 1.4 1.6Z" transform="scale(.92)"/></svg></span>
          <h3>Bot Telegram</h3>
          <p>Generate langsung dari chat di <b>@pinmediaai_bot</b>, hasil terkirim ke percakapanmu.</p>
        </article>
        <article class="door">
          <span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3Z"/></svg></span>
          <h3>Web pinmedia.biz.id</h3>
          <p>Studio lengkap di browser HP atau komputer, tanpa perlu install apa pun.</p>
        </article>
        <article class="door">
          <span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12m0 0 4.5-4.5M12 15 7.5 10.5"/><path d="M4 17v2.5A1.5 1.5 0 0 0 5.5 21h13A1.5 1.5 0 0 0 20 19.5V17"/></svg></span>
          <h3>APK Android</h3>
          <p>Unduh aplikasi langsung dari web kami — pembayaran QRIS (segera hadir) tanpa potongan toko aplikasi.</p>
        </article>
        <article class="door">
          <span class="ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M10.5 5h3"/></svg></span>
          <h3>PWA iOS</h3>
          <p>Tambahkan ke layar utama iPhone dan rasakan pengalaman seperti aplikasi native.</p>
        </article>
      </div>
      <div class="sync">
        <span class="pill">SINKRON OTOMATIS</span>
        <span>Top-up di bot, pakai di aplikasi. <b>Satu akun, satu saldo</b> — riwayat, aset, dan komisi ikut ke mana pun kamu masuk.</span>
      </div>
    </div>
  </section>

  <!-- TENTANG -->
  <section id="tentang" class="alt" style="padding-top:54px">
    <div class="wrap">
      <div class="sec-head" style="max-width:52em">
        <p class="sec-kicker">TENTANG PIN MEDIA</p>
        <h2>Dibuat untuk kreator yang <span class="accent">ship</span> tiap hari.</h2>
        <p>PIN MEDIA AI mengumpulkan model video, gambar, musik, dan motion karakter ke dalam satu studio berbahasa Indonesia, dengan pembayaran lokal QRIS (segera hadir) dan harga kredit yang transparan: 1 kredit = Rp1, tampil sebelum generate, dan kembali utuh jika prosesnya gagal dari sisi sistem.</p>
      </div>
      <div class="stats">
        <div class="stat"><b>15</b><span>model &amp; alat dalam katalog</span></div>
        <div class="stat"><b>Rp5.000</b><span>top-up kredit minimum via QRIS (segera hadir)</span></div>
        <div class="stat"><b>180 hari</b><span>masa aktif kredit reguler</span></div>
        <div class="stat"><b>80%</b><span>royalti kreator template galeri</span></div>
      </div>
    </div>
  </section>

  <!-- FAQ -->
  <section id="faq">
    <div class="wrap">
      <div class="sec-head">
        <p class="sec-kicker">TANYA JAWAB</p>
        <h2>Sering <span class="accent">ditanyakan</span>.</h2>
      </div>
      <div class="faq">
        <details>
          <summary>Apakah harus berlangganan untuk memakai PIN MEDIA AI?</summary>
          <p>Tidak. Kamu bisa <b>top-up kredit reguler mulai Rp5.000</b> dan memakainya seperlunya. Paket Creator, Pro, dan Ultra hanya pilihan bagi yang ingin bonus kredit bulanan.</p>
        </details>
        <details>
          <summary>Berapa lama kredit saya berlaku?</summary>
          <p>Kredit reguler aktif selama <b>180 hari</b> sejak top-up. Bonus kredit dari paket langganan aktif 30 hari sesuai masa paketnya.</p>
        </details>
        <details>
          <summary>Bagaimana kalau generate gagal?</summary>
          <p>Kalau kegagalan berasal dari sistem, <b>kreditmu dikembalikan utuh</b> secara otomatis. Kamu tidak membayar untuk hasil yang tidak jadi.</p>
        </details>
        <details>
          <summary>Saya tidak punya Telegram, bisa daftar?</summary>
          <p>Bisa. Daftar dengan <b>Google atau email</b> di web, lalu top-up (QRIS segera hadir; sementara lewat admin) dan generate seperti biasa. Akun Telegram bisa dihubungkan kapan saja agar saldonya menyatu.</p>
        </details>
        <details>
          <summary>Bagaimana cara membayar?</summary>
          <p>Pembayaran <b>QRIS</b> sedang disiapkan (<b>segera hadir</b>) — nanti bisa dari e-wallet dan m-banking apa pun dan kredit masuk otomatis. Untuk sekarang isi kredit lewat admin PIN MEDIA.</p>
        </details>
        <details>
          <summary>Saldo di bot dan di aplikasi apakah sama?</summary>
          <p>Sama persis. Bot Telegram, web, APK Android, dan PWA iOS membaca <b>satu saldo yang sama</b>, termasuk riwayat generate dan asetmu.</p>
        </details>
      </div>
    </div>
  </section>

  <!-- CTA AKHIR -->
  <section style="padding-top:6px">
    <div class="wrap">
      <div class="final">
        <h2>Konten pertamamu tinggal <span class="accent">satu prompt</span> lagi.</h2>
        <p>Daftar gratis, isi kredit mulai Rp5.000 (QRIS segera hadir), dan buat video atau gambar AI pertamamu hari ini.</p>
        <div class="final-cta">
          <a class="btn btn-white btn-lg" href="#studio-web" data-open-auth="daftar">Mulai Gratis di Web</a>
          <a class="btn btn-ghost btn-lg" href="#model">Jelajahi Model</a>
        </div>
      </div>
    </div>
  </section>
</main>

<footer>
  <div class="wrap">
    <div class="foot">
      <div>
        <a class="logo" href="#atas"><span class="p"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M14 38V10h12.2a10 10 0 1 1 0 20H20v8z" fill="#fff"/><path d="M20 16.2v7.6h6a3.8 3.8 0 0 0 0-7.6z" fill="#087fd6"/><path d="m29.6 17.1 4.2 2.9-4.2 2.9z" fill="#b9f3ff"/><circle cx="37.5" cy="10.5" r="2.4" fill="#dff8ff"/></svg></span><span>PIN MEDIA <span class="ai">AI</span><small>PINMEDIA.BIZ.ID</small></span></a>
        <p>Studio AI untuk kreator Indonesia — video, gambar, musik, dan motion karakter dalam satu akun dan satu saldo kredit.</p>
      </div>
      <div>
        <h4>PRODUK</h4>
        <a href="#model">Katalog Model</a>
        <a href="#dashboard">Studio &amp; Dashboard</a>
        <a href="#harga">Harga &amp; Paket</a>
        <a href="#galeri">Galeri Kreator</a>
        <a href="#aplikasi">Aplikasi</a>
      </div>
      <div>
        <h4>KONTAK</h4>
        <p class="contact-line">Bot resmi<br><a href="https://t.me/pinmediaai_bot" target="_blank" rel="noopener" style="display:inline;padding:0"><b>@pinmediaai_bot</b></a></p>
        <p class="contact-line">Web<br><b>pinmedia.biz.id</b></p>
        <p class="contact-line">Bantuan lewat bot Telegram — sebutkan kendalamu, tim kami membalas dari sana.</p>
      </div>
      <div>
        <h4>LEGAL &amp; INFO</h4>
        <a href="#studio-web" data-open-auth="masuk">Masuk / Daftar</a>
        <a href="#mulai">Cara Mulai</a>
        <a href="#faq">Tanya Jawab</a>
        <a href="#faq">Syarat &amp; Ketentuan</a>
        <a href="#faq">Kebijakan Privasi</a>
        <a href="#faq">Aturan Konten</a>
      </div>
    </div>
    <div class="foot-bottom">
      <span>© 2026 PIN MEDIA AI · pinmedia.biz.id</span>
      <span>1 kredit = Rp1 · Top-up QRIS segera hadir · Kredit kembali jika gagal</span>
    </div>
  </div>
</footer>

<a class="cs-float" href="https://t.me/pinmediaai_bot" target="_blank" rel="noopener" aria-label="Hubungi bantuan lewat Telegram">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-8 8H4l2.3-2.9A8 8 0 1 1 21 12Z"/><path d="M8.5 11h7M8.5 14h4.5"/></svg>
  Bantuan</a>

<script>
(function(){
  "use strict";
  function fmt(n){return n.toLocaleString('id-ID');}

  /* ---------- dropdown navbar ---------- */
  var items=document.querySelectorAll('.nav-item');
  function closeDrops(except){
    items.forEach(function(it){
      if(it!==except){it.classList.remove('open');
        it.querySelector('.nav-btn').setAttribute('aria-expanded','false');}
    });
  }
  items.forEach(function(it){
    var btn=it.querySelector('.nav-btn');
    btn.addEventListener('click',function(e){
      e.stopPropagation();
      var willOpen=!it.classList.contains('open');
      closeDrops(it);
      it.classList.toggle('open',willOpen);
      btn.setAttribute('aria-expanded',willOpen?'true':'false');
    });
    it.addEventListener('mouseenter',function(){closeDrops(it);it.classList.add('open');btn.setAttribute('aria-expanded','true');});
    it.addEventListener('mouseleave',function(){it.classList.remove('open');btn.setAttribute('aria-expanded','false');});
    it.querySelectorAll('.drop a').forEach(function(a){
      a.addEventListener('click',function(){closeDrops(null);});
    });
  });
  document.addEventListener('click',function(){closeDrops(null);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape'){closeDrops(null);closeDrawer();}});

  /* ---------- drawer mobile ---------- */
  var drawer=document.getElementById('drawer'), burger=document.getElementById('burger');
  function openDrawer(){drawer.classList.add('open');drawer.setAttribute('aria-hidden','false');burger.setAttribute('aria-expanded','true');}
  function closeDrawer(){drawer.classList.remove('open');drawer.setAttribute('aria-hidden','true');burger.setAttribute('aria-expanded','false');}
  burger.addEventListener('click',openDrawer);
  document.getElementById('drawerClose').addEventListener('click',closeDrawer);
  document.getElementById('drawerScrim').addEventListener('click',closeDrawer);
  drawer.querySelectorAll('nav a, .drawer-foot a').forEach(function(a){a.addEventListener('click',closeDrawer);});

  /* ---------- katalog model ---------- */
  var ICONS={
    video:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="m10.5 9.5 5 2.5-5 2.5v-5Z" fill="currentColor" stroke="none"/></svg>',
    motion:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="13" cy="4.5" r="2"/><path d="M13 8v5l-3.5 6M13 13l3 3 1 4.5M9 10.5 13 8l3.5 2"/></svg>',
    alat:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/></svg>',
    gambar:'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="10" r="1.8"/><path d="m4 18 5.5-5.5 3.5 3.5L17 12l3 3"/></svg>'
  };
  var MODELS=[
    {cat:'video',name:'Kling 4.0',desc:'Video sinematik generasi terbaru dengan gerak halus dan detail tajam untuk konten premium.',tag:'TERBARU',tagCls:'new',from:'380'},
    {cat:'video',name:'Kling 3.0',desc:'Andalan untuk video realistis: karakter konsisten, gerakan natural, hasil stabil.',tag:'POPULER',tagCls:'hot',from:'380'},
    {cat:'video',name:'Omni Flash',desc:'Generate super cepat untuk konten harian — ide pagi ini, posting siang ini.',tag:'EKONOMIS',tagCls:'eco',from:'380'},
    {cat:'video',name:'Seedance 2.5',desc:'Gerakan dinamis dan transisi mulus, cocok untuk dance, aksi, dan video musik.',tag:'VIDEO',tagCls:'',from:'380'},
    {cat:'video',name:'Wan 3.0',desc:'Fleksibel untuk banyak gaya: dari animasi sampai realisme, prompt bebas bereksperimen.',tag:'VIDEO',tagCls:'',from:'380'},
    {cat:'video',name:'Grok',desc:'Gaya berani dan ekspresif untuk konten yang ingin tampil beda di linimasa.',tag:'VIDEO',tagCls:'',from:'380'},
    {cat:'motion',name:'Motion Control',desc:'Gerakkan karaktermu mengikuti video referensi — pose dan ritme meniru aslinya.',tag:'KARAKTER',tagCls:'',from:'380'},
    {cat:'motion',name:'MC Kling',desc:'Motion karakter berbasis Kling dengan wajah dan outfit yang tetap konsisten.',tag:'KARAKTER',tagCls:'',from:'380'},
    {cat:'alat',name:'Suno',desc:'Buat lagu dan jingle original dari teks — untuk latar konten sampai lagu utuh.',tag:'MUSIK',tagCls:'',from:null},
    {cat:'alat',name:'Lipsync',desc:'Sinkronkan gerakan bibir karakter dengan suara atau lagu pilihanmu.',tag:'ALAT',tagCls:'',from:null},
    {cat:'alat',name:'Upscale',desc:'Tajamkan gambar dan video buram menjadi resolusi lebih tinggi yang siap posting.',tag:'ALAT',tagCls:'',from:null},
    {cat:'alat',name:'Booster FYP',desc:'Alat bantu mengemas hook dan penyajian konten agar lebih berpeluang menjangkau banyak penonton.',tag:'ALAT',tagCls:'',from:null},
    {cat:'gambar',name:'Nano Banana Pro',desc:'Gambar detail tinggi dengan teks yang terbaca jelas — favorit untuk poster dan thumbnail.',tag:'POPULER',tagCls:'hot',from:'250'},
    {cat:'gambar',name:'GPT Image',desc:'Paham instruksi rumit dan edit gambar dari percakapan biasa.',tag:'GAMBAR',tagCls:'',from:'250'},
    {cat:'gambar',name:'Seedream',desc:'Ilustrasi dan foto bergaya sinematik dengan warna yang hidup.',tag:'GAMBAR',tagCls:'',from:'250'}
  ];
  var CATS=[
    {id:'semua',label:'Semua'},
    {id:'video',label:'Video'},
    {id:'motion',label:'Motion Karakter'},
    {id:'alat',label:'Musik & Alat'},
    {id:'gambar',label:'Gambar'}
  ];
  var activeCat='semua', tier='ekonomis';
  var grid=document.getElementById('modelGrid'), tabsEl=document.getElementById('tabs'), catNote=document.getElementById('catNote');
  function pool(){return tier==='ekonomis'?MODELS.filter(function(m){return m.from;}):MODELS;}
  function renderTabs(){
    tabsEl.innerHTML=CATS.map(function(c){
      var n=c.id==='semua'?pool().length:pool().filter(function(m){return m.cat===c.id;}).length;
      return '<button type="button" class="tab'+(c.id===activeCat?' on':'')+'" data-cat="'+c.id+'">'+c.label+'<small>'+n+'</small></button>';
    }).join('');
  }
  function renderModels(){
    var list=pool().filter(function(m){return activeCat==='semua'||m.cat===activeCat;});
    grid.innerHTML=list.map(function(m){
      var from=m.from
        ? '<span class="from">mulai<b>'+m.from+' kredit</b></span>'
        : '<span class="from">harga per proses<b>kredit</b></span>';
      return '<article class="model">'
        +'<span class="ic">'+ICONS[m.cat]+'</span>'
        +'<h3>'+m.name+'</h3><p>'+m.desc+'</p>'
        +'<div class="meta"><span class="tag '+m.tagCls+'">'+m.tag+'</span>'+from+'</div>'
        +'</article>';
    }).join('');
    catNote.innerHTML=tier==='ekonomis'
      ? 'Mode <b>Ekonomis</b> menampilkan model berharga mulai tetap (video 380 kredit, gambar 250 kredit). Alat per proses seperti Suno dan lipsync ada di mode <b>Semua Model</b>.'
      : 'Mode <b>Semua Model</b> menampilkan seluruh katalog, termasuk musik dan alat dengan harga per proses yang tampil sebelum dijalankan.';
  }
  function renderCatalog(){renderTabs();renderModels();}
  renderCatalog();
  tabsEl.addEventListener('click',function(e){
    var btn=e.target.closest('.tab'); if(!btn)return;
    activeCat=btn.dataset.cat; renderCatalog();
  });
  document.getElementById('tierToggle').addEventListener('click',function(e){
    var btn=e.target.closest('button'); if(!btn)return;
    this.querySelectorAll('button').forEach(function(b){b.classList.remove('on');});
    btn.classList.add('on'); tier=btn.dataset.tier; renderCatalog();
  });
  document.querySelectorAll('[data-cat-link]').forEach(function(a){
    a.addEventListener('click',function(){
      activeCat=a.dataset.catLink;
      if(tier==='ekonomis'&&activeCat==='alat'){
        tier='semua';
        document.querySelectorAll('#tierToggle button').forEach(function(b){
          b.classList.toggle('on',b.dataset.tier==='semua');
        });
      }
      renderCatalog();
    });
  });

  /* ---------- hero prompt + studio preview ---------- */
  var heroPrompt=document.getElementById('heroPrompt'),
      promptView=document.getElementById('promptView'),
      heroEst=document.getElementById('heroEst'),
      canvasModel=document.getElementById('canvasModel'),
      genCost=document.getElementById('genCost'),
      chips=document.getElementById('modelChips'),
      genBtn=document.getElementById('genBtn'),
      progress=document.getElementById('genProgress'),
      bar=progress.querySelector('i'),
      status=document.getElementById('genStatus'),
      balanceNum=document.getElementById('balanceNum'),
      balance=12500, cost=380, busy=false;
  function setCost(c,modelLabel){
    cost=c;
    genCost.textContent=c+' kredit';
    heroEst.textContent=c+' kredit · ± Rp'+fmt(c);
    if(modelLabel)canvasModel.textContent=modelLabel;
  }
  heroPrompt.addEventListener('input',function(){
    promptView.textContent=heroPrompt.value.trim()||'Tulis promptmu di kotak sebelah…';
  });
  document.getElementById('goalRow').addEventListener('click',function(e){
    var btn=e.target.closest('.goal'); if(!btn)return;
    this.querySelectorAll('.goal').forEach(function(g){g.classList.remove('on');});
    btn.classList.add('on');
    heroPrompt.value=btn.dataset.prompt;
    promptView.textContent=btn.dataset.prompt;
    setCost(parseInt(btn.dataset.cost,10),btn.dataset.model);
    chips.querySelectorAll('.chip').forEach(function(c){
      c.classList.toggle('on',c.dataset.model===btn.dataset.model);
    });
  });
  chips.addEventListener('click',function(e){
    var btn=e.target.closest('.chip'); if(!btn||busy)return;
    chips.querySelectorAll('.chip').forEach(function(c){c.classList.remove('on');});
    btn.classList.add('on');
    setCost(parseInt(btn.dataset.cost,10),btn.dataset.model);
  });
  genBtn.addEventListener('click',function(){
    if(busy)return;
    if(balance<cost){
      status.style.display='block';
      status.textContent='Saldo contoh tidak cukup — top-up mulai Rp5.000 via QRIS (segera hadir).';
      return;
    }
    busy=true; genBtn.disabled=true; genBtn.style.opacity='.65';
    progress.style.display='block'; status.style.display='block';
    var steps=['Mengirim prompt ke model…','Model sedang menggambar frame…','Menyempurnakan gerakan & warna…'];
    var i=0; status.textContent=steps[0];
    var started=Date.now();
    var tick=setInterval(function(){
      var p=Math.min(100,Math.round((Date.now()-started)/22));
      bar.style.width=p+'%';
      var s=Math.min(steps.length-1,Math.floor(p/38));
      if(s!==i){i=s;status.textContent=steps[i];}
      if(p>=100){
        clearInterval(tick);
        balance-=cost;
        balanceNum.textContent=fmt(balance);
        status.textContent='Selesai (contoh tampilan). Di studio asli, hasilmu siap diunduh — '+cost+' kredit terpotong.';
        busy=false; genBtn.disabled=false; genBtn.style.opacity='';
        setTimeout(function(){progress.style.display='none';bar.style.width='0';},900);
      }
    },40);
  });

  /* ---------- kalkulator kredit ---------- */
  var vid=document.getElementById('vidRange'), img=document.getElementById('imgRange'),
      vidOut=document.getElementById('vidOut'), imgOut=document.getElementById('imgOut'),
      total=document.getElementById('calcTotal'), rupiah=document.getElementById('calcRupiah');
  function calc(){
    var v=parseInt(vid.value,10), g=parseInt(img.value,10), t=v*380+g*250;
    vidOut.textContent=v+' video'; imgOut.textContent=g+' gambar';
    total.innerHTML=fmt(t)+' <small>kredit</small>';
    rupiah.textContent='= Rp'+fmt(t)+' / bulan';
  }
  vid.addEventListener('input',calc); img.addEventListener('input',calc); calc();

  /* ---------- dashboard preview ---------- */
  var dashTitle=document.getElementById('dashTitle');
  document.querySelectorAll('.side-btn').forEach(function(btn){
    btn.addEventListener('click',function(){
      document.querySelectorAll('.side-btn').forEach(function(b){b.classList.remove('on');});
      btn.classList.add('on');
      dashTitle.textContent=btn.dataset.title;
      document.querySelectorAll('.dash-panel').forEach(function(p){
        p.classList.toggle('on',p.dataset.panel===btn.dataset.panel);
      });
    });
  });
  var walletBtn=document.getElementById('walletBtn'), walletPop=document.getElementById('walletPop');
  walletBtn.addEventListener('click',function(){
    var open=walletPop.classList.toggle('open');
    walletBtn.setAttribute('aria-expanded',open?'true':'false');
  });
  var dashModel=document.getElementById('dashModel'), dashCost=document.getElementById('dashCost');
  dashModel.addEventListener('change',function(){
    var c=parseInt(dashModel.value,10);
    dashCost.textContent=c+' kredit · ± Rp'+fmt(c);
  });
  var libSearch=document.getElementById('libSearch'), libEmpty=document.getElementById('libEmpty');
  libSearch.addEventListener('input',function(){
    var q=libSearch.value.trim().toLowerCase(), visible=0;
    document.querySelectorAll('#libGrid .mini').forEach(function(card){
      var show=!q||card.dataset.name.indexOf(q)>-1;
      card.style.display=show?'':'none';
      if(show)visible++;
    });
    libEmpty.style.display=visible?'none':'block';
  });

  /* ---------- masuk / daftar (UI) ---------- */
  var authMode='masuk';
  var authTitle=document.getElementById('authTitle'), authLede=document.getElementById('authLede'),
      googleLbl=document.getElementById('googleLbl'), authNote=document.getElementById('authNote');
  function showAuthNote(){
    if(window.pmOpenAuth){window.pmOpenAuth(authMode);return;}
    document.getElementById('studio-web').scrollIntoView({behavior:'smooth'});
  }
  document.getElementById('authSeg').addEventListener('click',function(e){
    var btn=e.target.closest('button'); if(!btn)return;
    this.querySelectorAll('button').forEach(function(b){
      b.classList.remove('on'); b.setAttribute('aria-selected','false');
    });
    btn.classList.add('on'); btn.setAttribute('aria-selected','true');
    authMode=btn.dataset.mode;
    if(authMode==='daftar'){
      authTitle.textContent='Buat akun gratis';
      authLede.textContent='Daftar sekali, langsung bisa generate; top-up QRIS mulai Rp5.000 segera hadir.';
      googleLbl.textContent='Daftar dengan Email';
    }else{
      authTitle.textContent='Selamat datang kembali';
      authLede.textContent='Masuk untuk melanjutkan generate dengan saldo kreditmu.';
      googleLbl.textContent='Masuk dengan Email';
    }
  });
  document.getElementById('googleBtn').addEventListener('click',showAuthNote);
  var otpToggle=document.getElementById('otpToggle'), otpForm=document.getElementById('otpForm');
  otpToggle.addEventListener('click',function(){
    if(window.pmOpenAuth)window.pmOpenAuth('daftar');
  });
  otpForm.addEventListener('submit',function(e){
    e.preventDefault();
    showAuthNote();
  });
})();
</script>
</body>
</html>
"""
LANDING = LANDING.replace("<!--STUDIO-->", WEB_PANEL, 1)
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        for k, v in (extra or {}).items(): self.send_header(k, v)
        self.end_headers(); self.wfile.write(b)
    def _json(self, code, obj, extra=None):
        self._send(code, json.dumps(obj), "application/json", extra)
    def _ip(self):
        return self.headers.get("CF-Connecting-IP") or self.client_address[0]
    def _sesi_token(self):
        for bagian in (self.headers.get("Cookie") or "").split(";"):
            bagian = bagian.strip()
            if bagian.startswith("pm_session="):
                return bagian[len("pm_session="):]
        return ""
    def _cek_csrf_origin(self):
        if self.headers.get("X-Pinmedia-Web") != "1":
            return False
        origin = self.headers.get("Origin") or ""
        if origin:
            host = origin.split("://", 1)[-1].split("/", 1)[0]
            if host not in (self.headers.get("Host"), "pinmedia.biz.id", "www.pinmedia.biz.id"):
                return False
        return True
    def _redirect(self, tujuan, extra=None):
        self._send(302, "", "text/plain", {"Location": tujuan, **(extra or {})})
    def _cookie_sesi(self, token):
        aman = "; Secure" if (self.headers.get("X-Forwarded-Proto") == "https") else ""
        return f"pm_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={7*86400}" + aman
    def do_GET(self):
        from urllib.parse import urlparse, parse_qs
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
                html = (LANDING.replace("380 kredit", f"{katalog.harga_termurah('video')} kredit")
                        .replace("Rp380", f"Rp{katalog.harga_termurah('video')}")
                        .replace("250 kredit", f"{katalog.harga_termurah('gambar')} kredit")
                        .replace('data-cost="380"', f'data-cost="{katalog.harga_termurah('video')}"')
                        .replace("from:'380'", f"from:'{katalog.harga_termurah('video')}'")
                        .replace("from:'250'", f"from:'{katalog.harga_termurah('gambar')}'")
                        .replace('value="380"', f'value="{katalog.harga_termurah('video')}"'))
                self._send(200, html)
        elif u.path == "/api/web/auth-config":
            self._json(200, {"google": google_aktif()})
        elif u.path == "/auth/google":
            if not google_aktif():
                self._send(503, "Login Google belum diaktifkan.", "text/plain"); return
            if not _rate_ok("google-start:" + self._ip(), 20, 600):
                self._send(429, "Terlalu banyak percobaan. Tunggu 10 menit.", "text/plain"); return
            from urllib.parse import urlencode
            state, nonce = _buat_state_google()
            aman = "; Secure" if (self.headers.get("X-Forwarded-Proto") == "https") else ""
            tujuan = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
                "client_id": GOOGLE_CLIENT_ID, "redirect_uri": GOOGLE_REDIRECT_URI,
                "response_type": "code", "scope": "openid email profile",
                "state": state, "nonce": nonce, "prompt": "select_account"})
            self._redirect(tujuan, {"Set-Cookie": f"pm_oauth_state={state}; HttpOnly; SameSite=Lax; Path=/auth/google; Max-Age=600" + aman})
        elif u.path == "/auth/google/callback":
            from urllib.parse import quote
            qs = parse_qs(u.query)
            def gagal(pesan):
                self._redirect("/?pm_auth_error=" + quote(pesan) + "#studio-web",
                               {"Set-Cookie": "pm_oauth_state=; HttpOnly; SameSite=Lax; Path=/auth/google; Max-Age=0"})
            if not google_aktif() or qs.get("error"):
                gagal("Login Google dibatalkan."); return
            if not _rate_ok("google-callback:" + self._ip(), 20, 600):
                gagal("Terlalu banyak percobaan. Tunggu 10 menit."); return
            state = (qs.get("state") or [""])[0]
            cookie_state = ""
            for bagian in (self.headers.get("Cookie") or "").split(";"):
                bagian = bagian.strip()
                if bagian.startswith("pm_oauth_state="): cookie_state = bagian[len("pm_oauth_state="):]
            nonce_hash = _pakai_state_google(state) if state and _hmac.compare_digest(state, cookie_state) else None
            if not nonce_hash:
                gagal("Sesi login Google kedaluwarsa. Coba lagi."); return
            code = (qs.get("code") or [""])[0]
            claims = _tukar_code_google(code) if code else None
            if not claims:
                gagal("Login Google gagal diverifikasi. Coba lagi."); return
            kode_http, hasil, token = masuk_google(claims, nonce_hash)
            if not token:
                gagal(hasil.get("error") or "Login Google gagal."); return
            self._redirect("/#studio-web", {"Set-Cookie": self._cookie_sesi(token)})
        elif u.path == "/contoh-asli.json": self._send(200, json.dumps(_contoh_baca()), "application/json")
        elif u.path == "/health": self._send(200, '{"status":"ok","service":"pinmedia-ai"}', "application/json")
        elif u.path == "/api/web/me":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."})
            else:
                c = _web_db(db())
                row = c.execute("SELECT email FROM web_accounts WHERE uid=?", (uid,)).fetchone()
                self._json(200, {"uid": uid, "email": row[0] if row else None,
                                 "saldo": saldo(uid), "poin": saldo_poin(uid),
                                 "is_admin": _is_admin_web(uid),
                                 "qris_aktif": pembayaran.aktif()})
        elif u.path == "/api/web/points":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."})
            else: self._json(200, _data_poin_web(uid))
        elif u.path == "/api/web/admin":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."})
            elif not _is_admin_web(uid): self._json(403, {"error": "Khusus admin."})
            else: self._json(200, _data_admin_web())
        elif u.path == "/api/web/models":
            self._json(200, {"models": [{"key": k, "nama": v, "jenis": MODELS[k][1], "harga": MODELS[k][2]} for k, v in WEB_MODELS.items()]})
        elif u.path == "/api/web/orders":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            c = _web_db(db())
            rows = c.execute("SELECT oid,cbkey,harga,status,url FROM orders WHERE uid=? AND source='web' ORDER BY rowid DESC LIMIT 20", (uid,)).fetchall()
            self._json(200, {"orders": [{"order_id": r[0], "model": r[1], "harga": r[2], "status": r[3], "url": r[4] if r[3] == "succeeded" else None} for r in rows]})
        elif u.path == "/api/web/order":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            oid = (parse_qs(u.query).get("id") or [""])[0]
            hasil = _cek_order_web(uid, oid)
            if not hasil: self._json(404, {"error": "Order tidak ditemukan."})
            else: self._json(200, hasil)
        else: self._send(404, "Not found", "text/plain")
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 16384:
            self._json(413, {"error": "Permintaan terlalu besar."}); return
        raw = self.rfile.read(n) if n else b""
        if self.path == "/webhook/duitku":
            from urllib.parse import parse_qs as _parse_qs
            try:
                params = json.loads(raw or b"{}")
                if not isinstance(params, dict): params = {}
            except Exception:
                params = {k: v[0] for k, v in
                          _parse_qs(raw.decode("utf-8", "replace")).items()}
            kode, teks = pembayaran.proses_callback(db(), params)
            self._send(kode, teks, "text/plain"); return
        if self.path not in ("/api/web/login", "/api/web/register", "/api/web/login-email", "/api/web/logout", "/api/web/generate", "/api/web/points/exchange", "/api/web/points/payout", "/api/web/topup", "/api/web/admin/payout-decision", "/api/web/admin/approve-prices"):
            self._send(404, "Not found", "text/plain"); return
        if not self._cek_csrf_origin():
            self._json(403, {"error": "Permintaan ditolak."}); return
        try: data = json.loads(raw or b"{}")
        except Exception: self._json(400, {"error": "JSON tidak valid."}); return
        if self.path == "/api/web/login":
            if not _rate_ok("login:" + self._ip(), 10, 600):
                self._json(429, {"error": "Terlalu banyak percobaan. Tunggu 10 menit."}); return
            token, uid_atau_pesan = _tukar_kode_web(data.get("code"))
            if not token:
                self._json(401, {"error": uid_atau_pesan}); return
            uid = uid_atau_pesan
            aman = "; Secure" if (self.headers.get("X-Forwarded-Proto") == "https") else ""
            cookie = f"pm_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={7*86400}" + aman
            self._json(200, {"uid": uid, "saldo": saldo(uid)}, {"Set-Cookie": cookie}); return
        if self.path in ("/api/web/register", "/api/web/login-email"):
            email_norm = _normal_email(data.get("email")) or ""
            if self.path == "/api/web/register":
                if not email_norm:
                    self._json(400, {"error": "Format email tidak valid."}); return
                if not _password_valid(data.get("password")):
                    self._json(400, {"error": "Password minimal 8 karakter, ada huruf dan angka."}); return
                if not _rate_ok("register:" + self._ip(), 5, 3600):
                    self._json(429, {"error": "Terlalu banyak pendaftaran dari jaringan ini. Coba lagi nanti."}); return
                kode_http, hasil, token = daftar_web(data.get("email"), data.get("password"))
            else:
                if not _rate_ok("login-email:" + self._ip(), 10, 600) or not _rate_ok("login-email-akun:" + email_norm, 10, 600):
                    self._json(429, {"error": "Terlalu banyak percobaan masuk. Tunggu 10 menit."}); return
                kode_http, hasil, token = masuk_web(data.get("email"), data.get("password"))
            if not token:
                self._json(kode_http, hasil); return
            aman = "; Secure" if (self.headers.get("X-Forwarded-Proto") == "https") else ""
            cookie = f"pm_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={7*86400}" + aman
            self._json(kode_http, hasil, {"Set-Cookie": cookie}); return
        uid = _uid_dari_sesi(self._sesi_token())
        if not uid:
            self._json(401, {"error": "Belum login."}); return
        if self.path == "/api/web/logout":
            c = _web_db(db()); c.execute("DELETE FROM web_sessions WHERE token_hash=?", (_hash_rahasia(self._sesi_token()),)); c.commit()
            self._json(200, {"ok": True}, {"Set-Cookie": "pm_session=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0"}); return
        if self.path == "/api/web/points/exchange":
            try: jumlah = int(data.get("jumlah") or 0)
            except Exception: jumlah = 0
            ref = "web-tukar:" + str(data.get("idempotency_key") or "")[:80]
            if jumlah <= 0:
                self._json(400, {"error": "Jumlah poin tidak valid."}); return
            if not _rate_ok(f"tukar:{uid}", 20, 3600):
                self._json(429, {"error": "Terlalu banyak penukaran. Coba lagi nanti."}); return
            if dompet.tukar_poin(db(), uid, jumlah, ref):
                self._json(200, dict(_data_poin_web(uid),
                                     pesan=f"{jumlah:,} poin ditukar jadi kredit.".replace(",", ".")))
            else:
                self._json(402, {"error": "Saldo poin tidak cukup."})
            return
        if self.path == "/api/web/points/payout":
            try: jumlah = int(data.get("jumlah") or 0)
            except Exception: jumlah = 0
            ref = "web-cair:" + str(data.get("idempotency_key") or "")[:80]
            if not _rate_ok(f"cair:{uid}", 5, 86400):
                self._json(429, {"error": "Batas pengajuan cair hari ini tercapai."}); return
            cair_id = dompet.ajukan_cair(db(), uid, jumlah, ref)
            if not cair_id:
                self._json(402, {"error": f"Pencairan minimal Rp{dompet.CAIR_MINIMAL:,} dan saldo poin harus cukup.".replace(",", ".")}); return
            for a in ADMIN_IDS:
                try: api("sendMessage", {"chat_id": a, "text": f"💸 Pengajuan cair web #{cair_id}: user {uid} Rp{jumlah:,}. Putuskan di panel admin.".replace(",", ".")})
                except Exception: pass
            self._json(200, dict(_data_poin_web(uid),
                                 pesan=f"Pengajuan cair #{cair_id} diterima, poin ditahan selama diperiksa admin."))
            return
        if self.path == "/api/web/topup":
            try: jumlah = int(data.get("jumlah") or 0)
            except Exception: jumlah = 0
            if not _rate_ok(f"topup:{uid}", 10, 3600):
                self._json(429, {"error": "Terlalu banyak invoice. Coba lagi nanti."}); return
            hasil = pembayaran.buat_invoice(db(), uid, jumlah,
                                            email=_email_web(uid) or "")
            if hasil["status"] == "menunggu":
                self._json(200, hasil)
            elif hasil["status"] == "segera_hadir":
                self._json(503, {"error": hasil["error"], "qris_aktif": False})
            else:
                self._json(400, {"error": hasil.get("error", "Top up gagal.")})
            return
        if self.path in ("/api/web/admin/payout-decision", "/api/web/admin/approve-prices"):
            if not _is_admin_web(uid):
                self._json(403, {"error": "Khusus admin."}); return
            if self.path == "/api/web/admin/approve-prices":
                diterapkan = katalog.setujui_tertahan()
                self._json(200, {"ok": True, "diterapkan": len(diterapkan)}); return
            try: cair_id = int(data.get("id") or 0)
            except Exception: cair_id = 0
            info = dompet.ambil_pencairan(db(), cair_id)
            if not info or not dompet.putuskan_cair(db(), cair_id, bool(data.get("dibayar"))):
                self._json(409, {"error": "Pencairan sudah diputuskan / tidak ditemukan."}); return
            if info["user"] and info["user"] > 0:
                try: api("sendMessage", {"chat_id": info["user"], "text": f"💸 Pencairan #{cair_id} Rp{info['jumlah']:,} {'sudah dibayar ✅' if data.get('dibayar') else 'ditolak, poin kembali utuh.'}".replace(",", ".")})
                except Exception: pass
            self._json(200, {"ok": True}); return
        kode_http, hasil = web_generate(uid, str(data.get("model") or ""), data.get("prompt"),
                                         str(data.get("aspect_ratio") or "9:16"),
                                         str(data.get("idempotency_key") or "")[:80])
        self._json(kode_http, hasil)
    def log_message(self, *a): pass
def jalankan_http():
    port = int(os.environ.get("PORT", "26097"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()

if __name__ == "__main__":
    threading.Thread(target=jalankan_http, daemon=True).start()
    print("HTTP jalan di port", os.environ.get("PORT", "26097"))
    if os.environ.get("HTTP_ONLY") == "1":
        threading.Event().wait()
    main()
