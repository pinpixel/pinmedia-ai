#!/usr/bin/env python3
"""PIN MEDIA AI Bot — uji coba. Menu, saldo kredit (1 kredit = Rp1), daftar harga,
top-up manual (admin), generate video/gambar via fal.ai bila FAL_KEY tersedia.
Token & kunci dibaca dari environment, tidak pernah ditulis di kode."""
import os, json, sqlite3, time, urllib.request, threading, requests, re as _re_harga
import katalog, dompet, pembayaran, fitur, email_otp, email_guard, gudang_prompt, jira_support, stok_supplier, hashlib as _hashlib_idem, uuid as _uuid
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
# lewat chat. Tombol Google tampil server-side bila GOOGLE_CLIENT_ID terisi
# (tidak bergantung JS/fetch); OAuth penuh tetap butuh secret juga.
GOOGLE_CLIENT_ID = "".join(os.environ.get("GOOGLE_CLIENT_ID", "").split())
GOOGLE_CLIENT_SECRET = "".join(os.environ.get("GOOGLE_CLIENT_SECRET", "").split())
GOOGLE_REDIRECT_URI = os.environ.get("GOOGLE_REDIRECT_URI", "https://pinmedia.biz.id/auth/google/callback").strip()
# OTP email resmi: pengirim noreply@pinmedia.biz.id lewat SMTP server
# (diisi CEO sendiri di .env Altare, tidak pernah lewat chat; panduan
# lengkap SMTP + SPF/DKIM/DMARC di PANDUAN-OTP-EMAIL.md). Selama SMTP
# belum terisi, OTP email menjawab belum aktif secara jujur dan login
# Google / kode bot tetap jalan.
SMTP_FROM = email_otp.konfigurasi()["from"]
# Anti temp mail + CAPTCHA opsional Cloudflare Turnstile. Tanpa key
# Turnstile, perlindungan tetap jalan: blocklist disposable/subdomain,
# cek MX, honeypot, dan rate limit. Key diisi pemilik di .env Altare.
TURNSTILE_SITE_KEY = "".join(
    (os.environ.get("TURNSTILE_SITE_KEY")
     or os.environ.get("CF_TURNSTILE_SITE_KEY") or "").split())
TURNSTILE_SECRET_KEY = "".join(
    (os.environ.get("TURNSTILE_SECRET_KEY")
     or os.environ.get("CF_TURNSTILE_SECRET_KEY") or "").split())
AFFILIATE_URL = os.environ.get("AFFILIATE_URL", "")

def _parse_admin_ids(nilai=None):
    """Parse ADMIN_IDS toleran spasi/koma/titik-koma; abaikan yang rusak
    agar satu typo di .env tidak membuat seluruh web gagal start."""
    if nilai is None:
        nilai = os.environ.get("ADMIN_IDS", "")
    hasil = set()
    for bagian in _re_harga.split(r"[,;\s]+", str(nilai or "")):
        bagian = bagian.strip().strip("\"'`[]()")
        if not bagian:
            continue
        try:
            hasil.add(int(bagian))
        except ValueError:
            continue
    return hasil

def _parse_admin_emails(*nilai_list):
    """Parse ADMIN_EMAILS (alias ADMIN_EMAIL) dari .env pemilik.

    Format aman yang diterima, misalnya:
      ADMIN_EMAILS=ali.rifin@gmail.com
      ADMIN_EMAILS=ali.rifin@gmail.com,admin@pinmedia.biz.id
    Spasi, titik-koma, dan kutip di sekeliling daftar juga ditoleransi.
    Nilai ini hanya dibaca server; daftar email admin tidak pernah
    dikirim ke browser.
    """
    if not nilai_list:
        nilai_list = (os.environ.get("ADMIN_EMAILS", ""),
                      os.environ.get("ADMIN_EMAIL", ""))
    hasil = set()
    for nilai in nilai_list:
        for bagian in _re_harga.split(r"[,;\s]+", str(nilai or "")):
            email = bagian.strip().strip("\"'`[]()<>").lower()
            if _re_harga.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                hasil.add(email)
    return hasil

ADMIN_IDS = _parse_admin_ids()
ADMIN_EMAILS = _parse_admin_emails()
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bot.db")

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
        [("⬇️ DOWNLOAD VIDEO TIKTOK, FB & IG", "download")],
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
    # Model yang semua variannya mati tidak tampil berharga.
    if data in MODELS and not katalog.tersedia_model(data):
        bersih = _re_harga.sub(r"[\d][\d.]*\s*(Kredit|kredit)?\s*$", "", teks_tombol).rstrip(" ·-")
        return bersih + " · tidak tersedia"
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
        harga = katalog.harga_mulai(kunci)
        if not harga:
            continue  # model mati: sembunyikan, jangan tampilkan harga
        dur = f" {durasi} detik" if durasi else ""
        baris.append(f"{ikon} {katalog.nama_tampil(kunci, model)}{dur} — mulai {harga:,} kredit".replace(",", "."))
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
                "Poin hanya didapat dari referral (10% nilai top up rujukan) "
                "dan royalti marketplace formula. Generate tidak memberi poin.\n"
                "Poin bisa ditukar ke kredit 1:1 atau dicairkan ke rupiah "
                f"mulai Rp{_rp(dompet.CAIR_MINIMAL)}.", tombol)

def layar_tukar_poin(chat, uid):
    poin = saldo_poin(uid)
    if poin <= 0:
        kirim(chat, "🪙 Saldo poin kamu 0. Ajak teman top up lewat link "
                    "afiliasi atau jual formula di marketplace untuk dapat poin.",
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

def _identitas_pembeli(uid, nama_telegram=""):
    email, nama = "", nama_telegram or ""
    try:
        c = _web_db(db())
        row = c.execute(
            "SELECT email,nama FROM web_accounts WHERE uid=? "
            "ORDER BY id LIMIT 1", (uid,)).fetchone()
        if row:
            email, nama = row[0] or "", row[1] or nama
        telepon = fitur.telepon_tersimpan(c, uid)
    except Exception:
        telepon = ""
    return {"email": email, "nama": nama or "Pengguna PIN MEDIA",
            "telepon": telepon}


def _tombol_invoice_bot(hasil):
    tombol = []
    if hasil.get("payment_url"):
        tombol.append([("💳 Bayar QRIS", hasil["payment_url"])])
    if hasil.get("ref") and hasil.get("status") in (
            "menunggu", "perlu_cek", "kedaluwarsa"):
        tombol.append([("🔎 Cek Status Pembayaran",
                        "qris_cek_" + hasil["ref"])])
    if hasil.get("whatsapp_admin"):
        tombol.append([("💬 Konfirmasi Admin", hasil["whatsapp_admin"])])
    tombol.append([("🧾 Invoice Manual", "topup_manual"),
                   ("⬅️ Menu Utama", "menu")])
    return tombol


def _kirim_invoice_qris_bot(chat, uid, hasil):
    if hasil.get("status") == "lunas":
        kirim(chat, f"✅ Pembayaran {hasil.get('ref')} lunas. "
                    f"Saldo sekarang {_rp(saldo(uid))} kredit.",
              [[("⬅️ Menu Utama", "menu")]])
        return
    if hasil.get("status") not in ("menunggu", "perlu_cek"):
        kirim(chat, "⚡ " + (hasil.get("error")
                             or "Invoice QRIS belum bisa dibuat.")
              + "\nInvoice manual tetap tersedia.",
              [[("🧾 Invoice Manual", "topup_manual")],
               [("⬅️ Menu Utama", "menu")]])
        return
    expiry = ""
    if hasil.get("kedaluwarsa"):
        sisa = max(0, int(hasil["kedaluwarsa"]) - int(time.time()))
        expiry = f"\n⏳ Berlaku ±{max(1, sisa // 60)} menit."
    teks = (f"⚡ INVOICE QRIS {hasil['ref']}\n"
            f"💰 Bayar tepat Rp{_rp(hasil['jumlah_rp'])}"
            f"{' • paket ' + hasil['paket'] if hasil.get('paket') else ''}"
            f"\n🪙 Masuk {_rp(hasil.get('kredit') or hasil['jumlah_rp'])} kredit"
            f"{expiry}\nScan QRIS dengan e-wallet/m-banking lain. "
            "Kredit masuk otomatis setelah gateway mengonfirmasi; "
            "tidak perlu kirim bukti.")
    tombol = _tombol_invoice_bot(hasil)
    # Kirim gambar QR bila gateway memberi QR string.
    try:
        inv = pembayaran._baris_invoice(db(), hasil["ref"])
        if inv and inv.get("qr_string"):
            kb = {"inline_keyboard": [
                [{"text": t, "url": d} if str(d).startswith("http")
                 else {"text": t, "callback_data": d} for t, d in row]
                for row in tombol]}
            r = SESI.post(
                f"https://api.telegram.org/bot{TOKEN}/sendPhoto",
                data={"chat_id": chat, "caption": teks,
                      "reply_markup": json.dumps(kb)},
                files={"photo": ("qris-pinmedia.png",
                                 pembayaran.qr_png(inv["qr_string"]),
                                 "image/png")},
                timeout=65)
            d = r.json()
            if d.get("ok"):
                mid = (d.get("result") or {}).get("message_id")
                PESAN_AKTIF[chat] = mid; catat(chat, mid)
                return
    except Exception:
        pass
    kirim(chat, teks, tombol)


def _lanjut_checkout_qris_bot(chat, uid, state):
    hasil = pembayaran.buat_invoice(
        db(), uid, state.get("jumlah") or 0,
        email=state.get("email") or "", nama=state.get("nama") or "",
        telepon=state.get("telepon") or "",
        paket=state.get("paket") or "", idem=state.get("idem") or "")
    if state.get("telepon"):
        try:
            fitur.simpan_telepon(_web_db(db()), uid, state["telepon"])
        except Exception:
            pass
    _kirim_invoice_qris_bot(chat, uid, hasil)


def _minta_data_checkout_bot(chat, uid, state, tahap):
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
    c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,?)",
              (uid, "qris", tahap, json.dumps(state)))
    c.commit()
    if tahap == "email":
        kirim(chat, "📧 Untuk invoice QRIS, gateway wajib menerima email "
                    "pembeli. Kirim email aktif kamu (hanya dipakai untuk "
                    "transaksi ini).", [[("❌ Batal", "topup")]])
    else:
        kirim(chat, "📱 Gateway QRIS juga wajib menerima nomor HP pembeli. "
                    "Kirim nomor HP Indonesia kamu (08xxxxxxxxxx), hanya "
                    "untuk transaksi ini dan checkout berikutnya.",
              [[("❌ Batal", "topup")]])


def _mulai_checkout_qris_bot(chat, uid, jumlah=0, paket="",
                             nama_telegram=""):
    identitas = _identitas_pembeli(uid, nama_telegram)
    state = {"jumlah": jumlah, "paket": paket,
             "idem": "bot-qris:" + _uuid.uuid4().hex,
             **identitas}
    if not pembayaran.email_valid(state["email"]):
        _minta_data_checkout_bot(chat, uid, state, "email")
    elif pembayaran.provider() == "ipaymu" and not state["telepon"]:
        _minta_data_checkout_bot(chat, uid, state, "telepon")
    else:
        _lanjut_checkout_qris_bot(chat, uid, state)


def _kirim_invoice_manual_bot(chat, uid, jumlah=0, paket=""):
    idem = (f"bot-manual:{uid}:{paket or jumlah}:"
            f"{int(time.time()) // 300}")
    kode, hasil = fitur.buat_invoice_manual(
        _web_db(db()), uid, jumlah, paket, idem)
    if kode not in (200, 201):
        kirim(chat, "🧾 " + hasil.get("error", "Invoice manual gagal."),
              [[("⬅️ Kembali", "topup")]])
        return
    tombol = []
    if hasil.get("whatsapp_admin"):
        tombol.append([("💬 Kirim Bukti ke Admin",
                        hasil["whatsapp_admin"])])
    tombol.append([("⬅️ Menu Utama", "menu")])
    kirim(chat, f"🧾 INVOICE MANUAL {hasil['ref']}\n"
                f"💰 Rp{_rp(hasil['jumlah_rp'])} • "
                f"{_rp(hasil.get('kredit') or hasil['jumlah_rp'])} kredit"
                f"{' • paket ' + hasil['paket'] if hasil.get('paket') else ''}"
                "\nTransfer sesuai nominal lalu kirim bukti + kode "
                "invoice ke admin. Kredit/paket aktif setelah admin "
                "memverifikasi (tidak otomatis). Berlaku 24 jam.",
          tombol)


def layar_topup(chat, uid, manual_saja=False):
    tombol = []
    if pembayaran.aktif() and not manual_saja:
        for n in pembayaran.NOMINAL_PILIHAN_QRIS:
            tombol.append([(f"⚡ QRIS Rp{_rp(n)} — {_rp(n)} kredit",
                            f"tu_{n}")])
        for kunci, info in fitur.PAKET.items():
            tombol.append([(f"⚡ QRIS Paket {info['nama']} "
                            f"Rp{_rp(info['harga_rp'])}",
                            f"tp_{kunci}")])
        tombol.append([("🧾 Invoice Manual / Rp5.000", "topup_manual")])
        teks = (f"⚡ TOP UP QRIS OTOMATIS\n💰 Saldo: {_rp(saldo(uid))} kredit\n"
                "1 kredit = Rp1. Bayar QRIS, kredit/paket masuk otomatis "
                "setelah gateway mengonfirmasi. QRIS mulai Rp10.000; "
                "Rp5.000 lewat invoice manual.")
    else:
        for n in fitur.NOMINAL_MANUAL:
            tombol.append([(f"🧾 Manual Rp{_rp(n)} — {_rp(n)} kredit",
                            f"tm_{n}")])
        for kunci, info in fitur.PAKET.items():
            tombol.append([(f"🧾 Manual Paket {info['nama']} "
                            f"Rp{_rp(info['harga_rp'])}",
                            f"tmp_{kunci}")])
        teks = (f"🧾 TOP UP & PAKET\n💰 Saldo: {_rp(saldo(uid))} kredit\n"
                + ("QRIS otomatis belum aktif. " if not pembayaran.aktif()
                   else "")
                + "Buat invoice manual, transfer, lalu kirim bukti ke "
                  "admin. Kredit/paket aktif setelah verifikasi admin.")
    tombol.append([("⬅️ Menu Utama", "menu")])
    kirim(chat, teks, tombol)

def layar_admin(chat, uid):
    if uid not in ADMIN_IDS:
        kirim(chat, "Panel admin hanya untuk admin PIN MEDIA.",
              [[("⬅️ Menu Utama", "menu")]]); return
    r = dompet.ringkasan_admin(db())
    tertahan = katalog.daftar_tertahan()
    stok = _stok_supplier_admin()
    stok_teks = ("tidak terjangkau" if not stok["terjangkau"] or
                 stok["saldo"] is None else
                 f"{_rp(stok['saldo'])} kredit ({stok['level']})")
    stok_warn = ("\n⚠️ " + stok["peringatan"]) if stok["peringatan"] else ""
    kirim(chat, "🛠 ADMIN PIN MEDIA AI\n————————————\n"
                f"👥 User: {_rp(r['total_user'])} • 💰 Kredit beredar: {_rp(r['total_kredit'])}\n"
                f"🪙 Poin beredar: {_rp(r['total_poin'])}\n"
                f"🧾 Order: {r['order_per_status']}\n"
                f"💸 Pencairan menunggu: {r['cair_menunggu']} (Rp{_rp(r['cair_total_rp'])})\n"
                f"🏷 Harga tertahan (>20%): {len(tertahan)}\n"
                f"📦 Stok render: {stok_teks} • pakai 7 hari: "
                f"{_rp(stok['pemakaian_7_hari'])} kredit{stok_warn}\n"
                f"⚡ QRIS: {'AKTIF' if pembayaran.aktif() else 'nonaktif'} "
                f"({pembayaran.status_admin(db())['provider'] or '-'} "
                f"{pembayaran.status_admin(db())['mode']}; menunggu "
                f"{pembayaran.status_admin(db())['menunggu_qris']['jumlah']}, "
                f"perlu cek {pembayaran.status_admin(db())['perlu_cek']})",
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

_STOK_CACHE = {"ts": 0, "saldo": None}
def _saldo_stok_supplier(sumber="", paksa=False):
    """Saldo stok supplier internal. KHUSUS admin/cek sebelum generate;
    tidak pernah dikirim ke user. Snapshot dicatat untuk riwayat
    pemakaian admin. Cache 60 detik agar panel admin tidak menghajar
    supplier; paksa=True untuk tombol Cek Ulang."""
    kini = time.time()
    if not paksa and _STOK_CACHE["saldo"] is not None and \
            kini - _STOK_CACHE["ts"] < 60:
        return _STOK_CACHE["saldo"]
    if not MULLER_KEY:
        raise RuntimeError("kunci sistem render belum terisi")
    stok = int(mcp("cek_saldo", {}).get("balance", 0))
    _STOK_CACHE.update(ts=kini, saldo=stok)
    try:
        stok_supplier.catat(db(), stok, sumber or "cek")
    except Exception:
        pass
    return stok
def _stok_supplier_admin(paksa=False):
    """Ringkasan stok untuk panel admin saja (saldo, peringatan
    rendah/kritis, riwayat pemakaian). Supplier tak terjangkau ->
    tampilkan snapshot terakhir dengan tanda tidak terjangkau."""
    try:
        saldo = _saldo_stok_supplier("panel-admin", paksa=paksa)
        return stok_supplier.ringkasan(
            db(), saldo=saldo, diperiksa=int(_STOK_CACHE["ts"]),
            terjangkau=True)
    except Exception:
        return stok_supplier.ringkasan(db(), terjangkau=False)

TERAKHIR = {}
def tombol_lagi():
    return {"inline_keyboard":[[{"text":"🔁 Buat Lagi (setting sama)","callback_data":"buat_lagi"},{"text":"✏️ Ubah Prompt","callback_data":"ubah_prompt"}]]}
def generate(chat, uid, cbkey, prompt):
    TERAKHIR[uid] = (cbkey, prompt)
    model, jenis, harga, durasi = MODELS[cbkey]
    if saldo(uid) < harga:
        kirim(chat, f"💰 Saldo kamu {saldo(uid):,} kredit, butuh {harga:,} kredit. Top up dulu ya.".replace(",","."), [[("⚡ Top Up","topup")],[("⬅️ Menu Utama","menu")]]); return
    try:
        stok = _saldo_stok_supplier("generate")
    except Exception:
        stok = 0
    if stok < harga:
        kirim(chat, "⏳ Server generate sedang antre/stok menipis. Kreditmu tidak dipotong, coba lagi beberapa saat.", [[("⬅️ Menu Utama","menu")]])
        for a in ADMIN_IDS:
            try: api("sendMessage", {"chat_id": a, "text": f"⚠️ Stok render PIN MEDIA menipis: {stok} kredit. Segera top-up stok."})
            except Exception: pass
        return
    # Order dibuat + kredit dipotong atomik SEBELUM Muller dimulai.
    oid, status = dompet.buat_order(db(), uid, chat, cbkey, jenis, harga,
                                    prompt, "bot", _idem_bot(uid, cbkey, prompt),
                                    rasio="9:16", durasi=durasi)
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
                    if not (isinstance(url, str) and url.startswith("https://")):
                        continue  # sukses tanpa URL: pantau terus, jangan tagih hasil kosong
                    dompet.selesai_order(db(), oid, url)
                    if kirim_hasil(chat, url, jenis): return
                    api("sendMessage", {"chat_id": chat, "text": f"✅ Generate selesai! Hasil: {url}"}); return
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
    metode = ("sendVideo" if jenis == "video" else
              "sendAudio" if jenis in ("musik", "audio") else "sendPhoto")
    kunci = ("video" if jenis == "video" else
             "audio" if jenis in ("musik", "audio") else "photo")
    try:
        api(metode, {"chat_id":chat, kunci:url, "caption":"✅ Hasil generate PIN MEDIA AI", "reply_markup": tombol_lagi()}); return True
    except Exception:
        pass
    try:
        import tempfile, os as _os
        # URL hasil supplier tetap divalidasi anti-SSRF + batas ukuran;
        # jangan urlopen mentah (host internal / file raksasa).
        data, _mime = fitur.unduh_media_publik(str(url or ""))
        ext = ".mp4" if jenis == "video" else ".mp3" if jenis in ("musik", "audio") else ".jpg"
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as f:
            f.write(data); path=f.name
        with open(path,"rb") as fh:
            r = SESI.post(f"https://api.telegram.org/bot{TOKEN}/{metode}", data={"chat_id":chat,"caption":"✅ Hasil generate PIN MEDIA AI"}, files={kunci:fh}, timeout=600)
        _os.unlink(path)
        return r.json().get("ok", False)
    except Exception:
        try: api("sendMessage", {"chat_id":chat, "text":f"✅ Generate selesai! Hasil: {url}"}); return True
        except Exception: return False
def _kirim_hasil_telegram(oid):
    """Kirim hasil order web ke Telegram pemilik, tepat sekali.

    Hanya order yang saat generate mencentang toggle dan uid-nya
    akun Telegram (uid positif hasil sambung bot). Gagal kirim
    melepas klaim agar cek berikutnya mencoba lagi.
    """
    try:
        o = dompet.ambil_order(db(), oid)
        if not o or o["status"] != "succeeded" or not o.get("url"):
            return False
        if not o.get("kirim_telegram") or not o["uid"] or o["uid"] <= 0:
            return False
        if not TOKEN:
            return False
        if not dompet.klaim_kirim_telegram(db(), oid):
            return False
        jenis = o.get("jenis") or MODELS.get(o["cbkey"], ("", "video", 0, 0))[1]
        if kirim_hasil(o["uid"], o["url"], jenis):
            return True
        dompet.lepas_klaim_telegram(db(), oid)
        return False
    except Exception:
        try: dompet.lepas_klaim_telegram(db(), oid)
        except Exception: pass
        return False


def _jadwalkan_kirim_telegram(oid):
    threading.Thread(target=_kirim_hasil_telegram, args=(oid,),
                     daemon=True).start()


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
                    if cbkey in ("motion_grafis", "faceless_video"):
                        layanan = "motion" if cbkey == "motion_grafis" else "faceless"
                        tabel = "motion_scripts" if cbkey == "motion_grafis" else "faceless_scripts"
                        st = rest("GET", f"/{layanan}/" + str(moid))
                        status_m = str(st.get("status", "")).lower()
                        url = st.get("video_url") or (st.get("output") or {}).get("url", "")
                        if status_m in ("completed", "succeeded", "success", "done") \
                                and isinstance(url, str) \
                                and url.startswith("https://"):
                            c = _web_db(db())
                            c.execute(f"UPDATE {tabel} SET status='completed', "
                                      "caption=?, hashtags=?, updated=? WHERE order_oid=?",
                                      (str(st.get("caption") or "")[:2000],
                                       json.dumps(st.get("hashtags") or [])[:2000],
                                       int(time.time()), oid))
                            c.commit()
                        elif status_m in ("failed", "gagal", "error", "rejected"):
                            c = _web_db(db())
                            c.execute(f"UPDATE {tabel} SET status='failed', "
                                      "updated=? WHERE order_oid=?",
                                      (int(time.time()), oid))
                            c.commit()
                    elif cbkey.startswith(("m_mc", "f_")) or source == "bot-rest":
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
                    if not (isinstance(url, str)
                            and url.startswith("https://")):
                        continue  # sukses tanpa URL: pantau terus s.d. refund timeout
                    dompet.selesai_order(db(), oid, url)
                    if chat and source == "bot":
                        kirim_hasil(chat, url, jenis)
                    elif o.get("kirim_telegram"):
                        _jadwalkan_kirim_telegram(oid)
                    return
                if status_m in ("gagal", "failed", "error", "rejected"):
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
    try: stok = _saldo_stok_supplier("generate")
    except Exception: stok = 0
    if stok < total:
        kirim(chat, f"⚠️ Contoh asli batal: stok render PIN MEDIA {stok:,} kredit, butuh ±{total:,} kredit (batas atas harga jual). Top-up stok dulu, tidak ada kredit terpotong.".replace(",","."), [[("⬅️ Menu Utama","menu")]]); return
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

def unggah_muller_info(data, nama):
    import uuid
    b = uuid.uuid4().hex
    nama_aman = "".join(ch if ch.isalnum() or ch in "._-" else "_"
                        for ch in str(nama or "media"))[-100:] or "media"
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{nama_aman}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    req = urllib.request.Request("https://mullerai.id/api/open/v1/uploads", data=body, method="POST",
        headers={"Authorization":"Bearer "+MULLER_KEY, "Content-Type": f"multipart/form-data; boundary={b}",
                 "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"})
    return json.loads(urllib.request.urlopen(req, timeout=180).read())

def unggah_muller(data, nama):
    return unggah_muller_info(data, nama)["id"]

def generate_mc(chat, uid, cbkey, foto_id, video_id):
    model, jenis, harga, durasi = MODELS[cbkey]
    oid, status = dompet.buat_order(db(), uid, chat, cbkey, "video", harga,
                                    "", "bot-rest", _idem_bot(uid, cbkey, f"{foto_id}|{video_id}"),
                                    rasio="9:16", durasi=durasi)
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
                    if not (isinstance(url, str) and url.startswith("https://")):
                        continue  # sukses tanpa URL: pantau terus, jangan tagih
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
                                    prompt, "bot-rest", _idem_bot(uid, cbkey, bahan),
                                    rasio="9:16", durasi=durasi)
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
                    if not (isinstance(url, str) and url.startswith("https://")):
                        continue  # sukses tanpa URL: pantau terus, jangan tagih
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


def minta_hak_download(chat, uid, url):
    try:
        terdeteksi = fitur.deteksi_platform_downloader(url)
    except Exception as e:
        kirim(chat, "❌ " + katalog.teks_tampil(e),
              [[("⬇️ Download Lagi", "download")],
               [("⬅️ Menu Utama", "menu")]])
        return
    if not terdeteksi:
        kirim(chat, "❌ Link tidak didukung. Kirim link video publik "
                    "TikTok, Instagram Reels, atau Facebook Reels. "
                    "YouTube/Shorts sementara tidak tersedia.",
              [[("⬇️ Download Lagi", "download")],
               [("⬅️ Menu Utama", "menu")]])
        return
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, "
              "cbkey TEXT, tahap TEXT, foto TEXT)")
    c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) "
              "VALUES(?,?,?,?)", (uid, "download", "hak", terdeteksi[2]))
    c.commit()
    kirim(chat,
          f"⬇️ {terdeteksi[1]}\n\n"
          "Pernyataan hak: konten ini milik saya atau saya punya "
          "izin/hak untuk mengunduh dan menyimpannya.\n\n"
          "Konten privat, login, DRM/paywall, live, playlist, dan "
          "penghapusan watermark tidak didukung.",
          [[("✅ Saya pemilik / berizin", "download_hak_ya")],
           [("❌ Batal", "menu")]])


def unduh_video(chat, uid, url):
    # Dipanggil hanya setelah tombol pernyataan hak ditekan.
    def kerja():
        try:
            kirim(chat, "⏳ Mengunduh video, tunggu sebentar...")
            kode, hasil = fitur.unduh_ke_aset(
                db(), uid, url, "", True,
                batas_bytes=50 * 1024 * 1024)
            if kode >= 400:
                kirim(chat, "❌ " + str(hasil.get("error") or
                                        "Gagal mengunduh."),
                      [[("⬇️ Download Lagi", "download")],
                       [("⬅️ Menu Utama", "menu")]])
                return
            info = fitur.info_media(db(), hasil["order_id"],
                                    viewer_uid=uid)
            if not info:
                raise RuntimeError("file hasil tidak ditemukan")
            with open(info["path"], "rb") as fh:
                SESI.post(
                    f"https://api.telegram.org/bot{TOKEN}/sendVideo",
                    data={"chat_id": chat,
                          "caption": "✅ Selesai! Tersimpan di Riwayat & "
                                     "Aset Saya PIN MEDIA."},
                    files={"video": fh}, timeout=600)
            kirim(chat, "Mau unduh video lain?",
                  [[("⬇️ Download Lagi", "download")],
                   [("⬅️ Menu Utama", "menu")]])
        except Exception:
            kirim(chat, "❌ Gagal mengunduh. Coba link lain ya.",
                  [[("⬇️ Download Lagi", "download")],
                   [("⬅️ Menu Utama", "menu")]])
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
            tipe_chat = ((msg.get("chat") or cb.get("message", {}).get("chat") or {}).get("type") or "private")
            if tipe_chat != "private" and (
                    teks.startswith(("/web", "/admin", "/tambah", "/saldo", "/poin", "/topup"))
                    or data.startswith(("admin", "poin_cair", "poin_tukar", "tu_", "tp_", "tm_", "tmp_", "topup", "qris_cek_"))):
                # Kode login web/saldo/admin tidak boleh bocor ke grup.
                kirim(chat, "🔒 Perintah itu hanya bisa dipakai di chat pribadi dengan bot.")
                continue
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
            elif data == "topup_manual":
                layar_topup(chat, uid, manual_saja=True)
            elif data.startswith("tu_") and data[3:].isdigit():
                nama_tg = (cb.get("from") or {}).get("first_name") or ""
                _mulai_checkout_qris_bot(chat, uid, int(data[3:]),
                                         nama_telegram=nama_tg)
            elif data.startswith("tp_") and data[3:] in fitur.PAKET:
                nama_tg = (cb.get("from") or {}).get("first_name") or ""
                _mulai_checkout_qris_bot(chat, uid, paket=data[3:],
                                         nama_telegram=nama_tg)
            elif data.startswith("tmp_") and data[4:] in fitur.PAKET:
                _kirim_invoice_manual_bot(chat, uid, paket=data[4:])
            elif data.startswith("tm_") and data[3:].isdigit():
                _kirim_invoice_manual_bot(chat, uid, int(data[3:]))
            elif data.startswith("qris_cek_"):
                ref = data[len("qris_cek_"):]
                inv = fitur.invoice_milik(_web_db(db()), ref, uid)
                if not inv:
                    kirim(chat, "Invoice tidak ditemukan di akun kamu.",
                          [[("⬅️ Kembali", "topup")]])
                else:
                    hasil = pembayaran.cek_status_invoice(db(), ref)
                    hasil = fitur._serial_invoice(
                        pembayaran._baris_invoice(db(), ref))
                    kirim(chat, f"🔎 Invoice {ref}: {hasil['status']}\n"
                                f"💰 Saldo: {_rp(saldo(uid))} kredit\n"
                                + (hasil.get("instruksi") or ""),
                          _tombol_invoice_bot(hasil))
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
                 "eko_lip": ("🎙 LIPSYNC & PERJELAS", [("🎙 Lipsync HD · 320/detik","m_lipsync")]),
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
                kirim(chat, "🎬 Kirim videonya sekarang\n\n• Kirim file video, atau tempel link TikTok / FB / IG.\n• Link YouTube sementara tidak tersedia, kirim file-nya saja.\n• Maksimal 1 menit.", [[("❌ Batal","prompt")]])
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
                kirim(chat, f"📲 VIDEO FACELESS\n💰 {saldo(uid):,} Kredit\n\nVideo tanpa wajah: gambar & video yang nyambung dengan kalimat, suara narasi, teks muncul per kata, dan musik latar. Cocok untuk TikTok, Reels, dan Shorts.\n\n1️⃣ Pilih jenis konten (tidak yakin? pilih Otomatis):\n30 dtk — mulai 1.400 kredit • 60 dtk — mulai 2.100 kredit • 120 dtk — mulai 3.500 kredit".replace(",","."),
                  [[("Otomatis","fl_Otomatis"),("Kata motivasi","fl_Kata motivasi")],[("Fakta unik","fl_Fakta unik"),("Daftar (5 hal...)","fl_Daftar")],[("Tips & cara","fl_Tips & cara"),("Cerita singkat","fl_Cerita singkat")],[("Edukasi","fl_Edukasi"),("Sejarah / tokoh","fl_Sejarah")],[("Renungan","fl_Renungan")],[("⬅️ Menu Utama", "menu")]])
            elif data.startswith("fl_"):
                jenis = data[3:]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,?)", (uid, "faceless", "topik", jenis)); c.commit()
                kirim(chat, f"Jenis: {jenis}\n2️⃣ Tulis tema videonya dalam satu kalimat.\n\nContoh:\n• 5 kebiasaan pagi orang produktif\n• Kenapa madu tidak pernah basi\n• Berani memulai walau belum siap", [[("❌ Batal","faceless")]])
            elif data == "motion":
                kirim(chat, f"✨ MOTION GRAFIS\n💰 {saldo(uid):,} Kredit\n\nVideo animasi: tulisan bergerak, kartu & grafik, ikon 3D, logo aplikasi, suara narasi, dan teks per kata. Info di naskah dicari dulu dari internet, jadi topik terbaru pun nyambung. Cocok untuk konten edukasi, teknologi, tutorial, dan perbandingan.\n\n1️⃣ Pilih gaya di bawah (tidak yakin? pilih Otomatis):\n30 dtk — mulai 1.400 kredit".replace(",","."),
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
                kirim(chat, "⬇️ DOWNLOAD VIDEO\n————————————\nKirim link video publik milikmu/berizin dari:\n• TikTok\n• Instagram Reels\n• Facebook Reels\n• YouTube / Shorts — sementara tidak tersedia (YouTube menolak alamat server kami; kami tidak memakai cookies/login untuk melewatinya)\n\nℹ️ Maks 20 menit, 1080p, 50 MB di bot, 10 video/jam. Hasil masuk Riwayat & Aset Saya. Konten privat, login, DRM/paywall, live, playlist, dan penghapusan watermark tidak didukung.\n\n👉 Kirim link-nya, lalu tekan pernyataan hak.", [[("🚫 Beli Layanan Tanpa Iklan (6.250 Kredit/Bulan)","download_noads")],[("❌ Batal","menu")]])
            elif data == "download_hak_ya":
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                row = c.execute("SELECT foto FROM gen_sesi WHERE id=? AND cbkey='download' AND tahap='hak'", (uid,)).fetchone()
                c.execute("DELETE FROM gen_sesi WHERE id=?", (uid,)); c.commit()
                if row and row[0]:
                    unduh_video(chat, uid, row[0])
                else:
                    kirim(chat, "Link download sudah kedaluwarsa. Kirim ulang link-nya ya.", [[("⬇️ Download", "download")], [("⬅️ Menu Utama", "menu")]])
            elif data == "download_noads":
                kirim(chat, "🚫 LAYANAN TANPA IKLAN\n6.250 Kredit/Bulan\n\nFitur ini segera aktif. Sementara download tetap bisa dipakai gratis.", [[("⬅️ Kembali","download")]])
            elif data in ("multi_foto","video_acuan","ubah_foto","foto_model","suara","perjelas","klip_yt"):
                info = {
                 "multi_foto": ("🧩 MULTI FOTO KE VIDEO", "Gabungkan beberapa foto jadi satu video bergerak (transisi halus antar foto). Cocok untuk katalog produk & slideshow premium.\n\n💰 Harga usul: mulai 520 kredit/video\n📩 Kirim 2–6 foto sekarang, urut sesuai alur video."),
                 "video_acuan": ("🎞 VIDEO ACUAN", "Buat video baru mengikuti gaya, gerakan & sudut kamera video acuanmu.\n\n💰 Harga usul: mulai 940 kredit/15 detik\n📩 Kirim video acuannya sekarang."),
                 "ubah_foto": ("✨ UBAH FOTO AI", "Ubah foto jadi gaya lain: anime, kartun, lukisan, vintage, dan lainnya.\n\n💰 Harga usul: 200–450 kredit/foto\n📩 Kirim fotonya sekarang."),
                 "foto_model": ("📸 FOTO MODEL AI", "Foto produkmu dipakai model AI: baju, tas, aksesoris tampil seperti photoshoot.\n\n💰 Harga usul: 260–640 kredit/foto\n📩 Kirim foto produkmu sekarang."),
                 "suara": ("🎙 STUDIO SUARA", "Buat lagu AI, narasi suara, dan kloning suara untuk kontenmu.\n\n💰 Harga usul: lagu 1.560 kredit • kloning suara 810 kredit\n📩 Tulis lirik/tema lagunya sekarang."),
                 "perjelas": ("🔎 UPSCALE VIDEO", "Jernihkan video buram jadi 1080p/2K/4K, isi & gerakan tetap sama. Maks 60 detik, tanpa prompt.\n\n💰 Mulai 240 kredit/detik (1080p)\n🌐 Upload & generate di web PIN MEDIA (saldo sama):\nhttps://pinmedia.biz.id/#/ai-editing\nPilih kartu Upscale video, upload video, pilih resolusi, estimasi total tampil sebelum generate."),
                 "klip_yt": ("✂️ KLIP YOUTUBE", "Ubah video YouTube panjang jadi klip pendek 9:16 siap posting, lengkap subtitle.\n\n💰 Harga usul: 500 kredit/klip\n⚠️ Sementara belum bisa jalan: YouTube menolak alamat server kami dan kami tidak memakai cookies/login untuk melewatinya.\n📩 Tempel link YouTube-nya untuk daftar tunggu."),
                }[data]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                peta = {"multi_foto":"f_multi","video_acuan":"f_ref","ubah_foto":"f_transform","foto_model":"f_model","suara":"f_voice"}
                if data == "perjelas":
                    # Upscale Video per-detik hanya di web: durasi &
                    # resolusi menentukan harga, bot tidak menagih flat.
                    c.execute("DELETE FROM gen_sesi WHERE id=?", (uid,)); c.commit()
                else:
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
                kirim(chat, "🙂 PROFIL SAYA\nKredit, riwayat, aset, Prompt Tool gratis, dan akun kamu ada di sini.\n\n🌐 Mau login di web pinmedia.biz.id? Tap tombol SAMBUNGKAN KE WEB di bawah untuk dapat kode login.", [[("💰 KREDIT", "profil_kredit"), ("🕐 RIWAYAT", "profil_riwayat")], [("🌐 SAMBUNGKAN KE WEB — KODE LOGIN", "profil_web")], [("📁 ASET SAYA", "profil_aset")], [("✨ PROMPT TOOL GRATIS", "prompt")], [("🪪 CEK ID", "profil_id")], [("⬅️ Menu Utama", "menu")]])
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
                    kirim(chat, "🏷 Tidak ada perubahan harga besar yang ditahan. Katalog mengikuti biaya sistem render internal + margin layanan.",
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
            elif data in MODELS and not katalog.tersedia_model(data):
                kirim(chat, f"⚠️ {katalog.nama_tampil(data)} sedang tidak tersedia. Pilih model lain ya, kredit tidak dipotong.",
                      [[("⬅️ Menu Utama", "menu")]])
            elif data in MODELS:
                model, jenis, harga, durasi = MODELS[data]
                c = db(); c.execute("CREATE TABLE IF NOT EXISTS gen_sesi(id INTEGER PRIMARY KEY, cbkey TEXT, tahap TEXT, foto TEXT)")
                c.execute("INSERT OR REPLACE INTO gen_sesi(id,cbkey,tahap,foto) VALUES(?,?,?,NULL)", (uid, data, "foto" if data in MC_KEYS else "prompt")); c.commit()
                if data in MC_KEYS:
                    batas = "15 detik / 10 MB" if data == "m_wanmotion" else "30 detik / 20 MB"
                    kirim(chat, f"✅ 🔥 MOTION CONTROL\n━━━━━━━━━━━━━━\n🖼 Langkah 1: Kirim GAMBAR Referensi\nSilakan kirimkan foto karakter yang ingin digerakkan.\n\n💡 Tips: tubuh terlihat jelas & terang (maks 10 MB), video referensi maks {batas}, satu adegan tanpa potongan (hasil berhenti di pergantian adegan).\n\nBiaya: {harga:,} kredit • Saldo: {saldo(uid):,} kredit".replace(",","."), [[("⬅️ Kembali","video_eko"),("🔄 Ulang",data),("⬅️ Menu Utama","menu")]])
                else:
                    kirim(chat, f"✅ KONFIRMASI GENERATE\n━━━━━━━━━━━━━━\nModel: {katalog.nama_tampil(data, model)}\nJenis: {jenis}" + (f" • Durasi {durasi} detik" if durasi else "") + f"\n💰 Biaya: {harga:,} kredit\n👛 Saldo sekarang: {saldo(uid):,} kredit\n👛 Saldo sesudah: {saldo(uid)-harga:,} kredit\n\nKredit baru dipotong setelah kamu kirim prompt. Gagal render = kredit kembali otomatis.".replace(",","."),
                      [[(f"🚀 LANJUTKAN · {harga:,} Kredit".replace(",","."), "gen_"+data)],[("⬅️ Batal","menu")]])
            elif data.startswith("gen_") and data[4:] in MODELS and not katalog.tersedia_model(data[4:]):
                kirim(chat, f"⚠️ {katalog.nama_tampil(data[4:])} sedang tidak tersedia. Pilih model lain ya, kredit tidak dipotong.",
                      [[("⬅️ Menu Utama", "menu")]])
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
                    if grow[0] == "qris":
                        try:
                            state = json.loads(grow[2] or "{}")
                        except Exception:
                            state = {}
                        if grow[1] == "email":
                            if not pembayaran.email_valid(teks.strip()):
                                _minta_data_checkout_bot(chat, uid, state, "email")
                            else:
                                state["email"] = teks.strip().lower()
                                if pembayaran.provider() == "ipaymu" and not state.get("telepon"):
                                    _minta_data_checkout_bot(chat, uid, state, "telepon")
                                else:
                                    _lanjut_checkout_qris_bot(chat, uid, state)
                        elif grow[1] == "telepon":
                            telepon = pembayaran.normalisasi_telepon(teks.strip())
                            if not telepon:
                                _minta_data_checkout_bot(chat, uid, state, "telepon")
                            else:
                                state["telepon"] = telepon
                                _lanjut_checkout_qris_bot(chat, uid, state)
                        else:
                            layar_topup(chat, uid)
                    elif grow[0] == "download":
                        minta_hak_download(chat, uid, teks.strip())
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
                        halaman = "video-faceless" if grow[0] == "faceless" else "motion-grafis"
                        kirim(chat, "✅ Tema diterima. Naskah gratis, suara narasi, musik/teks, revisi, dan render diselesaikan di web PIN MEDIA (saldo sama):\nhttps://pinmedia.biz.id/#/" + halaman + "\n\nKredit belum dipotong. Di web kamu bisa baca naskah dulu sebelum menyetujui render.", [[("⬅️ Menu Utama","menu")]])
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
# Semua penawaran katalog (selain fitur internal f_*) bisa digenerate
# di web. Nama tampil PIN MEDIA; slug supplier tidak dirender.
WEB_MODELS = {k: katalog.nama_tampil(k) for k in katalog.PENAWARAN
              if not k.startswith("f_")}
WEB_ASPECTS = {"auto", "original", "9:16", "16:9", "1:1", "3:4", "4:3",
               "2:3", "3:2", "4:5", "5:4", "21:9"}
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
    c.execute("CREATE TABLE IF NOT EXISTS web_email_otps(email TEXT PRIMARY KEY, mode TEXT, nama TEXT, code_hash TEXT, expires INTEGER, attempts INTEGER DEFAULT 0, created INTEGER)")
    # Log permintaan OTP untuk rate limit persisten (bertahan restart):
    # email + hash IP saja, kode tidak pernah dicatat.
    c.execute("CREATE TABLE IF NOT EXISTS web_email_otp_log(email TEXT, ip_hash TEXT, created INTEGER)")
    # Alias hasil penggabungan akun terbelah (mis. Google membuat uid web
    # baru padahal saldo/order ada di uid bot/lama). Baris lama tidak
    # dihapus: alias menunjuk uid kanonik pemilik saldo & order.
    c.execute("CREATE TABLE IF NOT EXISTS user_aliases(alias_uid INTEGER PRIMARY KEY, canonical_uid INTEGER NOT NULL, created INTEGER, alasan TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS user_merges(id INTEGER PRIMARY KEY AUTOINCREMENT, source_uid INTEGER, target_uid INTEGER, kredit INTEGER, poin INTEGER, orders INTEGER, alasan TEXT, created INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS web_profiles(uid INTEGER PRIMARY KEY, bio TEXT, paket TEXT DEFAULT 'Basic', updated INTEGER)")
    # Kepemilikan media referensi supplier: media_id berada di namespace
    # bersama akun supplier kita, jadi server wajib memastikan media
    # yang dipakai generate memang diupload user itu sendiri.
    c.execute("CREATE TABLE IF NOT EXISTS web_media_uploads(media_id TEXT, uid INTEGER, kind TEXT, created INTEGER, PRIMARY KEY(media_id,uid))")
    try: c.execute("ALTER TABLE web_media_uploads ADD COLUMN duration_seconds REAL")
    except Exception: pass
    c.execute("CREATE TABLE IF NOT EXISTS web_saved_assets(uid INTEGER, oid TEXT, created INTEGER, PRIMARY KEY(uid,oid))")
    # Gudang Prompt Pribadi: simpanan prompt milik akun (terpisah dari
    # Prompt Tool gratis/template 320 yang lokal & untuk semua orang).
    # Hanya pemilik uid yang bisa membaca/mengubah barisnya.
    c.execute("""CREATE TABLE IF NOT EXISTS web_prompt_pribadi(
        id TEXT PRIMARY KEY, uid INTEGER NOT NULL, judul TEXT,
        isi TEXT NOT NULL, jenis TEXT DEFAULT 'gambar',
        model_key TEXT, rasio TEXT, favorit INTEGER DEFAULT 0,
        created INTEGER, updated INTEGER)""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_web_prompt_pribadi_uid "
              "ON web_prompt_pribadi(uid, favorit, updated)")
    # Draft Motion Grafis: naskah gratis dulu, kredit baru dipotong
    # saat user menyetujui render. supplier_id tidak pernah dirender
    # ke browser; harga jual dikunci saat draft dibuat.
    c.execute("""CREATE TABLE IF NOT EXISTS motion_scripts(
        id TEXT PRIMARY KEY, uid INTEGER, supplier_id TEXT, topic TEXT,
        style TEXT, duration INTEGER, ai TEXT, voice TEXT,
        news_context INTEGER DEFAULT 0, title TEXT, script_json TEXT,
        estimated_seconds INTEGER, harga_supplier INTEGER,
        harga_jual INTEGER, free_revisions INTEGER DEFAULT 0,
        status TEXT DEFAULT 'draft', order_oid TEXT,
        caption TEXT, hashtags TEXT, created INTEGER, updated INTEGER)""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_motion_scripts_uid "
              "ON motion_scripts(uid, created)")
    # Draft Video Faceless supplier: pola sama Motion Grafis (naskah
    # gratis, kredit dipotong saat approve), tabel terpisah karena
    # jenis konten + mode media stok/sendiri.
    c.execute("""CREATE TABLE IF NOT EXISTS faceless_scripts(
        id TEXT PRIMARY KEY, uid INTEGER, supplier_id TEXT, topic TEXT,
        content_type TEXT, duration INTEGER, ai TEXT, voice TEXT,
        media_mode TEXT DEFAULT 'mix', title TEXT, script_json TEXT,
        estimated_seconds INTEGER, harga_supplier INTEGER,
        harga_jual INTEGER, free_revisions INTEGER DEFAULT 0,
        status TEXT DEFAULT 'draft', order_oid TEXT,
        caption TEXT, hashtags TEXT, created INTEGER, updated INTEGER)""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_faceless_scripts_uid "
              "ON faceless_scripts(uid, created)")
    for kol, tipe in (("google_sub", "TEXT"), ("nama", "TEXT")):
        try: c.execute(f"ALTER TABLE web_accounts ADD COLUMN {kol} {tipe}")
        except Exception: pass
    try: c.execute("ALTER TABLE web_oauth_states ADD COLUMN link_uid INTEGER")
    except Exception: pass
    # Skema lama: web_accounts.uid UNIQUE -> satu uid hanya boleh punya
    # satu identitas login, sehingga Google tidak bisa menempel ke akun
    # bot/lama dan terpaksa membuat uid baru bersaldo 0. Bangun ulang
    # tabel tanpa UNIQUE(uid); semua baris dipertahankan apa adanya.
    _sql_akun = c.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='web_accounts'"
    ).fetchone()
    if _sql_akun and "uid INTEGER UNIQUE" in (_sql_akun[0] or ""):
        try:
            c.execute("BEGIN IMMEDIATE")
            c.execute("DROP TABLE IF EXISTS web_accounts_baru")
            c.execute("CREATE TABLE web_accounts_baru(id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL, pw_hash TEXT NOT NULL, uid INTEGER NOT NULL, created INTEGER, last_login INTEGER, google_sub TEXT, nama TEXT)")
            c.execute("INSERT INTO web_accounts_baru(id,email,pw_hash,uid,created,last_login,google_sub,nama) SELECT id,email,pw_hash,uid,created,last_login,google_sub,nama FROM web_accounts")
            c.execute("DROP TABLE web_accounts")
            c.execute("ALTER TABLE web_accounts_baru RENAME TO web_accounts")
            c.execute("COMMIT")
        except Exception:
            try: c.execute("ROLLBACK")
            except Exception: pass
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_web_accounts_google_sub ON web_accounts(google_sub) WHERE google_sub IS NOT NULL")
    c.execute("CREATE INDEX IF NOT EXISTS idx_web_accounts_uid ON web_accounts(uid)")
    c.execute("CREATE TABLE IF NOT EXISTS orders(oid TEXT PRIMARY KEY, uid INTEGER, chat INTEGER, cbkey TEXT, harga INTEGER, status TEXT)")
    for kol, tipe in (("prompt", "TEXT"), ("source", "TEXT"), ("url", "TEXT"), ("idem", "TEXT"), ("jenis", "TEXT"), ("dibuat", "INTEGER")):
        try: c.execute(f"ALTER TABLE orders ADD COLUMN {kol} {tipe}")
        except Exception: pass
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_orders_idem ON orders(uid, idem) WHERE idem IS NOT NULL")
    fitur.migrasi(c)
    jira_support.migrasi(c)
    return c
def _durasi_video_bytes(raw):
    """Durasi detik dari isi file MP4/MOV/WebM; None bila tak terbaca.

    Diukur server dari file asli (bukan angka kiriman browser) untuk
    harga model yang menagih detik video acuan. MP4/MOV dibaca dari
    box mvhd; WebM dari elemen EBML Info (TimecodeScale + Duration).
    """
    try:
        raw = bytes(raw or b"")
        if len(raw) < 16:
            return None
        if raw[4:8] == b"ftyp":
            # Cari mvhd di mana pun (moov bisa di akhir file).
            pos = 0
            while True:
                i = raw.find(b"mvhd", pos)
                if i < 0 or i + 24 > len(raw):
                    return None
                versi = raw[i + 4]
                if versi == 1 and i + 36 <= len(raw):
                    skala = int.from_bytes(raw[i + 24:i + 28], "big")
                    durasi = int.from_bytes(raw[i + 28:i + 36], "big")
                elif versi == 0:
                    skala = int.from_bytes(raw[i + 16:i + 20], "big")
                    durasi = int.from_bytes(raw[i + 20:i + 24], "big")
                else:
                    pos = i + 4; continue
                if skala > 0 and durasi > 0:
                    detik = durasi / skala
                    return detik if 0 < detik <= 86400 else None
                pos = i + 4
        if raw[:4] == b"\x1a\x45\xdf\xa3":
            # EBML: ID + ukuran varint; telusuri elemen sampai Info.
            def _varint(buf, pos, untuk_id):
                if pos >= len(buf):
                    return None, pos
                b0 = buf[pos]
                if not b0:
                    return None, pos
                panjang = 1
                mask = 0x80
                while panjang <= 8 and not (b0 & mask):
                    mask >>= 1; panjang += 1
                if panjang > 8 or pos + panjang > len(buf):
                    return None, pos
                potong = buf[pos:pos + panjang]
                if untuk_id:
                    return potong, pos + panjang
                nilai = int.from_bytes(potong, "big") & ((1 << (7 * panjang)) - 1)
                if nilai == (1 << (7 * panjang)) - 1:
                    nilai = None  # ukuran tak diketahui (Segment)
                return nilai, pos + panjang
            skala_ns = 1000000  # bawaan EBML: 1 ms
            durasi_unit = None
            tumpuk = [(0, len(raw))]
            langkah = 0
            while tumpuk and langkah < 4000:
                langkah += 1
                pos, akhir = tumpuk.pop()
                while pos < akhir and langkah < 4000:
                    langkah += 1
                    eid, pos2 = _varint(raw, pos, True)
                    if eid is None:
                        break
                    ukuran, pos3 = _varint(raw, pos2, False)
                    if ukuran is None:
                        ukuran = akhir - pos3
                    isi_akhir = min(akhir, pos3 + ukuran)
                    if eid == b"\x2a\xd7\xb1" and ukuran <= 8:
                        skala_ns = int.from_bytes(raw[pos3:isi_akhir], "big") or skala_ns
                    elif eid == b"\x44\x89" and ukuran in (4, 8):
                        import struct as _struct
                        durasi_unit = _struct.unpack(
                            ">f" if ukuran == 4 else ">d",
                            raw[pos3:isi_akhir])[0]
                    elif eid in (b"\x1a\x45\xdf\xa3", b"\x18\x53\x80\x67",
                                 b"\x15\x49\xa9\x66"):
                        tumpuk.append((isi_akhir, akhir))
                        akhir = isi_akhir
                        pos = pos3
                        continue
                    pos = isi_akhir
                    if durasi_unit is not None and skala_ns:
                        detik = durasi_unit * skala_ns / 1e9
                        return detik if 0 < detik <= 86400 else None
            if durasi_unit is not None and skala_ns:
                detik = durasi_unit * skala_ns / 1e9
                return detik if 0 < detik <= 86400 else None
    except Exception:
        return None
    return None


def _catat_media_upload(uid, media_id, kind="", duration_seconds=None):
    if not media_id:
        return
    c = _web_db(db())
    c.execute("INSERT INTO web_media_uploads(media_id,uid,kind,created,duration_seconds) VALUES(?,?,?,?,?) "
              "ON CONFLICT(media_id,uid) DO UPDATE SET kind=excluded.kind, "
              "duration_seconds=COALESCE(excluded.duration_seconds, web_media_uploads.duration_seconds)",
              (str(media_id)[:200], uid, str(kind or "")[:20],
               int(time.time()),
               float(duration_seconds) if duration_seconds else None))
    c.commit()


def _durasi_media_upload(c, uid, media_id):
    try:
        row = c.execute(
            "SELECT duration_seconds FROM web_media_uploads "
            "WHERE media_id=? AND uid=?",
            (str(media_id or ""), uid)).fetchone()
        return float(row[0]) if row and row[0] else None
    except Exception:
        return None
def _media_milik_user(c, uid, media_id):
    media_id = str(media_id or "")
    if c.execute("SELECT 1 FROM web_media_uploads WHERE media_id=? AND uid=?",
                 (media_id, uid)).fetchone():
        return True
    try:
        return bool(c.execute(
            "SELECT 1 FROM web_characters WHERE reference_media_id=? AND uid=?",
            (media_id, uid)).fetchone())
    except Exception:
        return False
_EXT_MIME_REF = {"image/jpeg": "jpg", "image/png": "png",
                 "image/webp": "webp", "video/mp4": "mp4",
                 "video/quicktime": "mov", "video/webm": "webm",
                 "audio/mpeg": "mp3", "audio/wav": "wav",
                 "audio/mp4": "m4a", "audio/ogg": "ogg"}
_BATAS_REF = {"image": 20 * 1024 * 1024, "video": 100 * 1024 * 1024,
              "audio": 30 * 1024 * 1024}


def _impor_referensi(uid, data):
    """Ambil referensi Studio dari Aset Saya atau URL milik/berizin.

    Media diunggah ulang ke supplier dan dicatat sebagai milik user,
    sama seperti upload lokal. URL platform hanya video publik
    TikTok/Reels/Facebook (YouTube sementara tidak tersedia);
    privat/DRM/paywall tidak dilewati.
    """
    kind = str((data or {}).get("kind") or "").strip().lower()
    if kind not in _BATAS_REF:
        return 400, {"error": "Jenis referensi tidak valid."}
    if not MULLER_KEY:
        return 503, {"error": "Server upload belum tersambung."}
    c = _web_db(db())
    preview = ""
    nama = "Referensi"
    try:
        oid = str((data or {}).get("order_id") or "").strip()
        url = str((data or {}).get("url") or "").strip()
        if oid:
            formula_oid = str((data or {}).get("formula_order_id") or "").strip()
            if formula_oid:
                if not fitur.formula_media_boleh_remix(
                        c, uid, formula_oid, oid):
                    return 403, {"error": "Bahan formula ini belum terbuka "
                                          "untuk akunmu."}
                row = c.execute(
                    "SELECT url,status,prompt FROM orders WHERE oid=?",
                    (oid,)).fetchone()
            else:
                row = c.execute(
                    "SELECT url,status,prompt FROM orders WHERE oid=? AND uid=?",
                    (oid, uid)).fetchone()
            if not row or row[1] != "succeeded":
                return 404, {"error": "Aset tidak ditemukan."}
            info = fitur.info_media(c, oid, viewer_uid=uid,
                                    admin=bool(formula_oid))
            if info and os.path.isfile(info["path"]):
                if info["size_bytes"] > _BATAS_REF[kind]:
                    return 413, {"error": "Aset melewati batas ukuran referensi."}
                with open(info["path"], "rb") as fh:
                    raw = fh.read(_BATAS_REF[kind] + 1)
                mime = info["mime"]
                preview = "/media/" + oid
                nama = info["filename"]
            elif row[0]:
                raw, mime = fitur.unduh_media_publik(row[0])
                preview = row[0]
                nama = "Aset " + oid
            else:
                return 404, {"error": "File aset tidak tersedia."}
        elif url:
            if not (data or {}).get("hak"):
                return 400, {"error": "Centang pernyataan bahwa ini konten "
                                      "milikmu atau kamu punya izin/hak "
                                      "memakainya sebagai referensi."}
            terdeteksi = fitur.deteksi_platform_downloader(url)
            if terdeteksi:
                if kind != "video":
                    return 400, {"error": "Link platform hanya untuk "
                                          "referensi video."}
                raw, mime, meta = fitur.unduh_platform_data(
                    terdeteksi[2], batas_bytes=_BATAS_REF["video"])
                nama = (meta.get("judul") or "Video " + meta["label"])[:100]
            else:
                raw, mime = fitur.unduh_media_publik(url, blokir_platform=True)
                nama = "Referensi URL"
        else:
            return 400, {"error": "Pilih aset atau isi URL referensi."}
    except Exception as e:
        return 400, {"error": katalog.teks_tampil(e) or "Media referensi gagal diambil."}
    keluarga = str(mime or "").split("/", 1)[0]
    if keluarga != kind or mime not in _EXT_MIME_REF:
        return 400, {"error": "Isi media tidak sesuai jenis referensi "
                              "yang dipilih."}
    if not raw or len(raw) > _BATAS_REF[kind]:
        return 413, {"error": "Ukuran media melewati batas referensi."}
    if "." not in nama:
        nama = nama + "." + _EXT_MIME_REF[mime]
    try:
        hasil = unggah_muller_info(raw, nama)
    except Exception:
        return 502, {"error": "Upload referensi gagal. Coba lagi."}
    if not hasil.get("id"):
        return 502, {"error": "Upload referensi gagal. Coba lagi."}
    durasi_ref = _durasi_video_bytes(raw) if kind == "video" else None
    _catat_media_upload(uid, hasil["id"], kind, durasi_ref)
    return 201, {"id": hasil["id"], "kind": hasil.get("kind") or kind,
                 "nama": nama, "preview": preview,
                 "duration_seconds": durasi_ref,
                 "size_bytes": len(raw)}


def _uid_kanonik(c, uid):
    """Ikuti alias penggabungan sampai uid pemilik saldo/order saat ini."""
    try:
        uid = int(uid)
    except Exception:
        return uid
    for _ in range(20):
        try:
            row = c.execute("SELECT canonical_uid FROM user_aliases WHERE alias_uid=?",
                            (uid,)).fetchone()
        except Exception:
            return uid
        if not row or int(row[0]) == uid:
            return uid
        uid = int(row[0])
    return uid
_PROMPT_PRIBADI_JENIS = ("gambar", "video", "musik", "motion", "naskah",
                        "lainnya")
_PROMPT_PRIBADI_MAKS = 500
def _prompt_pribadi_baris(r):
    return {"id": r[0], "judul": r[1] or "", "isi": r[2] or "",
            "jenis": r[3] or "gambar", "model_key": r[4] or "",
            "rasio": r[5] or "", "favorit": bool(r[6]),
            "created": r[7], "updated": r[8]}
def _prompt_pribadi_validasi(data):
    """(dict bersih, None) atau (None, pesan error)."""
    if not isinstance(data, dict):
        return None, "Data prompt tidak valid."
    isi = str(data.get("isi") or "").strip()
    if not isi:
        return None, "Isi prompt wajib diisi."
    if len(isi) > 10000:
        return None, "Isi prompt maksimal 10.000 karakter."
    judul = str(data.get("judul") or "").strip()[:120]
    if not judul:
        judul = isi.splitlines()[0][:80]
    jenis = str(data.get("jenis") or "gambar").strip().lower()
    if jenis not in _PROMPT_PRIBADI_JENIS:
        jenis = "lainnya"
    return {"judul": judul, "isi": isi, "jenis": jenis,
            "model_key": str(data.get("model_key") or "").strip()[:80],
            "rasio": str(data.get("rasio") or "").strip()[:20],
            "favorit": 1 if data.get("favorit") is True else 0}, None
def prompt_pribadi_daftar(c, uid, q="", jenis="", favorit=False):
    sql = ("SELECT id,judul,isi,jenis,model_key,rasio,favorit,created,"
           "updated FROM web_prompt_pribadi WHERE uid=?")
    args = [uid]
    q = str(q or "").strip()[:100]
    if q:
        sql += " AND (judul LIKE ? ESCAPE '\\' OR isi LIKE ? ESCAPE '\\')"
        pola = "%" + q.replace("\\", "\\\\").replace("%", "\\%") \
                      .replace("_", "\\_") + "%"
        args += [pola, pola]
    if jenis in _PROMPT_PRIBADI_JENIS:
        sql += " AND jenis=?"; args.append(jenis)
    if favorit:
        sql += " AND favorit=1"
    sql += " ORDER BY favorit DESC, updated DESC LIMIT 500"
    rows = c.execute(sql, args).fetchall()
    total = c.execute("SELECT COUNT(*) FROM web_prompt_pribadi WHERE uid=?",
                      (uid,)).fetchone()[0]
    return {"prompt": [_prompt_pribadi_baris(r) for r in rows],
            "total": total, "maks": _PROMPT_PRIBADI_MAKS}
def prompt_pribadi_buat(c, uid, data):
    bersih, salah = _prompt_pribadi_validasi(data)
    if salah:
        return 400, {"error": salah}
    kini = int(time.time()); pid = _uuid.uuid4().hex
    try:
        # Savepoint: koneksi _web_db bisa sedang dalam transaksi migrasi.
        c.execute("SAVEPOINT gp_buat")
        jumlah = c.execute(
            "SELECT COUNT(*) FROM web_prompt_pribadi WHERE uid=?",
            (uid,)).fetchone()[0]
        if jumlah >= _PROMPT_PRIBADI_MAKS:
            c.execute("ROLLBACK TO gp_buat"); c.execute("RELEASE gp_buat")
            return 409, {"error": "Gudang Prompt Pribadi penuh "
                                  f"(maks {_PROMPT_PRIBADI_MAKS}). "
                                  "Hapus prompt lama dulu."}
        c.execute("INSERT INTO web_prompt_pribadi(id,uid,judul,isi,jenis,"
                  "model_key,rasio,favorit,created,updated) "
                  "VALUES(?,?,?,?,?,?,?,?,?,?)",
                  (pid, uid, bersih["judul"], bersih["isi"],
                   bersih["jenis"], bersih["model_key"], bersih["rasio"],
                   bersih["favorit"], kini, kini))
        c.execute("RELEASE gp_buat"); c.commit()
    except Exception:
        try:
            c.execute("ROLLBACK TO gp_buat"); c.execute("RELEASE gp_buat")
        except Exception: pass
        try: c.rollback()
        except Exception: pass
        return 500, {"error": "Prompt gagal disimpan. Coba lagi."}
    return 200, {"ok": True, "prompt": dict(bersih, id=pid,
                 favorit=bool(bersih["favorit"]),
                 created=kini, updated=kini)}
def prompt_pribadi_ubah(c, uid, pid, data):
    bersih, salah = _prompt_pribadi_validasi(data)
    if salah:
        return 400, {"error": salah}
    kini = int(time.time())
    cur = c.execute(
        "UPDATE web_prompt_pribadi SET judul=?,isi=?,jenis=?,model_key=?,"
        "rasio=?,favorit=?,updated=? WHERE id=? AND uid=?",
        (bersih["judul"], bersih["isi"], bersih["jenis"],
         bersih["model_key"], bersih["rasio"], bersih["favorit"], kini,
         str(pid or ""), uid))
    c.commit()
    if not cur.rowcount:
        return 404, {"error": "Prompt tidak ditemukan."}
    return 200, {"ok": True, "prompt": dict(bersih, id=str(pid),
                 favorit=bool(bersih["favorit"]), updated=kini)}
def prompt_pribadi_favorit(c, uid, pid, favorit):
    cur = c.execute(
        "UPDATE web_prompt_pribadi SET favorit=?,updated=? "
        "WHERE id=? AND uid=?",
        (1 if favorit is True else 0, int(time.time()), str(pid or ""), uid))
    c.commit()
    if not cur.rowcount:
        return 404, {"error": "Prompt tidak ditemukan."}
    return 200, {"ok": True, "favorit": favorit is True}
def prompt_pribadi_hapus(c, uid, pid):
    cur = c.execute("DELETE FROM web_prompt_pribadi WHERE id=? AND uid=?",
                    (str(pid or ""), uid))
    c.commit()
    if not cur.rowcount:
        return 404, {"error": "Prompt tidak ditemukan."}
    return 200, {"ok": True}
def _gabung_user(c, sumber, tujuan, alasan="gabung akun"):
    """Gabung akun terbelah sumber -> tujuan di dalam transaksi pemanggil.

    Saldo kredit/poin/komisi, order, ledger, top up, pencairan, invoice,
    identitas web, sesi, dan kode bot dipindah ke tujuan. Baris users
    sumber dipertahankan sebagai penanda (saldo 0 + alias), tidak ada
    data yang dihapus. Return ringkasan yang dipindah."""
    sumber, tujuan = int(sumber), int(tujuan)
    if sumber == tujuan:
        return {"source_uid": sumber, "target_uid": tujuan,
                "kredit": 0, "poin": 0, "orders": 0}
    for uid in (sumber, tujuan):
        c.execute("INSERT OR IGNORE INTO users(id,kredit,poin) VALUES(?,0,0)", (uid,))
    kolom_user = {r[1] for r in c.execute("PRAGMA table_info(users)")}
    pilih = "kredit,poin,komisi,pengajak" + (",bahasa" if "bahasa" in kolom_user else "")
    asal = c.execute(f"SELECT {pilih} FROM users WHERE id=?", (sumber,)).fetchone()
    akhir = c.execute(f"SELECT {pilih} FROM users WHERE id=?", (tujuan,)).fetchone()
    kredit, poin, komisi = int(asal[0] or 0), int(asal[1] or 0), int(asal[2] or 0)
    pengajak_tujuan = akhir[3]
    if pengajak_tujuan == sumber:
        pengajak_tujuan = asal[3] if asal[3] != tujuan else None
    elif not pengajak_tujuan and asal[3] and asal[3] != tujuan:
        pengajak_tujuan = asal[3]
    c.execute("UPDATE users SET kredit=COALESCE(kredit,0)+?, poin=COALESCE(poin,0)+?, "
              "komisi=COALESCE(komisi,0)+?, pengajak=? WHERE id=?",
              (kredit, poin, komisi, pengajak_tujuan, tujuan))
    if "bahasa" in kolom_user and asal[4] and not akhir[4]:
        c.execute("UPDATE users SET bahasa=? WHERE id=?", (asal[4], tujuan))
    c.execute("UPDATE users SET kredit=0, poin=0, komisi=0 WHERE id=?", (sumber,))
    tabel = {r[0] for r in c.execute(
        "SELECT name FROM sqlite_master WHERE type='table'")}
    jumlah_order = 0
    if "orders" in tabel:
        jumlah_order = c.execute("SELECT COUNT(*) FROM orders WHERE uid=?",
                                 (sumber,)).fetchone()[0]
        c.execute("UPDATE orders SET uid=? WHERE uid=?", (tujuan, sumber))
        c.execute("UPDATE orders SET chat=? WHERE chat=? AND source='web'",
                  (tujuan, sumber))
    for nama_tabel, kolom in (("trx", "user"), ("poin_trx", "user"),
                              ("topup", "user"), ("pencairan", "user"),
                              ("invoice_topup", "user"),
                              ("web_sessions", "uid"), ("web_codes", "uid"),
                              ("web_characters", "uid"),
                              ("web_prompt_pribadi", "uid"),
                              ("motion_scripts", "uid"),
                              ("faceless_scripts", "uid"),
                              ("web_api_keys", "uid"),
                              ("web_webhooks", "uid"),
                              ("web_webhook_deliveries", "uid"),
                              ("web_upload_links", "uid"),
                              ("web_posts", "uid"),
                              ("web_comments", "uid"),
                              ("web_reports", "uid"),
                              ("support_tickets", "uid"),
                              ("stored_assets", "uid")):
        if nama_tabel in tabel:
            c.execute(f"UPDATE {nama_tabel} SET {kolom}=? WHERE {kolom}=?",
                      (tujuan, sumber))
    if "topup" in tabel:
        c.execute("UPDATE topup SET pengajak=? WHERE pengajak=?", (tujuan, sumber))
    # Tabel ber-PK gabungan: hindari bentrok saat memindah.
    if "web_formula_purchases" in tabel:
        # Hindari bentrok UNIQUE(oid,buyer) dan pembelian karya sendiri.
        c.execute("DELETE FROM web_formula_purchases WHERE buyer=? AND "
                  "(oid IN (SELECT oid FROM web_formula_purchases WHERE buyer=?) "
                  "OR seller=?)", (sumber, tujuan, tujuan))
        c.execute("UPDATE web_formula_purchases SET buyer=? WHERE buyer=?",
                  (tujuan, sumber))
        c.execute("UPDATE web_formula_purchases SET seller=? WHERE seller=?",
                  (tujuan, sumber))
    if "web_saved_assets" in tabel:
        c.execute("INSERT OR IGNORE INTO web_saved_assets(uid,oid,created) "
                  "SELECT ?,oid,created FROM web_saved_assets WHERE uid=?",
                  (tujuan, sumber))
        c.execute("DELETE FROM web_saved_assets WHERE uid=?", (sumber,))
    if "web_likes" in tabel:
        # PK(uid,oid): karya yang disukai kedua akun tidak boleh
        # menggagalkan gabungan; suka ganda cukup jadi satu.
        c.execute("INSERT OR IGNORE INTO web_likes(uid,oid,created) "
                  "SELECT ?,oid,created FROM web_likes WHERE uid=?",
                  (tujuan, sumber))
        c.execute("DELETE FROM web_likes WHERE uid=?", (sumber,))
    if "web_accounts" in tabel and not c.execute(
            "SELECT 1 FROM web_accounts WHERE uid=?", (tujuan,)).fetchone():
        # uid UNIQUE: pindah hanya bila tujuan belum punya akun web.
        # Bila sudah punya, akun sumber dibiarkan menunjuk uid sumber
        # dan alias gabungan menyelesaikannya ke tujuan saat login.
        c.execute("UPDATE web_accounts SET uid=? WHERE uid=?",
                  (tujuan, sumber))
    if "web_follows" in tabel:
        c.execute("INSERT OR IGNORE INTO web_follows(follower,followee,created) "
                  "SELECT ?,followee,created FROM web_follows WHERE follower=? AND followee<>?",
                  (tujuan, sumber, tujuan))
        c.execute("INSERT OR IGNORE INTO web_follows(follower,followee,created) "
                  "SELECT follower,?,created FROM web_follows WHERE followee=? AND follower<>?",
                  (tujuan, sumber, tujuan))
        c.execute("DELETE FROM web_follows WHERE follower=? OR followee=?",
                  (sumber, sumber))
    if "web_media_uploads" in tabel:
        c.execute("INSERT OR IGNORE INTO web_media_uploads(media_id,uid,kind,created,duration_seconds) "
                  "SELECT media_id,?,kind,created,duration_seconds FROM web_media_uploads WHERE uid=?",
                  (tujuan, sumber))
        c.execute("DELETE FROM web_media_uploads WHERE uid=?", (sumber,))
    if "web_profiles" in tabel and not c.execute(
            "SELECT 1 FROM web_profiles WHERE uid=?", (tujuan,)).fetchone():
        c.execute("UPDATE web_profiles SET uid=? WHERE uid=?", (tujuan, sumber))
    elif "web_profiles" in tabel and "verified" in {
            r[1] for r in c.execute("PRAGMA table_info(web_profiles)")}:
        # Badge verifikasi tidak hilang saat akun digabung.
        c.execute(
            "UPDATE web_profiles SET verified=1,verified_at=COALESCE("
            "verified_at,(SELECT verified_at FROM web_profiles WHERE uid=?)) "
            "WHERE uid=? AND EXISTS(SELECT 1 FROM web_profiles "
            "WHERE uid=? AND verified=1)", (sumber, tujuan, sumber))
    c.execute("UPDATE users SET pengajak=? WHERE pengajak=? AND id<>?",
              (tujuan, sumber, tujuan))
    # Sesi bot sementara: pindah hanya bila tujuan belum punya, agar
    # tidak menimpa/menghapus baris yang sudah ada.
    for nama_tabel in ("gen_sesi", "sesi"):
        if nama_tabel in tabel and not c.execute(
                f"SELECT 1 FROM {nama_tabel} WHERE id=?", (tujuan,)).fetchone():
            c.execute(f"UPDATE {nama_tabel} SET id=? WHERE id=?", (tujuan, sumber))
    kini = int(time.time())
    c.execute("INSERT INTO user_aliases(alias_uid,canonical_uid,created,alasan) "
              "VALUES(?,?,?,?) ON CONFLICT(alias_uid) DO UPDATE SET "
              "canonical_uid=excluded.canonical_uid, created=excluded.created, "
              "alasan=excluded.alasan", (sumber, tujuan, kini, alasan))
    c.execute("UPDATE user_aliases SET canonical_uid=? WHERE canonical_uid=?",
              (tujuan, sumber))
    c.execute("INSERT INTO user_merges(source_uid,target_uid,kredit,poin,orders,alasan,created) "
              "VALUES(?,?,?,?,?,?,?)",
              (sumber, tujuan, kredit, poin, jumlah_order, alasan, kini))
    # Audit nol di ledger: riwayat lama sudah dipindah, jadi jumlah
    # ledger tetap sama dengan saldo (tidak dobel hitung).
    ref = f"gabung-akun:{sumber}->{tujuan}:{kini}:{_uuid.uuid4().hex[:8]}"
    if "trx" in tabel:
        c.execute("INSERT INTO trx(user,jumlah,ket,ts,ref,saldo_setelah) VALUES(?,0,?,?,?,(SELECT kredit FROM users WHERE id=?))",
                  (tujuan, f"Akun {sumber} digabung ke akun ini ({alasan}); "
                           f"{kredit} kredit & {jumlah_order} order dipindah",
                   kini, ref, tujuan))
    if "poin_trx" in tabel:
        c.execute("INSERT INTO poin_trx(user,jumlah,ket,ref,ts,saldo_setelah) VALUES(?,0,?,?,?,(SELECT poin FROM users WHERE id=?))",
                  (tujuan, f"Akun {sumber} digabung ke akun ini ({alasan}); "
                           f"{poin} poin dipindah", ref, kini, tujuan))
    return {"source_uid": sumber, "target_uid": tujuan,
            "kredit": kredit, "poin": poin, "orders": jumlah_order}
def buat_kode_web(uid):
    saldo(uid)
    c = _web_db(db()); kini = int(time.time())
    # Bersihkan kode kedaluwarsa; kode lama yang masih berlaku TIDAK dimatikan
    # (dulu tiap minta kode baru, kode sebelumnya langsung tidak bisa dipakai).
    c.execute("DELETE FROM web_codes WHERE expires<?", (kini,))
    # Hanya 1 kode aktif per user: kode baru mematikan kode lama,
    # mempersempit peluang tebak kode 6 angka.
    aktif = [r[0] for r in c.execute("SELECT code_hash FROM web_codes WHERE uid=? AND used=0 ORDER BY expires DESC", (uid,)).fetchall()]
    for h in aktif:
        c.execute("DELETE FROM web_codes WHERE code_hash=?", (h,))
    for _ in range(20):  # ulangi bila kode bentrok dengan user lain
        kode = "".join(_secrets.choice("0123456789") for _ in range(6))
        try:
            c.execute("INSERT INTO web_codes VALUES(?,?,?,0)", (_hash_rahasia(kode), uid, kini + 600))
            break
        except Exception:
            continue
    c.commit()
    return kode
def kirim_kode_web(chat, uid):
    kode = buat_kode_web(uid)
    kirim(chat, "🌐 SAMBUNGKAN KE WEB\n\n1. Buka pinmedia.biz.id\n2. Scroll ke panel Studio Web\n3. Masukkan kode ini di kolom \"Kode 6 angka\", lalu tap \"Masuk dengan Kode Bot\":\n\n🔑 " + kode + "\n\nKode berlaku 10 menit, sekali pakai. Jangan berikan ke siapa pun — kode ini membuka saldo kreditmu di web. Saldo web = saldo bot ini, sama persis.", [[("🌐 Buka pinmedia.biz.id", "https://pinmedia.biz.id/#studio-web")], [("⬅️ Menu Utama", "menu")]])
def _klaim_kode_web(c, kode):
    """Klaim kode bot sekali pakai di transaksi pemanggil.
    Return (uid_bot, None) atau (None, pesan_error)."""
    kode = "".join(ch for ch in str(kode or "") if ch.isdigit())
    if len(kode) != 6:
        return None, "Kode harus 6 angka. Cek lagi kode dari bot (/web)."
    kini = int(time.time())
    row = c.execute("SELECT uid, expires, used FROM web_codes WHERE code_hash=?",
                    (_hash_rahasia(kode),)).fetchone()
    if not row:
        return None, "Kode tidak ditemukan. Minta kode baru di bot: ketik /web."
    if row[2]:
        return None, "Kode sudah pernah dipakai. Minta kode baru di bot: ketik /web."
    if row[1] < kini:
        return None, "Kode sudah kedaluwarsa (10 menit). Minta kode baru di bot: ketik /web."
    cur = c.execute("UPDATE web_codes SET used=1 WHERE code_hash=? AND used=0",
                    (_hash_rahasia(kode),))
    if cur.rowcount != 1:
        return None, "Kode sudah pernah dipakai. Minta kode baru di bot: ketik /web."
    return _uid_kanonik(c, row[0]), None
def _tukar_kode_web(kode):
    """Return (token, uid) atau (None, pesan_error)."""
    c = _web_db(db())
    try:
        c.execute("BEGIN IMMEDIATE")
        uid, pesan = _klaim_kode_web(c, kode)
        if not uid:
            c.rollback(); return None, pesan
        token = _buat_sesi_web(c, uid)
        c.commit()
        return token, uid
    except Exception:
        try: c.rollback()
        except Exception: pass
        return None, "Login kode bot gagal, coba lagi."
def sambung_akun_bot(uid_sekarang, kode):
    """Sambungkan akun web yang sedang login ke akun bot pemilik kode.

    Ini jalur pemulihan akun terbelah: Google membuat uid web baru
    (mis. -2, saldo 0) sedangkan saldo/order lama ada di uid bot.
    Kode bot membuktikan kepemilikan uid lama; akun sekarang digabung
    ke uid bot (saldo/order/identitas dipindah, tidak dihapus).
    Return (http_code, dict, token|None)."""
    c = _web_db(db())
    try:
        c.execute("BEGIN IMMEDIATE")
        uid_bot, pesan = _klaim_kode_web(c, kode)
        if not uid_bot:
            c.rollback(); return 401, {"error": pesan}, None
        if int(uid_bot) <= 0:
            c.rollback()
            return 400, {"error": "Kode itu bukan kode akun bot Telegram."}, None
        uid_sekarang = _uid_kanonik(c, uid_sekarang)
        gabung = _gabung_user(c, uid_sekarang, uid_bot,
                              "sambung kode bot dari web")
        token = _buat_sesi_web(c, uid_bot)
        c.commit()
    except Exception:
        try: c.rollback()
        except Exception: pass
        return 500, {"error": "Penyambungan akun gagal, coba lagi."}, None
    return 200, {"ok": True, "uid": uid_bot, "saldo": saldo(uid_bot),
                 "poin": saldo_poin(uid_bot), "digabung": gabung,
                 "pesan": "Akun tersambung. Saldo dan riwayat akun bot "
                          "sekarang tampil di web ini."}, token
def _buat_sesi_web(c, uid):
    token = _secrets.token_urlsafe(32)
    kini = int(time.time())
    c.execute("INSERT INTO web_sessions VALUES(?,?,?,?)", (_hash_rahasia(token), uid, kini + 7 * 86400, kini))
    return token
# --- Daftar & masuk langsung di web (email + password, tanpa OTP email) ---
_PW_ITER = 600000
def _normal_email(email):
    return email_guard.normalisasi_email(email)
def _periksa_email_daftar(email, wajib_mx=False):
    """Anti temp mail untuk semua jalur daftar/masuk.

    Return (email_ternormalisasi, None) bila lolos, atau
    (None, (http_code, dict_error)) bila ditolak dengan pesan jelas."""
    hasil = email_guard.periksa_email(email, wajib_mx=wajib_mx)
    if hasil["ok"]:
        return hasil["email"], None
    kode_http = 403 if hasil["kode"] == "email_sementara" else 400
    if hasil["kode"] == "mx_tidak_terverifikasi":
        kode_http = 503
    return None, (kode_http, {"error": hasil["error"],
                              "kode": hasil["kode"]})
def turnstile_aktif():
    return bool(TURNSTILE_SITE_KEY and TURNSTILE_SECRET_KEY)
def _verifikasi_turnstile(token, ip=""):
    """CAPTCHA Turnstile bila key terpasang; tanpa key = lewati.

    Token sekali pakai diverifikasi server ke Cloudflare; secret
    tidak pernah dikirim ke browser."""
    if not turnstile_aktif():
        return True
    token = str(token or "").strip()
    if not token or len(token) > 4096:
        return False
    try:
        r = SESI.post(
            "https://challenges.cloudflare.com/turnstile/v0/siteverify",
            timeout=10,
            data={"secret": TURNSTILE_SECRET_KEY, "response": token,
                  "remoteip": str(ip or "")})
        return r.status_code == 200 and bool(r.json().get("success"))
    except Exception:
        return False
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
    email, tolak = _periksa_email_daftar(email, wajib_mx=True)
    if tolak:
        return tolak[0], tolak[1], None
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
    _email_lolos, tolak = _periksa_email_daftar(email, wajib_mx=False)
    if tolak and tolak[1].get("kode") == "email_sementara":
        return tolak[0], tolak[1], None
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

# --- Daftar & masuk pakai OTP email resmi (noreply@pinmedia.biz.id) ---
OTP_BERLAKU_DETIK = 600
OTP_JEDA_KIRIM_ULANG = 60

def otp_email_aktif():
    return email_otp.aktif()

def _kirim_otp_email(email, kode, nama="", mode="masuk"):
    """Kirim OTP template mewah via email_otp. Dipisah agar uji bisa
    menggantinya. Kode tidak pernah dicatat di log."""
    return email_otp.kirim(email, kode, nama=nama, mode=mode)

def minta_otp_email(email, mode, nama="", ip=""):
    """Return (http_code, dict). mode 'masuk'|'daftar'.

    Rate limit persisten: jeda kirim ulang 60 detik per email, maks
    5 kode/email/jam, 10 kode/email/hari, 10 kode/IP/jam."""
    email = _normal_email(email)
    mode = "daftar" if mode == "daftar" else "masuk"
    nama = " ".join(str(nama or "").split())[:120]
    if not email:
        return 400, {"error": "Format email tidak valid."}
    if mode == "daftar" and len(nama) < 2:
        return 400, {"error": "Isi nama kamu dulu."}
    # Temp mail ditolak SEBELUM kode dibuat/dikirim: hemat kuota SMTP
    # dan akun disposable tidak pernah lahir. Daftar baru wajib MX.
    email, tolak = _periksa_email_daftar(
        email, wajib_mx=(mode == "daftar"))
    if tolak:
        return tolak
    if not otp_email_aktif():
        return 503, {"error": "OTP email sedang disiapkan. Sementara masuk pakai Google atau kode dari bot Telegram.",
                     "otp_email_aktif": False}
    c = _web_db(db()); kini = int(time.time())
    ada = c.execute("SELECT 1 FROM web_accounts WHERE email=?", (email,)).fetchone()
    if mode == "masuk" and not ada:
        return 404, {"error": "Email belum terdaftar. Pindah ke tab Daftar Akun dulu."}
    if mode == "daftar" and ada:
        return 409, {"error": "Email sudah terdaftar. Pindah ke tab Masuk."}
    c.execute("DELETE FROM web_email_otp_log WHERE created<?", (kini - 86400,))
    ip_hash = _hash_rahasia("otp-ip:" + str(ip or "-"))
    terakhir = c.execute(
        "SELECT MAX(created) FROM web_email_otp_log WHERE email=?",
        (email,)).fetchone()[0]
    if terakhir and kini - terakhir < OTP_JEDA_KIRIM_ULANG:
        tunggu = OTP_JEDA_KIRIM_ULANG - (kini - terakhir)
        return 429, {"error": f"Kode baru saja dikirim. Tunggu {tunggu} detik untuk kirim ulang.",
                     "retry_after": tunggu}
    per_jam = c.execute(
        "SELECT COUNT(*) FROM web_email_otp_log WHERE email=? AND created>=?",
        (email, kini - 3600)).fetchone()[0]
    per_hari = c.execute(
        "SELECT COUNT(*) FROM web_email_otp_log WHERE email=?",
        (email,)).fetchone()[0]
    ip_jam = c.execute(
        "SELECT COUNT(*) FROM web_email_otp_log WHERE ip_hash=? AND created>=?",
        (ip_hash, kini - 3600)).fetchone()[0]
    if per_jam >= 5 or per_hari >= 10 or ip_jam >= 10:
        return 429, {"error": "Terlalu banyak permintaan OTP. Coba lagi nanti / masuk pakai Google.",
                     "retry_after": 3600}
    kode = "".join(_secrets.choice("0123456789") for _ in range(6))
    c.execute("INSERT OR REPLACE INTO web_email_otps VALUES(?,?,?,?,?,0,?)",
              (email, mode, nama, _hash_rahasia(email + ":" + kode),
               kini + OTP_BERLAKU_DETIK, kini))
    c.execute("INSERT INTO web_email_otp_log VALUES(?,?,?)",
              (email, ip_hash, kini))
    c.commit()
    try:
        _kirim_otp_email(email, kode, nama=nama, mode=mode)
    except Exception:
        # Kode yang gagal terkirim tidak boleh bisa dipakai; log tetap
        # dihitung agar kegagalan tidak jadi celah spam.
        c.execute("DELETE FROM web_email_otps WHERE email=?", (email,))
        c.commit()
        return 502, {"error": "Email OTP gagal terkirim. Coba lagi / masuk pakai Google."}
    pengirim = email_otp.konfigurasi()["from"]
    return 200, {"ok": True, "email": email, "mode": mode,
                 "pengirim": pengirim, "berlaku_detik": OTP_BERLAKU_DETIK,
                 "jeda_kirim_ulang": OTP_JEDA_KIRIM_ULANG,
                 "pesan": f"Kode OTP dikirim dari {pengirim} ke {email}. Berlaku 10 menit. Cek juga folder Spam/Promosi."}

def verifikasi_otp_email(email, kode):
    """Return (http_code, dict, token|None). Sekali pakai, maks 5 salah."""
    email = _normal_email(email)
    kode = "".join(ch for ch in str(kode or "") if ch.isdigit())
    if not email or len(kode) != 6:
        return 400, {"error": "Kode OTP harus 6 angka."}, None
    _email_lolos, tolak = _periksa_email_daftar(email, wajib_mx=False)
    if tolak and tolak[1].get("kode") == "email_sementara":
        c_hapus = _web_db(db())
        c_hapus.execute("DELETE FROM web_email_otps WHERE email=?", (email,))
        c_hapus.commit()
        return tolak[0], tolak[1], None
    c = _web_db(db()); kini = int(time.time())
    row = c.execute("SELECT mode,nama,code_hash,expires,attempts FROM web_email_otps WHERE email=?",
                    (email,)).fetchone()
    if not row:
        return 401, {"error": "Minta kode OTP dulu."}, None
    mode, nama, code_hash, expires, attempts = row
    if expires < kini:
        c.execute("DELETE FROM web_email_otps WHERE email=?", (email,)); c.commit()
        return 401, {"error": "Kode OTP kedaluwarsa. Minta kode baru."}, None
    if attempts >= 5:
        c.execute("DELETE FROM web_email_otps WHERE email=?", (email,)); c.commit()
        return 429, {"error": "Terlalu banyak kode salah. Minta kode baru."}, None
    if not _hmac.compare_digest(code_hash, _hash_rahasia(email + ":" + kode)):
        # Klaim percobaan secara atomik: tebakan paralel tidak bisa
        # semuanya lolos membaca attempts lama.
        cur = c.execute("UPDATE web_email_otps SET attempts=attempts+1 "
                        "WHERE email=? AND code_hash=? AND attempts<5",
                        (email, code_hash))
        c.commit()
        if cur.rowcount != 1:
            return 429, {"error": "Terlalu banyak kode salah. Minta kode baru."}, None
        sisa = 5 - (attempts + 1)
        return 401, {"error": f"Kode OTP salah. Sisa percobaan {max(sisa,0)}."}, None
    try:
        c.execute("BEGIN IMMEDIATE")
        # Klaim OTP tepat sekali di dalam transaksi akun/sesi.
        cur = c.execute("DELETE FROM web_email_otps WHERE email=? AND code_hash=?",
                        (email, code_hash))
        if cur.rowcount != 1:
            c.rollback()
            return 401, {"error": "Kode OTP sudah dipakai. Minta kode baru."}, None
        akun = c.execute("SELECT uid,pw_hash FROM web_accounts WHERE email=?", (email,)).fetchone()
        if akun:
            uid = akun[0]
            if not str(akun[1] or "").startswith("!"):
                # OTP membuktikan kepemilikan inbox. Password lama
                # dimatikan: akun bisa saja dibuat orang lain memakai
                # email ini sebelum pemiliknya daftar (pre-hijack).
                c.execute("UPDATE web_accounts SET pw_hash='!otp' WHERE email=?",
                          (email,))
            if nama:
                c.execute("UPDATE web_accounts SET last_login=?, nama=COALESCE(NULLIF(nama,''),?) WHERE email=?",
                          (kini, nama, email))
            else:
                c.execute("UPDATE web_accounts SET last_login=? WHERE email=?", (kini, email))
        else:
            if mode != "daftar":
                c.rollback()
                return 404, {"error": "Email belum terdaftar. Pindah ke tab Daftar Akun dulu."}, None
            uid = (c.execute("SELECT MIN(id) FROM users WHERE id<0").fetchone()[0] or 0) - 1
            c.execute("INSERT INTO users(id,kredit) VALUES(?,0)", (uid,))
            # pw_hash sentinel "!otp": akun OTP tidak punya password.
            c.execute("INSERT INTO web_accounts(email,pw_hash,uid,created,last_login,nama) VALUES(?,?,?,?,?,?)",
                      (email, "!otp", uid, kini, kini, nama))
        token = _buat_sesi_web(c, uid)
        c.commit()
    except Exception:
        try: c.rollback()
        except Exception: pass
        return 500, {"error": "Verifikasi gagal, coba lagi."}, None
    return 200, {"uid": uid, "email": email, "nama": nama,
                 "saldo": saldo(uid), "poin": saldo_poin(uid)}, token

# --- Masuk dengan Google (OAuth 2.0 web, scope openid email profile) ---
def google_aktif():
    return bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET)
def google_tampil():
    """Tombol Lanjutkan dengan Google tampil bila GOOGLE_CLIENT_ID ada."""
    return bool(GOOGLE_CLIENT_ID)
def _buat_state_google(link_uid=None):
    """State OAuth; link_uid = uid sesi aktif (bot/lama) yang akan
    ditempeli identitas Google agar tidak lahir akun terbelah baru."""
    state = _secrets.token_urlsafe(32); nonce = _secrets.token_urlsafe(24)
    c = _web_db(db()); kini = int(time.time())
    c.execute("DELETE FROM web_oauth_states WHERE expires<?", (kini,))
    c.execute("INSERT INTO web_oauth_states(state_hash,nonce_hash,expires,used,link_uid) "
              "VALUES(?,?,?,0,?)",
              (_hash_rahasia(state), _hash_rahasia(nonce), kini + 600, link_uid))
    c.commit()
    return state, nonce
def _pakai_state_google(state):
    """Return (nonce_hash, link_uid) bila state sah & belum dipakai."""
    if not state: return None, None
    c = _web_db(db()); kini = int(time.time())
    row = c.execute("SELECT nonce_hash, expires, used, link_uid FROM web_oauth_states "
                    "WHERE state_hash=?", (_hash_rahasia(state),)).fetchone()
    if not row or row[2] or row[1] < kini: return None, None
    cur = c.execute("UPDATE web_oauth_states SET used=1 WHERE state_hash=? AND used=0",
                    (_hash_rahasia(state),))
    c.commit()
    return (row[0], row[3]) if cur.rowcount == 1 else (None, None)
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
def masuk_google(claims, nonce_hash=None, link_uid=None):
    """Return (http_code, dict, token|None) dari claims Google terverifikasi.

    Urutan identitas: google_sub -> email terverifikasi -> uid sesi
    aktif (link_uid, mis. login kode bot) -> akun web baru. Identitas
    yang terbelah di uid berbeda digabung ke uid kanonik (sesi aktif
    menang, lalu uid sub) dengan saldo/order dipindah, tidak dihapus.
    Email password milik uid lain TIDAK ditautkan otomatis
    (anti pre-hijack): pemiliknya masuk pakai email dulu."""
    if nonce_hash and _hash_rahasia(str(claims.get("nonce") or "")) != nonce_hash:
        return 401, {"error": "Sesi login Google tidak valid. Coba lagi."}, None
    sub = str(claims.get("sub") or "").strip()
    email = _normal_email(claims.get("email"))
    terverifikasi = claims.get("email_verified") in (True, "true")
    if not sub or not email or not terverifikasi:
        return 401, {"error": "Email Google belum terverifikasi."}, None
    # Google Workspace di domain temp mail / MX disposable juga ditolak,
    # termasuk menempelkan identitas temp ke akun bot yang sudah ada.
    _email_lolos, tolak = _periksa_email_daftar(email, wajib_mx=False)
    if tolak and tolak[1].get("kode") == "email_sementara":
        return tolak[0], tolak[1], None
    nama = str(claims.get("name") or "")[:120]
    c = _web_db(db()); kini = int(time.time())
    try:
        c.execute("BEGIN IMMEDIATE")
        row_sub = c.execute("SELECT uid,email FROM web_accounts WHERE google_sub=?",
                            (sub,)).fetchone()
        row_email = c.execute("SELECT uid,pw_hash FROM web_accounts WHERE email=?",
                              (email,)).fetchone()
        uid_sub = _uid_kanonik(c, row_sub[0]) if row_sub else None
        uid_email = _uid_kanonik(c, row_email[0]) if row_email else None
        uid_link = _uid_kanonik(c, link_uid) if link_uid else None
        # Akun password dengan email sama di uid lain: jangan rebut.
        if (row_email and not str(row_email[1]).startswith("!")
                and uid_email not in (uid_sub, uid_link)):
            c.rollback()
            return 409, {"error": "Email ini sudah terdaftar pakai password. Masuk pakai email + password dulu."}, None
        uid = uid_link or uid_sub or uid_email
        if uid is None:
            uid = (c.execute("SELECT MIN(id) FROM users WHERE id<0").fetchone()[0] or 0) - 1
            c.execute("INSERT INTO users(id,kredit,poin) VALUES(?,0,0)", (uid,))
        # Gabung identitas terbelah ke uid kanonik yang sama.
        for uid_lain in (uid_sub, uid_email):
            if uid_lain is not None and uid_lain != uid:
                _gabung_user(c, uid_lain, uid, "identitas Google sama")
        if row_sub:
            # Email Google bisa berubah; perbarui bila tidak bentrok.
            bentrok = c.execute("SELECT uid FROM web_accounts WHERE email=? AND google_sub IS NOT ?",
                                (email, sub)).fetchone()
            if bentrok:
                c.execute("UPDATE web_accounts SET last_login=?, nama=? WHERE google_sub=?",
                          (kini, nama, sub))
            else:
                c.execute("UPDATE web_accounts SET email=?, last_login=?, nama=?, uid=? "
                          "WHERE google_sub=?", (email, kini, nama, uid, sub))
        elif row_email:
            c.execute("UPDATE web_accounts SET google_sub=?, nama=?, last_login=?, uid=? "
                      "WHERE email=?", (sub, nama, kini, uid, email))
        else:
            # Identitas baru menempel ke uid kanonik (sesi bot/lama bila
            # ada), bukan membuat dompet baru bersaldo 0.
            c.execute("INSERT OR IGNORE INTO users(id,kredit,poin) VALUES(?,0,0)", (uid,))
            c.execute("INSERT INTO web_accounts(email,pw_hash,uid,created,last_login,google_sub,nama) "
                      "VALUES(?,?,?,?,?,?,?)",
                      (email, "!google", uid, kini, kini, sub, nama))
        token = _buat_sesi_web(c, uid)
        c.commit()
    except Exception:
        try: c.rollback()
        except Exception: pass
        return 500, {"error": "Login Google gagal, coba lagi."}, None
    return 200, {"uid": uid, "email": email, "saldo": saldo(uid),
                 "poin": saldo_poin(uid)}, token
def _uid_dari_sesi(token):
    if not token: return None
    c = _web_db(db())
    row = c.execute("SELECT uid, expires FROM web_sessions WHERE token_hash=?", (_hash_rahasia(token),)).fetchone()
    if not row or row[1] < int(time.time()): return None
    return _uid_kanonik(c, row[0])
def _potong_atomik(uid, harga, ket):
    return dompet.potong_kredit(db(), uid, harga, ket)
def _refund_order_web(oid, uid, harga, model):
    return dompet.refund_order(db(), oid, "gagal")
def _selesai_order_web(oid, url):
    dompet.selesai_order(db(), oid, url)
def _jadwalkan_webhook(delivery_ids):
    for delivery_id in delivery_ids or []:
        def _kerja(did=delivery_id):
            try:
                fitur.kirim_webhook_delivery(_web_db(db()), did)
            except Exception:
                pass
        threading.Thread(target=_kerja, daemon=True).start()


def _putaran_webhook():
    while True:
        try:
            for delivery_id in fitur.webhook_delivery_jatuh_tempo(
                    _web_db(db()), 20):
                _jadwalkan_webhook([delivery_id])
        except Exception:
            pass
        time.sleep(60)


def _parse_deadline_supplier(nilai):
    if nilai in (None, ""):
        return None
    try:
        angka = int(float(nilai))
        return angka // 1000 if angka > 10_000_000_000 else angka
    except Exception:
        pass
    try:
        from datetime import datetime, timezone
        teks = str(nilai).replace("Z", "+00:00")
        dt = datetime.fromisoformat(teks)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())
    except Exception:
        return None


def _cek_order_web(uid, oid):
    o = dompet.ambil_order(db(), oid)
    if not o or o["uid"] != uid: return None
    status, url = o["status"], o.get("url")
    if status in ("dibuat", "processing") and o.get("muller_oid"):
        try:
            if o.get("cbkey") in ("motion_grafis", "faceless_video"):
                # Motion/Faceless bukan /tasks: status di /{layanan}/{id},
                # hasil MP4 di video_url + caption/hashtags siap pakai.
                layanan = "motion" if o["cbkey"] == "motion_grafis" else "faceless"
                tabel = "motion_scripts" if o["cbkey"] == "motion_grafis" else "faceless_scripts"
                st = rest("GET", f"/{layanan}/" + str(o["muller_oid"]))
                sm = str(st.get("status", "")).lower()
                url_baru = st.get("video_url") or (st.get("output") or {}).get("url", "")
                if sm in ("completed", "succeeded", "success", "done") \
                        and isinstance(url_baru, str) \
                        and url_baru.startswith("https://"):
                    # Completed tanpa URL hasil belum selesai: order
                    # tetap processing s.d. URL muncul / refund timeout.
                    c = _web_db(db())
                    c.execute(f"UPDATE {tabel} SET status='completed', "
                              "caption=?, hashtags=?, updated=? WHERE order_oid=?",
                              (str(st.get("caption") or "")[:2000],
                               json.dumps(st.get("hashtags") or [])[:2000],
                               int(time.time()), oid))
                    c.commit()
                elif sm in ("failed", "gagal", "error", "rejected"):
                    c = _web_db(db())
                    c.execute(f"UPDATE {tabel} SET status='failed', updated=? "
                              "WHERE order_oid=?", (int(time.time()), oid))
                    c.commit()
            elif str(o.get("source") or "").startswith(("web", "developer")) or str(o.get("cbkey", "")).startswith(("m_mc", "f_", "a_", "g_upscale")):
                st = rest("GET", "/tasks/" + str(o["muller_oid"]))
                sm = str(st.get("status", "")).lower()
                url_baru = (st.get("output") or {}).get("url", "")
            else:
                st = mcp("cek_order", {"id": str(o["muller_oid"])})
                sm = str(st.get("status", "")).lower()
                url_baru = st.get("url") or st.get("result_url") or st.get("hasil") or st.get("file_url") or (st.get("output") or {}).get("url", "")
            # Queue/progress/deadline supplier (nama field bervariasi).
            _qa = next((st.get(k) for k in
                        ("queue_ahead", "queue_position", "queue",
                         "antrean_di_depan") if st.get(k) is not None), None)
            _prog = next((st.get(k) for k in
                          ("progress", "percent", "percentage", "progres")
                          if st.get(k) is not None), None)
            _dl = _parse_deadline_supplier(next(
                (st.get(k) for k in
                 ("deadline", "deadline_at", "estimated_completion",
                  "eta_at") if st.get(k) is not None), None))
            dompet.perbarui_progres_order(
                db(), oid, queue_ahead=_qa, progress=_prog,
                supplier_status=sm, deadline=_dl)
            o = dompet.ambil_order(db(), oid) or o
            if sm in ("selesai", "done", "completed", "success", "berhasil", "succeeded"):
                if url_baru and str(url_baru).startswith("https://"):
                    _selesai_order_web(oid, url_baru); status = "succeeded"; url = url_baru
            elif sm in ("gagal", "failed", "error"):
                if dompet.refund_order(db(), oid, "gagal"): status = "failed"
        except Exception:
            pass
    if status in ("dibuat", "processing") and dompet.order_kedaluwarsa(o):
        if dompet.refund_order(db(), oid, "timeout"): status = "failed"
    if status == "succeeded" and url and o.get("kirim_telegram") \
            and not o.get("telegram_terkirim"):
        _jadwalkan_kirim_telegram(oid)
    tersimpan = False
    if status == "succeeded" and url:
        c = _web_db(db())
        tersimpan = bool(c.execute("SELECT 1 FROM stored_assets WHERE oid=?", (oid,)).fetchone())
        if tersimpan:
            url = "/media/" + oid
        else:
            fitur.jadwalkan_salinan(lambda: _web_db(db()), oid)
    hasil = {"order_id": oid, "model": WEB_MODELS.get(o["cbkey"], katalog.nama_tampil(o["cbkey"])),
            "model_key": o["cbkey"], "jenis": o.get("jenis"),
            "harga": o["harga"], "status": status,
            "url": url if status == "succeeded" else None,
            "tersimpan_storage": tersimpan,
            "kirim_telegram": bool(o.get("kirim_telegram")),
            "telegram_terkirim": bool(o.get("telegram_terkirim")),
            "dibuat": o.get("dibuat"),
            "deadline": o.get("deadline"),
            "queue_ahead": (o.get("queue_ahead")
                            if o.get("queue_ahead") is not None else
                            (dompet.antrean_di_depan(db(), oid)
                             if status in ("dibuat", "processing") else 0)),
            "progress": (100 if status == "succeeded" else
                         o.get("progress")),
            "supplier_status": o.get("supplier_status"),
            "rasio": o.get("rasio") or "", "durasi": o.get("durasi"),
            "resolusi": o.get("resolusi") or "",
            "mode_generate": o.get("mode_generate") or "",
            "saldo": saldo(uid), "poin": saldo_poin(uid)}
    if o.get("cbkey") in ("motion_grafis", "faceless_video"):
        try:
            c = _web_db(db())
            tabel = "motion_scripts" if o["cbkey"] == "motion_grafis" else "faceless_scripts"
            baris = c.execute(f"SELECT caption, hashtags FROM {tabel} "
                              "WHERE order_oid=?", (oid,)).fetchone()
            if baris:
                hasil["caption"] = baris[0] or ""
                try:
                    hasil["hashtags"] = json.loads(baris[1] or "[]")
                except Exception:
                    hasil["hashtags"] = []
        except Exception:
            pass
    if status in ("succeeded", "failed"):
        try:
            payload_hook = dict(hasil)
            if str(payload_hook.get("url") or "").startswith("/media/"):
                payload_hook["url"] = ("https://pinmedia.biz.id"
                                       + payload_hook["url"])
            _jadwalkan_webhook(fitur.antre_webhook_order(
                _web_db(db()), uid, payload_hook))
        except Exception:
            pass
    return hasil

def _pantau_order_web(uid, oid, cbkey, harga):
    for _ in range(480):
        time.sleep(15)
        hasil = _cek_order_web(uid, oid)
        if not hasil or hasil["status"] not in ("dibuat", "processing"):
            return
    dompet.refund_order(db(), oid, "timeout")

def _media_id_valid(nilai):
    return isinstance(nilai, str) and 4 <= len(nilai) <= 200 and all(
        ch.isalnum() or ch in "_-." for ch in nilai)

def web_generate(uid, cbkey, prompt, aspect, idem, opsi=None, source="web-rest"):
    """Generate web semua model katalog via REST task supplier.

    Harga ditentukan server dari varian mode/durasi/resolusi yang
    dipilih. Jumlah hasil dibuat sebagai order terpisah agar tiap
    hasil punya riwayat dan refund sendiri; generate tidak memberi poin.
    """
    opsi = opsi or {}
    if cbkey not in WEB_MODELS:
        return 400, {"error": "Model tidak tersedia di web."}
    model, jenis, harga_awal, durasi_awal = MODELS[cbkey]
    meta = katalog.metadata(cbkey)
    modes = meta.get("modes") or []
    mode = str(opsi.get("mode") or (modes[0]["mode"] if modes else "default"))
    aturan = next((m for m in modes if m.get("mode") == mode), None)
    if modes and aturan is None:
        return 400, {"error": "Mode tidak tersedia untuk model ini."}
    aturan = aturan or {"mode": mode, "prompt": "required",
                        "images": {"min": 0, "max": 3}}
    prompt = " ".join(str(prompt or "").split())
    if aturan.get("prompt") == "required" and not (3 <= len(prompt) <= 5000):
        return 400, {"error": "Prompt harus 3-5.000 karakter."}
    if len(prompt) > 5000:
        return 400, {"error": "Prompt maksimal 5.000 karakter."}
    aspek_boleh = meta.get("aspek") or []
    if aspek_boleh and aspect not in aspek_boleh:
        aspect = "9:16" if "9:16" in aspek_boleh else aspek_boleh[0]
    if aspect not in WEB_ASPECTS:
        return 400, {"error": "Rasio tidak valid."}
    try:
        jumlah = int(opsi.get("count") or 1)
        durasi = int(opsi["duration"]) if opsi.get("duration") not in (None, "") else None
    except Exception:
        return 400, {"error": "Durasi/jumlah tidak valid."}
    if not 1 <= jumlah <= 4:
        return 400, {"error": "Jumlah hasil harus 1-4."}
    resolusi = str(opsi.get("resolution") or "") or None
    varian = katalog.pilih_varian(cbkey, mode, durasi, resolusi)
    if not varian:
        return 400, {"error": "Kombinasi mode, durasi, dan resolusi tidak tersedia."}
    if not varian.get("tersedia", True):
        return 503, {"error": "Model/varian sedang tidak tersedia. Kredit tidak dipotong."}
    harga = int(varian["harga"])
    if harga <= 0:
        return 503, {"error": "Harga model belum tersedia. Kredit tidak dipotong."}
    biaya_supplier = int(varian.get("biaya_supplier") or 0)
    total = harga * jumlah
    images = opsi.get("images") or []
    if not isinstance(images, list) or len(images) > 5 or not all(
            _media_id_valid(x) for x in images):
        return 400, {"error": "Foto referensi tidak valid."}
    video = opsi.get("video") or None
    audio = opsi.get("audio") or None
    if video and not _media_id_valid(video):
        return 400, {"error": "Video referensi tidak valid."}
    if audio and not _media_id_valid(audio):
        return 400, {"error": "Audio referensi tidak valid."}
    img_aturan = aturan.get("images") or {"min": 0, "max": 3}
    if not int(img_aturan.get("min") or 0) <= len(images) <= int(img_aturan.get("max") or 0):
        return 400, {"error": f"Mode ini butuh {img_aturan.get('min', 0)}-{img_aturan.get('max', 0)} foto referensi."}
    if (aturan.get("video") or {}).get("required") and not video:
        return 400, {"error": "Mode ini wajib memakai video referensi."}
    if (aturan.get("audio") or {}).get("required") and not audio:
        return 400, {"error": "Mode ini wajib memakai audio referensi."}
    c_media = _web_db(db())
    for _mid in list(images) + [x for x in (video, audio) if x]:
        if not _media_milik_user(c_media, uid, _mid):
            return 400, {"error": "Media referensi bukan milik akunmu. Upload ulang media itu."}
    def _detik_potong(nama):
        nilai = opsi.get(nama)
        if nilai in (None, ""):
            return None
        if isinstance(nilai, bool):
            raise ValueError(nama)
        angka = float(nilai)
        if not 0 <= angka <= 3600:
            raise ValueError(nama)
        return int(angka) if angka == int(angka) else angka
    try:
        video_start = _detik_potong("video_start")
        audio_start = _detik_potong("audio_start")
    except Exception:
        return 400, {"error": "video_start/audio_start harus 0-3600 detik."}
    if video_start and not video:
        return 400, {"error": "video_start hanya untuk video referensi."}
    if audio_start and not audio:
        return 400, {"error": "audio_start hanya untuk audio referensi."}
    kirim_telegram = bool(opsi.get("send_to_telegram"))
    if kirim_telegram and (not uid or uid <= 0):
        return 400, {"error": "Akun Telegram belum terhubung. Sambungkan akun bot di Profil Saya dulu, atau matikan toggle kirim ke Telegram."}
    if not MULLER_KEY:
        return 503, {"error": "Server generate belum tersambung. Kredit tidak dipotong."}
    c = _web_db(db())
    idem = idem or ("web:" + _uuid.uuid4().hex)
    # Idem dari klien bisa memuat %/_: escape agar LIKE hanya
    # mencocokkan order idem itu sendiri, bukan order lain.
    idem_pola = (idem.replace("\\", "\\\\").replace("%", "\\%")
                 .replace("_", "\\_"))
    lama = [r[0] for r in c.execute(
        "SELECT oid FROM orders WHERE uid=? AND idem LIKE ? ESCAPE '\\' "
        "ORDER BY rowid",
        (uid, idem_pola + ":%")).fetchall()]
    if lama:
        hasil = [_cek_order_web(uid, oid) for oid in lama]
        return 200, {"order_id": lama[0], "order_ids": lama,
                     "orders": hasil, "status": hasil[0]["status"],
                     "harga": sum(x["harga"] for x in hasil),
                     "saldo": saldo(uid)}
    # Model video acuan: harga varian hanya detik hasil; total
    # = tarif/detik x (detik hasil + detik acuan terpakai). Model
    # per-detik murni (Upscale Video): total = tarif resolusi x
    # detik video. Durasi acuan dari catatan upload server, bukan
    # kiriman browser; belum tercatat = tolak tanpa potong kredit.
    detik_acuan = None
    if cbkey in katalog.MODEL_PER_DETIK_VIDEO:
        # Tanpa prompt: isi & gerakan video dipertahankan apa adanya.
        prompt = ""
    if video and cbkey in (katalog.MODEL_HARGA_VIDEO_ACUAN
                           | katalog.MODEL_PER_DETIK_VIDEO):
        durasi_ref = _durasi_media_upload(c_media, uid, video)
        if not durasi_ref:
            return 400, {"error": "Durasi video acuan belum tercatat. "
                                  "Upload ulang video acuan itu, lalu "
                                  "generate lagi. Kredit tidak dipotong."}
        detik_acuan = durasi_ref - float(video_start or 0)
        if detik_acuan <= 0:
            return 400, {"error": "video_start melewati akhir video acuan."}
        aturan_video = aturan.get("video") or {}
        if aturan_video.get("min_seconds") and \
                detik_acuan < float(aturan_video["min_seconds"]):
            return 400, {"error": "Video acuan terlalu pendek untuk mode "
                                  f"ini, minimal {aturan_video['min_seconds']} detik."}
        if aturan_video.get("max_seconds") and \
                detik_acuan > float(aturan_video["max_seconds"]):
            return 400, {"error": "Video acuan terlalu panjang untuk mode "
                                  f"ini, maksimal {aturan_video['max_seconds']} detik. "
                                  "Potong dulu atau pilih model lain."}
        if cbkey in katalog.MODEL_PER_DETIK_VIDEO:
            harga, biaya_supplier, detik_acuan = \
                katalog.harga_total_per_detik(cbkey, varian, detik_acuan)
        else:
            harga, biaya_supplier = katalog.harga_total_video_acuan(
                cbkey, varian, detik_acuan)
        if harga <= 0:
            return 503, {"error": "Harga model belum tersedia. Kredit tidak dipotong."}
        total = harga * jumlah
    jalan = c.execute("SELECT COUNT(*) FROM orders WHERE uid=? AND status IN ('dibuat','processing') AND (source LIKE 'web%' OR source LIKE 'developer%')", (uid,)).fetchone()[0]
    if jalan + jumlah > 5:
        return 429, {"error": "Maksimal 5 generate berjalan bersamaan. Tunggu sebagian selesai."}
    if not _rate_ok(f"gen:{uid}", 20, 3600):
        return 429, {"error": "Batas generate per jam tercapai. Coba lagi nanti."}
    if saldo(uid) < total:
        return 402, {"error": f"Saldo {saldo(uid):,} kredit; butuh {total:,} kredit. Top up dulu ya.".replace(",", "."),
                     "saldo": saldo(uid), "harga": total}
    try:
        stok = _saldo_stok_supplier("generate")
    except Exception:
        return 503, {"error": "Server generate tidak terjangkau. Kredit tidak dipotong."}
    if biaya_supplier and stok < biaya_supplier * jumlah:
        for a in ADMIN_IDS:
            try: api("sendMessage", {"chat_id": a, "text": f"⚠️ Stok render PIN MEDIA menipis: {stok} kredit. Segera top-up stok."})
            except Exception: pass
        return 503, {"error": "Stok generate sedang menipis/antre. Kredit tidak dipotong, coba lagi nanti."}
    order_ids = []
    for i in range(jumlah):
        oid, status = dompet.buat_order(
            db(), uid, uid, cbkey, jenis, harga, prompt, source,
            f"{idem}:{i}", kirim_telegram=kirim_telegram,
            rasio=aspect if aspek_boleh else None,
            durasi=(detik_acuan if cbkey in katalog.MODEL_PER_DETIK_VIDEO
                    else varian.get("durasi")),
            resolusi=varian.get("resolusi"),
            mode_generate=mode)
        if status == "sudah_ada":
            order_ids.append(oid); continue
        if status != "baru":
            for oid_lama in order_ids:
                dompet.refund_order(db(), oid_lama, "saldo kurang")
            return 402, {"error": "Saldo tidak cukup. Kredit tidak dipotong.",
                         "saldo": saldo(uid)}
        order_ids.append(oid)
        body = {"model": model, "send_to_telegram": False}
        if mode != "default":
            body["mode"] = mode
        elif jenis in ("gambar", "musik"):
            body["mode"] = "default"
        if prompt:
            body["prompt"] = prompt
        if varian.get("durasi") \
                and cbkey not in katalog.MODEL_PER_DETIK_VIDEO:
            body["duration"] = int(varian["durasi"])
        if varian.get("resolusi"):
            body["resolution"] = varian["resolusi"]
        if aspek_boleh:
            body["aspect_ratio"] = aspect
        if images:
            body["images"] = images
        if video:
            body["video"] = video
        if audio:
            body["audio"] = audio
        if video_start:
            body["video_start"] = video_start
        if audio_start:
            body["audio_start"] = audio_start
        try:
            r = rest("POST", "/tasks", body,
                     {"Idempotency-Key": "pin-" + oid})
            moid = r.get("id") or r.get("order_id") or r.get("orderId")
            if not moid:
                raise RuntimeError("order tanpa id")
        except Exception:
            dompet.refund_order(db(), oid, "gagal mulai")
            if jumlah == 1:
                return 502, {"error": "Generate gagal dimulai, kredit sudah dikembalikan.",
                             "saldo": saldo(uid)}
            continue
        dompet.tandai_processing(db(), oid, moid)
        threading.Thread(target=_pantau_order_web,
                         args=(uid, oid, cbkey, harga), daemon=True).start()
    hasil = [_cek_order_web(uid, oid) for oid in order_ids]
    if hasil and all(x["status"] == "failed" for x in hasil):
        return 502, {"error": "Generate gagal dimulai, kredit sudah dikembalikan.",
                     "order_ids": order_ids, "orders": hasil,
                     "saldo": saldo(uid)}
    return 202, {"order_id": order_ids[0], "order_ids": order_ids,
                 "orders": hasil, "status": "processing",
                 "harga": total, "harga_per_hasil": harga,
                 "detik_video_acuan": detik_acuan,
                 "jumlah": jumlah, "saldo": saldo(uid),
                 "kirim_telegram": kirim_telegram}

def remake_generate(uid, data):
    """Generate Remake Video langsung dari halaman Remake.

    Jalur uangnya sengaja memakai web_generate yang sama dengan
    Studio: harga ditentukan server dari katalog, saldo dipotong
    atomik per order, hasil masuk Riwayat/Aset Saya, dan kegagalan
    supplier/timeout di-refund tepat sekali oleh dompet. Bedanya
    hanya validasi khusus Remake (wajib video acuan + pernyataan
    hak) dan source order "web-remake" agar riwayat di halaman
    Remake bisa dipisahkan dari generate Studio biasa.
    """
    data = data if isinstance(data, dict) else {}
    if data.get("hak") is not True:
        return 400, {"error": "Centang pernyataan hak dulu: video acuan "
                              "milikmu atau kamu berizin memakainya."}
    cbkey = str(data.get("model") or "")
    if cbkey not in WEB_MODELS or MODELS[cbkey][1] != "video":
        return 400, {"error": "Model Remake tidak tersedia."}
    mode = str(data.get("mode") or "")
    aturan = next((m for m in (katalog.metadata(cbkey).get("modes") or [])
                   if m.get("mode") == mode), None)
    if not aturan or not (aturan.get("video") or {}).get("required"):
        return 400, {"error": "Mode model ini tidak menerima video acuan. "
                              "Pilih model/mode Remake lain."}
    if not data.get("video"):
        return 400, {"error": "Upload video acuan dulu."}
    return web_generate(
        uid, cbkey, data.get("prompt"),
        str(data.get("aspect_ratio") or "9:16"),
        str(data.get("idempotency_key") or "")[:80],
        data, source="web-remake")


# ===== Motion Grafis (template animasi dari satu tema) =====
# Alur sama seperti studio supplier: tema -> naskah GRATIS (kredit
# belum dipotong) -> revisi terbatas -> user setujui -> kredit
# dipotong -> render MP4 (tulisan bergerak, kartu banding, grafik &
# angka, ikon 3D, logo aplikasi, jendela aplikasi + kursor, suara
# narasi, teks per kata). Cukup API supplier yang sama yang sudah
# dipakai Studio Kreasi (POST /motion/scripts dst); tidak perlu API
# lain dan tidak render lokal di browser/server kita.
# Nama/biaya supplier tidak pernah dirender ke user: yang tampil
# hanya harga jual PIN MEDIA (standar x1,40, dibulatkan ke 10).
MOTION_GAYA = {
    "otomatis": ("Otomatis (dipilih AI)", "Gaya dipilih AI sesuai isi tema. Paling aman kalau belum yakin."),
    "flat": ("Flat Teknologi", "Tutorial aplikasi, AI, dan workflow. Jendela aplikasi + kursor."),
    "isometrik": ("Isometrik 3D", "Cara kerja, proses, sains, dan bisnis dalam adegan 3D miring."),
    "grafik": ("Grafik & Angka", "Data, laporan, dan perbandingan angka yang bergerak."),
    "kapur": ("Papan Tulis Kapur", "Pelajaran dan sejarah seperti ditulis kapur di papan."),
    "spidol": ("Spidol Papan Putih", "Tips dan penjelasan bisnis seperti whiteboard spidol."),
    "berita": ("Teks Berita", "Berita viral dan info terkini, kata kunci diblok kuning."),
    "neon": ("Neon Malam", "Promo, kuliner, dan hiburan dengan cahaya neon malam."),
    "piksel": ("Piksel Retro", "Fakta unik dan gaming gaya gim retro 16-bit."),
    "kartun": ("Kartun", "Satu tokoh kartun menjelaskan tema, tokoh dipilih AI."),
    "kartun_cewek": ("Kartun Cewek", "Tokoh kartun perempuan menjelaskan tema."),
    "kartun_cowok": ("Kartun Cowok", "Tokoh kartun laki-laki menjelaskan tema."),
    "kartun_hijab": ("Kartun Hijab", "Tokoh kartun berhijab menjelaskan tema."),
    "cerita": ("Kartun Cerita", "Dokumenter kartun bertutur: sejarah, kisah perusahaan & tokoh."),
    "stickman": ("Stickman", "Orang lidi lucu ala animasi papan tulis menjelaskan tema."),
}
MOTION_SUARA = {
    "arnold": ("Arnold", "Pria, berat-tenang"),
    "hendra": ("Hendra", "Pria, cepat-bersemangat"),
    "dewi": ("Dewi", "Wanita, lembut-pelan"),
    "ayu": ("Ayu", "Wanita, ceria"),
    "budi": ("Budi", "Pria, narator cerita"),
}
MOTION_PENULIS = {
    "gemini": "Penulis Cepat",
    "haiku": "Penulis Standar",
    "sonnet": "Penulis Detail",
    "opus": "Penulis Premium",
}
# Cadangan bila GET /motion/options supplier tidak terjangkau:
# paket durasi & harga dasar mengikuti dokumentasi supplier
# (contoh resmi 60 dtk penulis standar = 1.500) dan gaya cerita
# +500. Harga final tetap dari draft supplier saat naskah dibuat.
MOTION_PAKET_CADANGAN = {
    30: {"result_seconds": [20, 30], "media_total": 3, "media_video": 1,
         "price": {"gemini": 1000, "haiku": 1000, "sonnet": 1500, "opus": 2000}},
    60: {"result_seconds": [45, 60], "media_total": 5, "media_video": 2,
         "price": {"gemini": 1500, "haiku": 1500, "sonnet": 2000, "opus": 2500}},
    120: {"result_seconds": [90, 120], "media_total": 8, "media_video": 3,
          "price": {"gemini": 2500, "haiku": 2500, "sonnet": 3000, "opus": 3500}},
}
_MOTION_OPSI_CACHE = {"ts": 0, "data": None}
_MOTION_OPSI_LOCK = threading.Lock()


def _motion_harga_jual(biaya_supplier):
    return katalog.harga_jual(int(biaya_supplier or 0))


def _motion_ambil_opsi_supplier():
    """GET /motion/options supplier (cache 1 jam). None bila gagal."""
    kini = time.time()
    with _MOTION_OPSI_LOCK:
        if _MOTION_OPSI_CACHE["data"] and kini - _MOTION_OPSI_CACHE["ts"] < 3600:
            return _MOTION_OPSI_CACHE["data"]
    if not MULLER_KEY:
        return None
    try:
        data = rest("GET", "/motion/options")
        if not isinstance(data, dict) or not data:
            return None
    except Exception:
        return None
    with _MOTION_OPSI_LOCK:
        _MOTION_OPSI_CACHE.update(ts=kini, data=data)
    return data


def _motion_peta_opsi(data, *nama_kolom):
    """Normalisasi koleksi opsi supplier (dict atau list) -> {key: dict}."""
    mentah = None
    if isinstance(data, dict):
        for nama in nama_kolom:
            if data.get(nama) is not None:
                mentah = data.get(nama)
                break
    hasil = {}
    if isinstance(mentah, dict):
        for kunci, nilai in mentah.items():
            if isinstance(nilai, dict):
                hasil[str(kunci)] = nilai
            elif isinstance(nilai, str):
                hasil[str(kunci)] = {"sample_url": nilai}
    elif isinstance(mentah, list):
        for nilai in mentah:
            if not isinstance(nilai, dict):
                continue
            kunci = (nilai.get("key") or nilai.get("id") or nilai.get("slug")
                     or nilai.get("name") or nilai.get("style")
                     or nilai.get("voice"))
            if kunci:
                hasil[str(kunci)] = nilai
    return hasil


def _motion_url_contoh(item, *kolom):
    if not isinstance(item, dict):
        return ""
    for nama in kolom:
        nilai = item.get(nama)
        if isinstance(nilai, dict):
            nilai = (nilai.get("url") or nilai.get("video_url")
                     or nilai.get("audio_url") or nilai.get("sample_url"))
        if isinstance(nilai, str) and nilai.strip():
            url = nilai.strip()
            if url.startswith("/"):
                return "https://mullerai.id" + url
            return url
    return ""


def _motion_contoh(data):
    """URL contoh gaya/suara supplier; hanya dipakai server-side."""
    gaya = _motion_peta_opsi(data, "styles", "style", "templates")
    suara = _motion_peta_opsi(data, "voices", "voice", "narrators")
    return (
        {k: _motion_url_contoh(v, "sample_video", "sample", "sample_url",
                               "video_url", "preview_video", "preview_url",
                               "url")
         for k, v in gaya.items() if k in MOTION_GAYA},
        {k: _motion_url_contoh(v, "sample_audio", "sample", "sample_url",
                               "audio_url", "preview_audio", "preview_url",
                               "url")
         for k, v in suara.items() if k in MOTION_SUARA},
    )


_MOTION_CONTOH_CACHE = {}
_MOTION_CONTOH_LOCK = threading.Lock()


def motion_contoh_media(jenis, kunci):
    """Ambil contoh gaya/suara lewat server PIN MEDIA.

    Browser hanya melihat URL pinmedia.biz.id; URL supplier tidak
    dirender. Media divalidasi sebagai URL publik + sniffing isi oleh
    fitur.unduh_media_publik, lalu di-cache terbatas.
    """
    data = _motion_ambil_opsi_supplier()
    contoh_gaya, contoh_suara = _motion_contoh(data)
    url = (contoh_gaya.get(kunci) if jenis == "gaya"
           else contoh_suara.get(kunci) if jenis == "suara" else "")
    if not url:
        return None
    cache_key = (jenis, kunci, url)
    kini = time.time()
    with _MOTION_CONTOH_LOCK:
        tersimpan = _MOTION_CONTOH_CACHE.get(cache_key)
        if tersimpan and kini - tersimpan[0] < 3600:
            return tersimpan[1], tersimpan[2]
    try:
        isi, mime = fitur.unduh_media_publik(url)
    except Exception:
        return None
    keluarga = mime.split("/", 1)[0]
    if jenis == "gaya" and keluarga != "video":
        return None
    if jenis == "suara" and keluarga != "audio":
        return None
    if len(isi) > 25 * 1024 * 1024:
        return None
    if len(isi) <= 8 * 1024 * 1024:
        with _MOTION_CONTOH_LOCK:
            total = sum(len(v[1]) for v in _MOTION_CONTOH_CACHE.values())
            if total + len(isi) <= 64 * 1024 * 1024:
                _MOTION_CONTOH_CACHE[cache_key] = (kini, isi, mime)
    return isi, mime


def _motion_paket(data):
    """Normalisasi paket durasi supplier -> {durasi: {...harga dasar}}."""
    paket = {}
    mentah = {}
    if isinstance(data, dict):
        mentah = (data.get("duration_packages") or data.get("durations")
                  or data.get("packages") or {})
    if isinstance(mentah, list):
        mentah = {str(x.get("duration") or x.get("seconds") or ""): x
                  for x in mentah if isinstance(x, dict)}
    if isinstance(mentah, dict):
        for kunci, nilai in mentah.items():
            try:
                durasi = int(kunci)
            except Exception:
                continue
            if durasi not in (30, 60, 120) or not isinstance(nilai, dict):
                continue
            harga = (nilai.get("price") or nilai.get("prices")
                     or nilai.get("ai_prices") or nilai.get("harga") or {})
            if isinstance(harga, (int, float)):
                harga = {ai: int(harga) for ai in MOTION_PENULIS}
            batas = (nilai.get("media_limit") or nilai.get("media_limits")
                     or nilai.get("limits") or {})
            paket[durasi] = {
                "result_seconds": nilai.get("result_seconds")
                or MOTION_PAKET_CADANGAN[durasi]["result_seconds"],
                "media_total": int(batas.get("total") or batas.get("media")
                                   or nilai.get("media_total")
                                   or MOTION_PAKET_CADANGAN[durasi]["media_total"]),
                "media_video": int(batas.get("video") or batas.get("videos")
                                   or nilai.get("media_video")
                                   or MOTION_PAKET_CADANGAN[durasi]["media_video"]),
                "price": {ai: int(harga.get(ai)
                                  or MOTION_PAKET_CADANGAN[durasi]["price"][ai])
                          for ai in MOTION_PENULIS},
            }
    for durasi, cadangan in MOTION_PAKET_CADANGAN.items():
        paket.setdefault(durasi, dict(cadangan))
    return paket


def _motion_tambahan(data):
    """Tambahan harga dasar gaya & konteks terbaru dari opsi supplier."""
    gaya_extra = {"cerita": 500}
    berita_extra = {}
    if isinstance(data, dict):
        mentah = data.get("style_extra_price") or {}
        if isinstance(mentah, dict):
            for kunci, nilai in mentah.items():
                if kunci in MOTION_GAYA:
                    try:
                        gaya_extra[kunci] = int(nilai)
                    except Exception:
                        pass
        gaya_mentah = _motion_peta_opsi(data, "styles", "style", "templates")
        if isinstance(gaya_mentah, dict):
            for kunci, nilai in gaya_mentah.items():
                if kunci in MOTION_GAYA and isinstance(nilai, dict):
                    for kolom in ("extra_price", "price_extra", "extra"):
                        if nilai.get(kolom) is not None:
                            try:
                                gaya_extra[kunci] = int(nilai[kolom])
                            except Exception:
                                pass
        berita = data.get("news_context") or {}
        if isinstance(berita, dict):
            harga = (berita.get("price") or berita.get("extra_price")
                     or berita.get("prices") or berita.get("extra") or {})
            if isinstance(harga, dict):
                for ai, nilai in harga.items():
                    if ai in MOTION_PENULIS:
                        try:
                            berita_extra[ai] = int(nilai)
                        except Exception:
                            pass
            elif isinstance(harga, (int, float)):
                berita_extra = {ai: int(harga) for ai in MOTION_PENULIS}
    return gaya_extra, berita_extra


def motion_opsi_publik():
    """Opsi Motion Grafis untuk UI: hanya harga jual, tanpa supplier."""
    data = _motion_ambil_opsi_supplier()
    paket = _motion_paket(data)
    gaya_extra, berita_extra = _motion_tambahan(data)
    contoh_gaya, contoh_suara = _motion_contoh(data)
    durasi_list = []
    for durasi in (30, 60, 120):
        p = paket[durasi]
        durasi_list.append({
            "duration": durasi,
            "label": f"{durasi} detik",
            "result_seconds": p["result_seconds"],
            "media_total": p["media_total"],
            "media_video": p["media_video"],
            "harga": {ai: _motion_harga_jual(p["price"][ai])
                      for ai in MOTION_PENULIS},
        })
    return {
        "gaya": [{"key": k, "label": v[0], "deskripsi": v[1],
                  "tambahan": _motion_harga_jual(gaya_extra[k]) - _motion_harga_jual(0)
                  if gaya_extra.get(k) else 0,
                  "pakai_media": k not in ("kartun", "kartun_cewek",
                                           "kartun_cowok", "kartun_hijab",
                                           "cerita", "stickman"),
                  "konteks_terbaru": k != "stickman",
                  "ada_contoh": bool(contoh_gaya.get(k))}
                 for k, v in MOTION_GAYA.items()],
        "suara": [{"key": k, "label": v[0], "deskripsi": v[1],
                   "khusus_cerita": k == "budi",
                   "ada_contoh": bool(contoh_suara.get(k))}
                  for k, v in MOTION_SUARA.items()],
        "penulis": [{"key": k, "label": v,
                     "tambahan": max(0, _motion_harga_jual(
                         paket[30]["price"][k])
                         - _motion_harga_jual(paket[30]["price"]["haiku"]))}
                    for k, v in MOTION_PENULIS.items()],
        "durasi": durasi_list,
        "konteks_terbaru_tersedia": bool(berita_extra),
        "konteks_terbaru_tambahan": {
            ai: (_motion_harga_jual(berita_extra[ai]) if berita_extra.get(ai) else 0)
            for ai in MOTION_PENULIS},
        "revisi_gratis": int((data or {}).get("free_revisions") or 2),
        "media": {"foto_maks_mb": 20, "video_maks_mb": 100,
                  "video_maks_detik": 10},
        "catatan": ("Naskah dibuat gratis dan bisa direvisi. Kredit baru "
                    "dipotong setelah kamu menyetujui render. Render gagal "
                    "= kredit kembali otomatis."),
    }


def _motion_estimasi(durasi, ai, gaya, news_context):
    data = _motion_ambil_opsi_supplier()
    paket = _motion_paket(data)
    gaya_extra, berita_extra = _motion_tambahan(data)
    dasar = paket[durasi]["price"][ai] + int(gaya_extra.get(gaya) or 0)
    if news_context:
        if not berita_extra.get(ai):
            return None
        dasar += int(berita_extra[ai])
    return dasar, _motion_harga_jual(dasar)


def _motion_baris_ke_dict(baris):
    (mid, uid, supplier_id, topic, style, duration, ai, voice, news,
     title, script_json, est, harga_sup, harga_jual, revisi, status,
     order_oid, caption, hashtags, created, updated) = baris
    try:
        naskah = json.loads(script_json or "[]")
    except Exception:
        naskah = []
    try:
        tagar = json.loads(hashtags or "[]")
    except Exception:
        tagar = []
    return {"id": mid, "topic": topic, "style": style,
            "style_label": MOTION_GAYA.get(style, (style,))[0],
            "duration": duration, "ai": ai, "voice": voice,
            "news_context": bool(news), "title": title or "",
            "script": naskah, "estimated_seconds": est,
            "harga": harga_jual, "free_revisions_left": revisi,
            "status": status, "order_id": order_oid,
            "caption": caption or "", "hashtags": tagar}


_MOTION_KOLOM = ("id,uid,supplier_id,topic,style,duration,ai,voice,"
                 "news_context,title,script_json,estimated_seconds,"
                 "harga_supplier,harga_jual,free_revisions,status,"
                 "order_oid,caption,hashtags,created,updated")


def _motion_ambil(c, uid, mid):
    baris = c.execute(f"SELECT {_MOTION_KOLOM} FROM motion_scripts "
                      "WHERE id=? AND uid=?", (mid, uid)).fetchone()
    return baris


def _motion_simpan_draft(c, uid, mid, kirim, r):
    harga_sup = int(r.get("price") or 0)
    harga_jual = _motion_harga_jual(harga_sup) if harga_sup else kirim["harga_jual"]
    kini = int(time.time())
    gaya = str(r.get("style") or kirim["style"])
    if gaya not in MOTION_GAYA:
        gaya = kirim["style"]
    c.execute(
        "INSERT INTO motion_scripts(id,uid,supplier_id,topic,style,duration,"
        "ai,voice,news_context,title,script_json,estimated_seconds,"
        "harga_supplier,harga_jual,free_revisions,status,created,updated) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'draft',?,?)",
        (mid, uid, str(r.get("id") or ""), kirim["topic"], gaya,
         kirim["duration"], kirim["ai"], kirim["voice"],
         1 if kirim["news_context"] else 0, str(r.get("title") or "")[:300],
         json.dumps(r.get("script") or [])[:20000],
         int(r.get("estimated_seconds") or 0), harga_sup, harga_jual,
         int(r.get("free_revisions_left")
             if r.get("free_revisions_left") is not None else 2),
         kini, kini))
    c.commit()
    return _motion_baris_ke_dict(_motion_ambil(c, uid, mid))


def motion_buat_naskah(uid, data):
    """Buat draft naskah Motion Grafis. Kredit BELUM dipotong."""
    data = data or {}
    topic = " ".join(str(data.get("topic") or "").split())
    if not 3 <= len(topic) <= 500:
        return 400, {"error": "Tema harus 3-500 karakter, cukup satu kalimat."}
    gaya = str(data.get("style") or "otomatis")
    if gaya not in MOTION_GAYA:
        return 400, {"error": "Gaya/template tidak tersedia."}
    try:
        durasi = int(data.get("duration") or 30)
    except Exception:
        return 400, {"error": "Durasi tidak valid."}
    if durasi not in (30, 60, 120):
        return 400, {"error": "Durasi harus 30, 60, atau 120 detik."}
    ai = str(data.get("ai") or "haiku")
    if ai not in MOTION_PENULIS:
        return 400, {"error": "Penulis naskah tidak tersedia."}
    suara = str(data.get("voice") or "arnold")
    if suara not in MOTION_SUARA:
        return 400, {"error": "Suara narasi tidak tersedia."}
    if gaya == "cerita" and suara not in ("budi", "ayu"):
        return 400, {"error": "Gaya Kartun Cerita memakai suara Budi atau Ayu."}
    if gaya != "cerita" and suara == "budi":
        return 400, {"error": "Suara Budi khusus gaya Kartun Cerita. Pilih Arnold, Hendra, Dewi, atau Ayu."}
    news = bool(data.get("news_context"))
    if news and ai == "gemini":
        return 400, {"error": "Konteks Terbaru memakai Penulis Standar/Detail/Premium."}
    if news and gaya == "stickman":
        return 400, {"error": "Gaya Stickman belum mendukung Konteks Terbaru."}
    media_mentah = data.get("media") or []
    if not isinstance(media_mentah, list):
        return 400, {"error": "Media tidak valid."}
    media, jumlah_video = [], 0
    for item in media_mentah:
        if isinstance(item, dict):
            mid_media, kind = item.get("id"), str(item.get("kind") or "")
        else:
            mid_media, kind = item, ""
        if not _media_id_valid(mid_media):
            return 400, {"error": "Media referensi tidak valid. Upload ulang."}
        media.append(mid_media)
        if kind == "video":
            jumlah_video += 1
    c_media = _web_db(db())
    for _mid in media:
        if not _media_milik_user(c_media, uid, _mid):
            return 400, {"error": "Media bukan milik akunmu. Upload ulang media itu."}
    paket = _motion_paket(_motion_ambil_opsi_supplier())[durasi]
    if len(media) > paket["media_total"] or jumlah_video > paket["media_video"]:
        return 400, {"error": (f"Durasi {durasi} detik memakai maks "
                               f"{paket['media_total']} media "
                               f"({paket['media_video']} video).")}
    if media and gaya in ("kartun", "kartun_cewek", "kartun_cowok",
                          "kartun_hijab", "cerita", "stickman"):
        return 400, {"error": "Gaya ini belum memakai foto/video/logo sendiri."}
    estimasi = _motion_estimasi(durasi, ai, gaya, news)
    if estimasi is None:
        return 503, {"error": "Konteks Terbaru sedang tidak bisa dihargai. "
                              "Matikan pilihan itu atau coba lagi nanti."}
    if not MULLER_KEY:
        return 503, {"error": "Server Motion Grafis belum tersambung. "
                              "Kredit tidak dipotong."}
    if not _rate_ok(f"motion-naskah:{uid}", 10, 3600):
        return 429, {"error": "Batas buat naskah per jam tercapai. Coba lagi nanti."}
    body = {"topic": topic, "duration": durasi, "style": gaya,
            "ai": ai, "voice": suara, "news_context": news}
    if media:
        body["media"] = media
    try:
        r = rest("POST", "/motion/scripts", body)
    except Exception:
        return 502, {"error": "Naskah gagal dibuat. Kredit tidak dipotong, coba lagi."}
    if not r.get("id") or not r.get("script"):
        return 502, {"error": "Naskah gagal dibuat. Kredit tidak dipotong, coba lagi."}
    kirim = {"topic": topic, "style": gaya, "duration": durasi, "ai": ai,
             "voice": suara, "news_context": news,
             "harga_jual": estimasi[1]}
    c = _web_db(db())
    hasil = _motion_simpan_draft(c, uid, "mg-" + _uuid.uuid4().hex[:20],
                                 kirim, r)
    hasil["saldo"] = saldo(uid)
    return 201, hasil


def motion_revisi_naskah(uid, data):
    data = data or {}
    mid = str(data.get("id") or "")
    instruksi = " ".join(str(data.get("instruction") or "").split())
    if not 3 <= len(instruksi) <= 500:
        return 400, {"error": "Instruksi revisi harus 3-500 karakter."}
    c = _web_db(db())
    baris = _motion_ambil(c, uid, mid)
    if not baris:
        return 404, {"error": "Draft naskah tidak ditemukan."}
    draft = _motion_baris_ke_dict(baris)
    if draft["status"] != "draft":
        return 409, {"error": "Naskah sudah disetujui, tidak bisa direvisi."}
    if draft["free_revisions_left"] <= 0:
        return 409, {"error": "Jatah revisi gratis sudah habis."}
    if not _rate_ok(f"motion-revisi:{uid}", 20, 3600):
        return 429, {"error": "Batas revisi per jam tercapai."}
    try:
        r = rest("POST", f"/motion/scripts/{baris[2]}/revise",
                 {"instruction": instruksi})
    except Exception:
        return 502, {"error": "Revisi gagal. Kredit tidak dipotong, coba lagi."}
    if not r.get("script"):
        return 502, {"error": "Revisi gagal. Kredit tidak dipotong, coba lagi."}
    harga_sup = int(r.get("price") or baris[12] or 0)
    c.execute("UPDATE motion_scripts SET title=?, script_json=?, "
              "estimated_seconds=?, harga_supplier=?, harga_jual=?, "
              "free_revisions=?, updated=? WHERE id=? AND uid=?",
              (str(r.get("title") or draft["title"])[:300],
               json.dumps(r.get("script") or [])[:20000],
               int(r.get("estimated_seconds") or draft["estimated_seconds"] or 0),
               harga_sup, _motion_harga_jual(harga_sup),
               int(r.get("free_revisions_left")
                   if r.get("free_revisions_left") is not None
                   else max(0, draft["free_revisions_left"] - 1)),
               int(time.time()), mid, uid))
    c.commit()
    hasil = _motion_baris_ke_dict(_motion_ambil(c, uid, mid))
    hasil["saldo"] = saldo(uid)
    return 200, hasil


def motion_setujui_render(uid, data):
    """Setujui draft -> potong kredit user -> render supplier.

    Urutan aman: order lokal dibuat + kredit dipotong atomik DULU,
    baru approve supplier. Approve gagal -> refund tepat sekali.
    Approve ulang draft yang sama tidak memotong dua kali.
    """
    data = data or {}
    mid = str(data.get("id") or "")
    kirim_telegram = bool(data.get("send_to_telegram"))
    if kirim_telegram and (not uid or uid <= 0):
        return 400, {"error": "Akun Telegram belum terhubung. Sambungkan "
                              "akun bot di Profil Saya dulu, atau matikan "
                              "toggle kirim ke Telegram."}
    c = _web_db(db())
    baris = _motion_ambil(c, uid, mid)
    if not baris:
        return 404, {"error": "Draft naskah tidak ditemukan."}
    draft = _motion_baris_ke_dict(baris)
    order_gagal = None
    if draft["order_id"]:
        hasil = _cek_order_web(uid, draft["order_id"])
        if hasil and hasil.get("status") != "failed":
            hasil.update({"id": mid, "title": draft["title"],
                          "script": draft["script"]})
            return 200, hasil
        # Render sebelumnya gagal & sudah di-refund: draft boleh
        # dicoba lagi, bukan terkunci selamanya.
        order_gagal = draft["order_id"]
    if draft["status"] != "draft" and not order_gagal:
        return 409, {"error": "Draft ini sudah tidak bisa dirender."}
    harga = int(draft["harga"] or 0)
    if harga <= 0:
        return 503, {"error": "Harga render belum tersedia. Kredit tidak dipotong."}
    if saldo(uid) < harga:
        return 402, {"error": f"Saldo {saldo(uid):,} kredit; butuh {harga:,} "
                              "kredit. Top up dulu ya.".replace(",", "."),
                     "saldo": saldo(uid), "harga": harga}
    if not MULLER_KEY:
        return 503, {"error": "Server Motion Grafis belum tersambung. "
                              "Kredit tidak dipotong."}
    try:
        stok = _saldo_stok_supplier("generate")
    except Exception:
        return 503, {"error": "Server render tidak terjangkau. Kredit tidak dipotong."}
    if baris[12] and stok < int(baris[12]):
        for a in ADMIN_IDS:
            try:
                api("sendMessage", {"chat_id": a, "text":
                    f"⚠️ Stok render PIN MEDIA menipis: {stok} kredit. "
                    "Segera top-up stok."})
            except Exception:
                pass
        return 503, {"error": "Stok render sedang menipis/antre. "
                              "Kredit tidak dipotong, coba lagi nanti."}
    # Idem dasar menjaga dobel klik; order lama yang sudah gagal
    # (termasuk approve gagal yang order_oid-nya dilepas) diganti
    # idem retry per order gagal agar percobaan baru bisa jalan,
    # tetap satu order per kegagalan yang sama.
    idem = f"motion:{mid}"
    oid = status = None
    for _ in range(12):
        oid, status = dompet.buat_order(
            db(), uid, uid, "motion_grafis", "video", harga,
            draft["topic"], "web-motion", idem,
            kirim_telegram=kirim_telegram, rasio="9:16",
            durasi=draft.get("duration"), mode_generate=draft.get("style"))
        if status != "sudah_ada":
            break
        lama = dompet.ambil_order(db(), oid)
        if not lama or lama["status"] != "failed":
            break
        idem = f"motion:{mid}:retry:{oid}"
    if status == "sudah_ada":
        c.execute("UPDATE motion_scripts SET order_oid=?, status='processing', "
                  "updated=? WHERE id=?", (oid, int(time.time()), mid))
        c.commit()
        hasil = _cek_order_web(uid, oid)
        hasil.update({"id": mid, "title": draft["title"],
                      "script": draft["script"]})
        return 200, hasil
    if status != "baru":
        return 402, {"error": "Saldo tidak cukup. Kredit tidak dipotong.",
                     "saldo": saldo(uid), "harga": harga}
    c.execute("UPDATE motion_scripts SET order_oid=?, status='processing', "
              "updated=? WHERE id=?", (oid, int(time.time()), mid))
    c.commit()
    try:
        r = rest("POST", f"/motion/scripts/{baris[2]}/approve", {})
        supplier_id = str(r.get("id") or baris[2])
    except Exception:
        dompet.refund_order(db(), oid, "gagal mulai")
        c.execute("UPDATE motion_scripts SET status='draft', order_oid=NULL, "
                  "updated=? WHERE id=?", (int(time.time()), mid))
        c.commit()
        return 502, {"error": "Render gagal dimulai, kredit sudah dikembalikan.",
                     "saldo": saldo(uid)}
    dompet.tandai_processing(db(), oid, supplier_id)
    threading.Thread(target=_pantau_order_web,
                     args=(uid, oid, "motion_grafis", harga),
                     daemon=True).start()
    hasil = _cek_order_web(uid, oid)
    hasil.update({"id": mid, "title": draft["title"],
                  "script": draft["script"],
                  "estimated_seconds": draft["estimated_seconds"]})
    return 202, hasil


def motion_daftar_draft(uid):
    """Draft/render Motion Grafis terakhir milik user (bisa dilanjutkan)."""
    c = _web_db(db())
    baris = c.execute(
        f"SELECT {_MOTION_KOLOM} FROM motion_scripts WHERE uid=? "
        "ORDER BY updated DESC, created DESC LIMIT 10", (uid,)).fetchall()
    return {"draft": [_motion_baris_ke_dict(b) for b in baris],
            "saldo": saldo(uid)}


def motion_status(uid, mid):
    c = _web_db(db())
    baris = _motion_ambil(c, uid, mid)
    if not baris:
        return 404, {"error": "Draft naskah tidak ditemukan."}
    draft = _motion_baris_ke_dict(baris)
    if draft["order_id"]:
        hasil = _cek_order_web(uid, draft["order_id"])
        if hasil:
            draft.update(hasil)
            draft["id"] = mid
    draft["saldo"] = saldo(uid)
    return 200, draft


# ===== Video Faceless (stok visual + narasi + musik + teks) =====
# Integrasi API resmi supplier /faceless/... (bukan scrape aset):
# tema -> naskah GRATIS -> revisi terbatas -> setujui -> kredit user
# dipotong harga jual -> render MP4 berisi gambar/video stok yang
# nyambung tiap kalimat, suara narasi, teks per kata, musik latar.
# Media sendiri opsional: media_mode mix (campur stok) / only_mine
# (hanya media user). Nama/biaya/URL supplier tidak dirender ke user.
FACELESS_JENIS_CADANGAN = {
    "otomatis": ("Otomatis", "Jenis dipilih AI sesuai tema. Paling aman kalau belum yakin."),
    "motivasi": ("Kata Motivasi", "Kalimat penyemangat dan renungan singkat yang mudah dibagikan."),
    "fakta": ("Fakta Unik", "Fakta mengejutkan yang bikin penonton berhenti scroll."),
    "daftar": ("Daftar (5 Hal…)", "Hitungan mundur / daftar poin yang enak diikuti sampai habis."),
    "tips": ("Tips & Cara", "Langkah praktis yang bisa langsung dipraktikkan penonton."),
    "cerita": ("Cerita Singkat", "Kisah pendek bertutur dengan penutup yang membekas."),
    "edukasi": ("Edukasi", "Penjelasan konsep/fakta dengan bahasa sederhana."),
    "sejarah": ("Sejarah / Tokoh", "Peristiwa dan tokoh penting diceritakan ringkas."),
    "renungan": ("Renungan", "Refleksi tenang untuk konten malam dan pengingat diri."),
}
FACELESS_SUARA = {k: v for k, v in MOTION_SUARA.items() if k != "budi"}
FACELESS_MEDIA_MODE = {
    "mix": ("Campur Stok", "Visual stok dipilihkan tiap kalimat; media sendiri boleh ikut dicampur."),
    "only_mine": ("Hanya Media Saya", "Render hanya memakai foto/video yang kamu upload."),
}
FACELESS_MEDIA_MAKS = {30: 5, 60: 8, 120: 13}
_FACELESS_OPSI_CACHE = {"ts": 0, "data": None}
_FACELESS_OPSI_LOCK = threading.Lock()


def _faceless_ambil_opsi_supplier():
    """GET /faceless/options supplier (cache 1 jam). None bila gagal."""
    kini = time.time()
    with _FACELESS_OPSI_LOCK:
        if _FACELESS_OPSI_CACHE["data"] and kini - _FACELESS_OPSI_CACHE["ts"] < 3600:
            return _FACELESS_OPSI_CACHE["data"]
    if not MULLER_KEY:
        return None
    try:
        data = rest("GET", "/faceless/options")
        if not isinstance(data, dict) or not data:
            return None
    except Exception:
        return None
    with _FACELESS_OPSI_LOCK:
        _FACELESS_OPSI_CACHE.update(ts=kini, data=data)
    return data


def _faceless_jenis(data):
    """Jenis konten dari opsi supplier; cadangan label bot bila kosong.

    Kunci persis mengikuti supplier (types/type/content_types) agar
    tidak menebak enum; label/deskripsi supplier dibersihkan seperlunya
    dan nama supplier tidak ikut tampil.
    """
    mentah = _motion_peta_opsi(data, "types", "type", "content_types",
                               "categories", "jenis")
    jenis = {}
    for kunci, nilai in mentah.items():
        kunci = str(kunci).strip()
        if not kunci or len(kunci) > 80:
            continue
        label = str(nilai.get("label") or nilai.get("name")
                    or nilai.get("title") or kunci).strip()[:80]
        # Slug internal (mis. fakta_unik) tidak boleh tampil mentah.
        alias = {"fakta_unik": "fakta", "kata_motivasi": "motivasi",
                 "tips_cara": "tips", "cerita_singkat": "cerita",
                 "sejarah_tokoh": "sejarah"}
        cadangan = FACELESS_JENIS_CADANGAN.get(alias.get(kunci, kunci))
        if cadangan and (label == kunci or "_" in label
                         or label.lower() == kunci.lower()):
            label = cadangan[0]
        elif "_" in label:
            label = label.replace("_", " ").strip().title()[:80]
        deskripsi = katalog.teks_tampil(nilai.get("description") or nilai.get("desc")
                        or nilai.get("deskripsi") or "").strip()[:240]
        if not deskripsi:
            deskripsi = FACELESS_JENIS_CADANGAN.get(
                alias.get(kunci, kunci),
                ("", "Video tanpa wajah dengan stok visual, narasi, musik, dan teks per kata."))[1]
        jenis[kunci] = (label, deskripsi)
    return jenis or dict(FACELESS_JENIS_CADANGAN)


def _faceless_jenis_extra(data, jenis):
    extra = {}
    if isinstance(data, dict):
        for kolom in ("type_extra_price", "types_extra_price",
                      "content_type_extra_price"):
            mentah = data.get(kolom) or {}
            if isinstance(mentah, dict):
                for kunci, nilai in mentah.items():
                    if kunci in jenis:
                        try:
                            extra[kunci] = int(nilai)
                        except Exception:
                            pass
        mentah = _motion_peta_opsi(data, "types", "type", "content_types",
                                   "categories", "jenis")
        for kunci, nilai in mentah.items():
            if kunci in jenis and isinstance(nilai, dict):
                for kolom in ("extra_price", "price_extra", "extra"):
                    if nilai.get(kolom) is not None:
                        try:
                            extra[kunci] = int(nilai[kolom])
                        except Exception:
                            pass
    return extra


def _faceless_paket(data):
    paket = _motion_paket(data)
    for durasi, maks in FACELESS_MEDIA_MAKS.items():
        # Dokumentasi resmi: Faceless 30/60/120 = maks 5/8/13 media.
        # Bila opsi supplier memberi batas lebih besar, pakai itu.
        paket[durasi]["media_total"] = max(
            int(paket[durasi].get("media_total") or 0), maks) \
            if data else maks
        paket[durasi]["media_video"] = paket[durasi]["media_total"]
    return paket


def _faceless_contoh(data, jenis):
    mentah_jenis = _motion_peta_opsi(data, "types", "type",
                                     "content_types", "categories", "jenis")
    mentah_suara = _motion_peta_opsi(data, "voices", "voice", "narrators")
    return (
        {k: _motion_url_contoh(v, "sample_video", "sample", "sample_url",
                               "video_url", "preview_video", "preview_url",
                               "url")
         for k, v in mentah_jenis.items() if k in jenis},
        {k: _motion_url_contoh(v, "sample_audio", "sample", "sample_url",
                               "audio_url", "preview_audio", "preview_url",
                               "url")
         for k, v in mentah_suara.items() if k in FACELESS_SUARA},
    )


_FACELESS_CONTOH_CACHE = {}
_FACELESS_CONTOH_LOCK = threading.Lock()


def faceless_contoh_media(jenis_media, kunci):
    """Contoh jenis/suara lewat server PIN MEDIA; URL supplier sembunyi."""
    data = _faceless_ambil_opsi_supplier()
    jenis = _faceless_jenis(data)
    contoh_jenis, contoh_suara = _faceless_contoh(data, jenis)
    url = (contoh_jenis.get(kunci) if jenis_media == "jenis"
           else contoh_suara.get(kunci) if jenis_media == "suara" else "")
    if not url:
        return None
    cache_key = (jenis_media, kunci, url)
    kini = time.time()
    with _FACELESS_CONTOH_LOCK:
        tersimpan = _FACELESS_CONTOH_CACHE.get(cache_key)
        if tersimpan and kini - tersimpan[0] < 3600:
            return tersimpan[1], tersimpan[2]
    try:
        isi, mime = fitur.unduh_media_publik(url)
    except Exception:
        return None
    keluarga = mime.split("/", 1)[0]
    if jenis_media == "jenis" and keluarga != "video":
        return None
    if jenis_media == "suara" and keluarga != "audio":
        return None
    if len(isi) > 25 * 1024 * 1024:
        return None
    if len(isi) <= 8 * 1024 * 1024:
        with _FACELESS_CONTOH_LOCK:
            total = sum(len(v[1]) for v in _FACELESS_CONTOH_CACHE.values())
            if total + len(isi) <= 64 * 1024 * 1024:
                _FACELESS_CONTOH_CACHE[cache_key] = (kini, isi, mime)
    return isi, mime


def faceless_opsi_publik():
    """Opsi Video Faceless untuk UI: hanya harga jual, tanpa supplier."""
    data = _faceless_ambil_opsi_supplier()
    jenis = _faceless_jenis(data)
    extra = _faceless_jenis_extra(data, jenis)
    paket = _faceless_paket(data)
    contoh_jenis, contoh_suara = _faceless_contoh(data, jenis)
    return {
        "jenis": [{"key": k, "label": v[0], "deskripsi": v[1],
                   "tambahan": _motion_harga_jual(extra[k]) - _motion_harga_jual(0)
                   if extra.get(k) else 0,
                   "ada_contoh": bool(contoh_jenis.get(k))}
                  for k, v in jenis.items()],
        "suara": [{"key": k, "label": v[0], "deskripsi": v[1],
                   "ada_contoh": bool(contoh_suara.get(k))}
                  for k, v in FACELESS_SUARA.items()],
        "penulis": [{"key": k, "label": v,
                     "tambahan": max(0, _motion_harga_jual(
                         paket[30]["price"][k])
                         - _motion_harga_jual(paket[30]["price"]["haiku"]))}
                    for k, v in MOTION_PENULIS.items()],
        "durasi": [{"duration": durasi, "label": f"{durasi} detik",
                    "result_seconds": paket[durasi]["result_seconds"],
                    "media_total": paket[durasi]["media_total"],
                    "media_video": paket[durasi]["media_video"],
                    "harga": {ai: _motion_harga_jual(
                        paket[durasi]["price"][ai])
                        for ai in MOTION_PENULIS}}
                   for durasi in (30, 60, 120)],
        "media_mode": [{"key": k, "label": v[0], "deskripsi": v[1]}
                       for k, v in FACELESS_MEDIA_MODE.items()],
        "revisi_gratis": int((data or {}).get("free_revisions") or 2),
        "media": {"foto_maks_mb": 20, "video_maks_mb": 100,
                  "video_maks_detik": 10},
        "catatan": ("Naskah dibuat gratis dan bisa direvisi. Kredit baru "
                    "dipotong setelah kamu menyetujui render. Hasil MP4 "
                    "berisi stok visual, suara narasi, teks per kata, "
                    "musik latar, caption, dan hashtag. Render gagal = "
                    "kredit kembali otomatis."),
    }


def _faceless_estimasi(durasi, ai, jenis_kunci):
    data = _faceless_ambil_opsi_supplier()
    paket = _faceless_paket(data)
    extra = _faceless_jenis_extra(data, _faceless_jenis(data))
    dasar = paket[durasi]["price"][ai] + int(extra.get(jenis_kunci) or 0)
    return dasar, _motion_harga_jual(dasar)


def _faceless_baris_ke_dict(baris):
    (fid, uid, supplier_id, topic, content_type, duration, ai, voice,
     media_mode, title, script_json, est, harga_sup, harga_jual, revisi,
     status, order_oid, caption, hashtags, created, updated) = baris
    try:
        naskah = json.loads(script_json or "[]")
    except Exception:
        naskah = []
    try:
        tagar = json.loads(hashtags or "[]")
    except Exception:
        tagar = []
    jenis = _faceless_jenis(_faceless_ambil_opsi_supplier())
    return {"id": fid, "topic": topic, "type": content_type,
            "type_label": jenis.get(content_type,
                                    FACELESS_JENIS_CADANGAN.get(
                                        content_type, (content_type,)))[0],
            "duration": duration, "ai": ai, "voice": voice,
            "media_mode": media_mode or "mix", "title": title or "",
            "script": naskah, "estimated_seconds": est,
            "harga": harga_jual, "free_revisions_left": revisi,
            "status": status, "order_id": order_oid,
            "caption": caption or "", "hashtags": tagar}


_FACELESS_KOLOM = ("id,uid,supplier_id,topic,content_type,duration,ai,"
                   "voice,media_mode,title,script_json,estimated_seconds,"
                   "harga_supplier,harga_jual,free_revisions,status,"
                   "order_oid,caption,hashtags,created,updated")


def _faceless_ambil(c, uid, fid):
    return c.execute(f"SELECT {_FACELESS_KOLOM} FROM faceless_scripts "
                     "WHERE id=? AND uid=?", (fid, uid)).fetchone()


def _faceless_simpan_draft(c, uid, fid, kirim, r):
    harga_sup = int(r.get("price") or 0)
    harga_jual = _motion_harga_jual(harga_sup) if harga_sup else kirim["harga_jual"]
    kini = int(time.time())
    jenis_kunci = str(r.get("type") or kirim["type"])
    if jenis_kunci not in _faceless_jenis(_faceless_ambil_opsi_supplier()):
        jenis_kunci = kirim["type"]
    c.execute(
        "INSERT INTO faceless_scripts(id,uid,supplier_id,topic,content_type,"
        "duration,ai,voice,media_mode,title,script_json,estimated_seconds,"
        "harga_supplier,harga_jual,free_revisions,status,created,updated) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'draft',?,?)",
        (fid, uid, str(r.get("id") or ""), kirim["topic"], jenis_kunci,
         kirim["duration"], kirim["ai"], kirim["voice"], kirim["media_mode"],
         str(r.get("title") or "")[:300],
         json.dumps(r.get("script") or [])[:20000],
         int(r.get("estimated_seconds") or 0), harga_sup, harga_jual,
         int(r.get("free_revisions_left")
             if r.get("free_revisions_left") is not None else 2),
         kini, kini))
    c.commit()
    return _faceless_baris_ke_dict(_faceless_ambil(c, uid, fid))


def faceless_buat_naskah(uid, data):
    """Buat draft naskah Video Faceless. Kredit BELUM dipotong."""
    data = data or {}
    topic = " ".join(str(data.get("topic") or "").split())
    if not 3 <= len(topic) <= 500:
        return 400, {"error": "Tema harus 3-500 karakter, cukup satu kalimat."}
    opsi = _faceless_ambil_opsi_supplier()
    jenis = _faceless_jenis(opsi)
    jenis_kunci = str(data.get("type") or next(iter(jenis)))
    if jenis_kunci not in jenis:
        return 400, {"error": "Jenis konten tidak tersedia."}
    try:
        durasi = int(data.get("duration") or 30)
    except Exception:
        return 400, {"error": "Durasi tidak valid."}
    if durasi not in (30, 60, 120):
        return 400, {"error": "Durasi harus 30, 60, atau 120 detik."}
    ai = str(data.get("ai") or "haiku")
    if ai not in MOTION_PENULIS:
        return 400, {"error": "Penulis naskah tidak tersedia."}
    suara = str(data.get("voice") or "arnold")
    if suara not in FACELESS_SUARA:
        return 400, {"error": "Suara narasi tidak tersedia. Pilih Arnold, Hendra, Dewi, atau Ayu."}
    media_mode = str(data.get("media_mode") or "mix")
    if media_mode not in FACELESS_MEDIA_MODE:
        return 400, {"error": "Mode media tidak valid."}
    media_mentah = data.get("media") or []
    if not isinstance(media_mentah, list):
        return 400, {"error": "Media tidak valid."}
    media = []
    for item in media_mentah:
        mid_media = item.get("id") if isinstance(item, dict) else item
        if not _media_id_valid(mid_media):
            return 400, {"error": "Media referensi tidak valid. Upload ulang."}
        media.append(mid_media)
    c_media = _web_db(db())
    for _mid in media:
        if not _media_milik_user(c_media, uid, _mid):
            return 400, {"error": "Media bukan milik akunmu. Upload ulang media itu."}
    paket = _faceless_paket(opsi)[durasi]
    if len(media) > paket["media_total"]:
        return 400, {"error": (f"Durasi {durasi} detik memakai maks "
                               f"{paket['media_total']} media sendiri.")}
    if media_mode == "only_mine" and not media:
        return 400, {"error": "Mode Hanya Media Saya wajib upload foto/video dulu, atau pilih Campur Stok."}
    estimasi = _faceless_estimasi(durasi, ai, jenis_kunci)
    if not MULLER_KEY:
        return 503, {"error": "Server Video Faceless belum tersambung. "
                              "Kredit tidak dipotong."}
    if not _rate_ok(f"faceless-naskah:{uid}", 10, 3600):
        return 429, {"error": "Batas buat naskah per jam tercapai. Coba lagi nanti."}
    body = {"topic": topic, "duration": durasi, "type": jenis_kunci,
            "ai": ai, "voice": suara, "media_mode": media_mode}
    if media:
        body["media"] = media
    try:
        r = rest("POST", "/faceless/scripts", body)
    except Exception:
        return 502, {"error": "Naskah gagal dibuat. Kredit tidak dipotong, coba lagi."}
    if not r.get("id") or not r.get("script"):
        return 502, {"error": "Naskah gagal dibuat. Kredit tidak dipotong, coba lagi."}
    kirim = {"topic": topic, "type": jenis_kunci, "duration": durasi,
             "ai": ai, "voice": suara, "media_mode": media_mode,
             "harga_jual": estimasi[1]}
    c = _web_db(db())
    hasil = _faceless_simpan_draft(c, uid, "fl-" + _uuid.uuid4().hex[:20],
                                   kirim, r)
    hasil["saldo"] = saldo(uid)
    return 201, hasil


def faceless_revisi_naskah(uid, data):
    data = data or {}
    fid = str(data.get("id") or "")
    instruksi = " ".join(str(data.get("instruction") or "").split())
    if not 3 <= len(instruksi) <= 500:
        return 400, {"error": "Instruksi revisi harus 3-500 karakter."}
    c = _web_db(db())
    baris = _faceless_ambil(c, uid, fid)
    if not baris:
        return 404, {"error": "Draft naskah tidak ditemukan."}
    draft = _faceless_baris_ke_dict(baris)
    if draft["status"] != "draft":
        return 409, {"error": "Naskah sudah disetujui, tidak bisa direvisi."}
    if draft["free_revisions_left"] <= 0:
        return 409, {"error": "Jatah revisi gratis sudah habis."}
    if not _rate_ok(f"faceless-revisi:{uid}", 20, 3600):
        return 429, {"error": "Batas revisi per jam tercapai."}
    try:
        r = rest("POST", f"/faceless/scripts/{baris[2]}/revise",
                 {"instruction": instruksi})
    except Exception:
        return 502, {"error": "Revisi gagal. Kredit tidak dipotong, coba lagi."}
    if not r.get("script"):
        return 502, {"error": "Revisi gagal. Kredit tidak dipotong, coba lagi."}
    harga_sup = int(r.get("price") or baris[12] or 0)
    c.execute("UPDATE faceless_scripts SET title=?, script_json=?, "
              "estimated_seconds=?, harga_supplier=?, harga_jual=?, "
              "free_revisions=?, updated=? WHERE id=? AND uid=?",
              (str(r.get("title") or draft["title"])[:300],
               json.dumps(r.get("script") or [])[:20000],
               int(r.get("estimated_seconds") or draft["estimated_seconds"] or 0),
               harga_sup, _motion_harga_jual(harga_sup),
               int(r.get("free_revisions_left")
                   if r.get("free_revisions_left") is not None
                   else max(0, draft["free_revisions_left"] - 1)),
               int(time.time()), fid, uid))
    c.commit()
    hasil = _faceless_baris_ke_dict(_faceless_ambil(c, uid, fid))
    hasil["saldo"] = saldo(uid)
    return 200, hasil


def faceless_setujui_render(uid, data):
    """Setujui draft -> potong kredit user -> render supplier.

    Order lokal + potong atomik dulu, baru approve supplier; approve
    gagal refund tepat sekali dan draft bisa dicoba lagi. Approve
    ulang tidak memotong dua kali (idem faceless:<id>).
    """
    data = data or {}
    fid = str(data.get("id") or "")
    kirim_telegram = bool(data.get("send_to_telegram"))
    if kirim_telegram and (not uid or uid <= 0):
        return 400, {"error": "Akun Telegram belum terhubung. Sambungkan "
                              "akun bot di Profil Saya dulu, atau matikan "
                              "toggle kirim ke Telegram."}
    c = _web_db(db())
    baris = _faceless_ambil(c, uid, fid)
    if not baris:
        return 404, {"error": "Draft naskah tidak ditemukan."}
    draft = _faceless_baris_ke_dict(baris)
    order_gagal = None
    if draft["order_id"]:
        hasil = _cek_order_web(uid, draft["order_id"])
        if hasil and hasil.get("status") != "failed":
            hasil.update({"id": fid, "title": draft["title"],
                          "script": draft["script"]})
            return 200, hasil
        # Render sebelumnya gagal & sudah di-refund: draft boleh
        # dicoba lagi, bukan terkunci selamanya.
        order_gagal = draft["order_id"]
    if draft["status"] != "draft" and not order_gagal:
        return 409, {"error": "Draft ini sudah tidak bisa dirender."}
    harga = int(draft["harga"] or 0)
    if harga <= 0:
        return 503, {"error": "Harga render belum tersedia. Kredit tidak dipotong."}
    if saldo(uid) < harga:
        return 402, {"error": f"Saldo {saldo(uid):,} kredit; butuh {harga:,} "
                              "kredit. Top up dulu ya.".replace(",", "."),
                     "saldo": saldo(uid), "harga": harga}
    if not MULLER_KEY:
        return 503, {"error": "Server Video Faceless belum tersambung. "
                              "Kredit tidak dipotong."}
    try:
        stok = _saldo_stok_supplier("generate")
    except Exception:
        return 503, {"error": "Server render tidak terjangkau. Kredit tidak dipotong."}
    if baris[12] and stok < int(baris[12]):
        for a in ADMIN_IDS:
            try:
                api("sendMessage", {"chat_id": a, "text":
                    f"⚠️ Stok render PIN MEDIA menipis: {stok} kredit. "
                    "Segera top-up stok."})
            except Exception:
                pass
        return 503, {"error": "Stok render sedang menipis/antre. "
                              "Kredit tidak dipotong, coba lagi nanti."}
    # Idem dasar menjaga dobel klik; order lama yang sudah gagal
    # (termasuk approve gagal yang order_oid-nya dilepas) diganti
    # idem retry per order gagal agar percobaan baru bisa jalan,
    # tetap satu order per kegagalan yang sama.
    idem = f"faceless:{fid}"
    oid = status = None
    for _ in range(12):
        oid, status = dompet.buat_order(
            db(), uid, uid, "faceless_video", "video", harga,
            draft["topic"], "web-faceless", idem,
            kirim_telegram=kirim_telegram, rasio="9:16",
            durasi=draft.get("duration"), mode_generate=draft.get("type"))
        if status != "sudah_ada":
            break
        lama = dompet.ambil_order(db(), oid)
        if not lama or lama["status"] != "failed":
            break
        idem = f"faceless:{fid}:retry:{oid}"
    if status == "sudah_ada":
        c.execute("UPDATE faceless_scripts SET order_oid=?, status='processing', "
                  "updated=? WHERE id=?", (oid, int(time.time()), fid))
        c.commit()
        hasil = _cek_order_web(uid, oid)
        hasil.update({"id": fid, "title": draft["title"],
                      "script": draft["script"]})
        return 200, hasil
    if status != "baru":
        return 402, {"error": "Saldo tidak cukup. Kredit tidak dipotong.",
                     "saldo": saldo(uid), "harga": harga}
    c.execute("UPDATE faceless_scripts SET order_oid=?, status='processing', "
              "updated=? WHERE id=?", (oid, int(time.time()), fid))
    c.commit()
    try:
        r = rest("POST", f"/faceless/scripts/{baris[2]}/approve", {})
        supplier_id = str(r.get("id") or baris[2])
    except Exception:
        dompet.refund_order(db(), oid, "gagal mulai")
        c.execute("UPDATE faceless_scripts SET status='draft', order_oid=NULL, "
                  "updated=? WHERE id=?", (int(time.time()), fid))
        c.commit()
        return 502, {"error": "Render gagal dimulai, kredit sudah dikembalikan.",
                     "saldo": saldo(uid)}
    dompet.tandai_processing(db(), oid, supplier_id)
    threading.Thread(target=_pantau_order_web,
                     args=(uid, oid, "faceless_video", harga),
                     daemon=True).start()
    hasil = _cek_order_web(uid, oid)
    hasil.update({"id": fid, "title": draft["title"],
                  "script": draft["script"],
                  "estimated_seconds": draft["estimated_seconds"]})
    return 202, hasil


def faceless_daftar_draft(uid):
    c = _web_db(db())
    baris = c.execute(
        f"SELECT {_FACELESS_KOLOM} FROM faceless_scripts WHERE uid=? "
        "ORDER BY updated DESC, created DESC LIMIT 10", (uid,)).fetchall()
    return {"draft": [_faceless_baris_ke_dict(b) for b in baris],
            "saldo": saldo(uid)}


def faceless_status(uid, fid):
    c = _web_db(db())
    baris = _faceless_ambil(c, uid, fid)
    if not baris:
        return 404, {"error": "Draft naskah tidak ditemukan."}
    draft = _faceless_baris_ke_dict(baris)
    if draft["order_id"]:
        hasil = _cek_order_web(uid, draft["order_id"])
        if hasil:
            draft.update(hasil)
            draft["id"] = fid
    draft["saldo"] = saldo(uid)
    return 200, draft



# ===== Studio Karakter (fungsi & tata letak ala studio karakter) =====
# Sheet/variasi/swap memakai model gambar katalog yang mendukung foto
# acuan; harga estimasi dan potongan nyata sama-sama dari katalog.py
# (standar x1,40 / premium x1,30, auto-update, >20% ditahan admin).
KARAKTER_MODEL_KEYS = [k for k in (
    "g_nb3v17", "g_gpt26", "g_nb21", "g_sd55", "g_nb3v7",
    "g_sd50p", "g_nbp") if k in WEB_MODELS]
KARAKTER_AKSI = {
    "pembuat": {"label": "Pembuat Karakter",
                "deskripsi": "Ciptakan karakter original dari kategori gaya, wajah, busana, latar, kamera, dan efek. Bisa tanpa karakter tersimpan.",
                "rasio": "3:4", "foto_kedua": False},
    "sheet": {"label": "Character Sheet",
              "deskripsi": "Lembar karakter: tampak depan, samping, belakang, ekspresi, dan detail outfit dalam satu gambar.",
              "rasio": "16:9", "foto_kedua": False},
    "portrait": {"label": "Potret Utama",
                 "deskripsi": "Potret utama karakter untuk cover dan referensi berikutnya.",
                 "rasio": "3:4", "foto_kedua": False},
    "pose": {"label": "Variasi Pose",
             "deskripsi": "Pose baru, wajah dan outfit khas tetap sama.",
             "rasio": "3:4", "foto_kedua": False},
    "ekspresi": {"label": "Variasi Ekspresi",
                 "deskripsi": "Ekspresi baru tanpa mengubah identitas karakter.",
                 "rasio": "1:1", "foto_kedua": False},
    "outfit": {"label": "Ganti Busana (Outfit)",
               "deskripsi": "Ganti outfit, karakter tetap orang yang sama.",
               "rasio": "3:4", "foto_kedua": False},
    "latar": {"label": "Ganti Latar",
              "deskripsi": "Pindahkan karakter ke latar baru dengan cahaya alami.",
              "rasio": "3:4", "foto_kedua": False},
    "face_swap": {"label": "Face Swap",
                  "deskripsi": "Wajah karakter dipasang ke foto target; rambut, outfit, dan latar target dipertahankan.",
                  "rasio": "3:4", "foto_kedua": True,
                  "label_foto_kedua": "Foto target"},
    "background_swap": {"label": "Ganti Latar (Background Swap)",
                        "deskripsi": "Karakter dipindah ke latar dari foto kedua.",
                        "rasio": "3:4", "foto_kedua": True,
                        "label_foto_kedua": "Foto latar"},
    "outfit_swap": {"label": "Ganti Busana dari Foto (Outfit Swap)",
                    "deskripsi": "Outfit dari foto kedua dipakai karakter ini.",
                    "rasio": "3:4", "foto_kedua": True,
                    "label_foto_kedua": "Foto outfit"},
    "pose_swap": {"label": "Pose Frame Swap",
                  "deskripsi": "Pose dan sudut kamera mengikuti foto acuan kedua.",
                  "rasio": "3:4", "foto_kedua": True,
                  "label_foto_kedua": "Foto pose acuan"},
}

# Kategori Pembuat Karakter seperti video studio karakter: tiap kategori
# bisa dipilih dari popup, ditulis custom, digembok anti-acak, di-reset,
# dan diringkas sebelum generate. Pilihan divalidasi server.
KARAKTER_KATEGORI = {
    "gaya_visual": ("Gaya Visual", ["Fotorealistik Modern Kekinian", "Klasik Elegan", "Streetwear Urban", "Minimalis Bersih", "Vintage Retro", "Editorial Fashion", "Anime Realistis", "Sinematik Premium"]),
    "wajah": ("Wajah", ["Oval Lembut", "Tirus Elegan", "Bulat Imut", "Heart-Shape Manis", "Rahang Tegas Model", "Wajah Proporsional Alami"]),
    "dagu": ("Dagu", ["Dagu Lancip Halus", "Dagu Bulat Manis", "Dagu Belah (Cleft)", "Rahang Persegi Maskulin", "Dagu Tegas Berwibawa", "Dagu Kecil Imut"]),
    "hidung": ("Hidung", ["Mancung Ramping", "Hidung Kancing Imut", "Mancung Lurus Elegan", "Alami Lembut Khas Asia", "Mancung Tegas Klasik", "Mancung Ujung Naik", "Mungil Ramping Halus"]),
    "mata": ("Mata", ["Cokelat Tua Alami", "Hitam Pekat Berbinar", "Dark Hazel", "Cokelat Madu", "Mata Almond Elegan", "Mata Bulat Besar Imut", "Mata Sayu Menawan"]),
    "alis": ("Alis", ["Alis Alami Berserat", "Alis Lurus Lembut Korea", "Alis Melengkung Anggun", "Alis Tebal Tegas", "Alis Lebat Maskulin", "Alis Tipis Rapi"]),
    "bibir": ("Bibir", ["Bibir Tebal Berisi", "Bibir Tipis Elegan", "Cupid Bow Terdefinisi", "Bibir Natural Sehat", "Pout Imut Alami", "Bibir Merah Muda Alami"]),
    "senyum": ("Senyum", ["Senyum Tipis Manis", "Senyum Berlesung Pipi", "Tenang Berwibawa", "Tawa Lepas Ceria", "Senyum Gigi Rapi Manis", "Senyum Flirty Tipis", "Ekspresi Netral Percaya Diri"]),
    "tubuh": ("Bentuk Tubuh", ["Standar Proporsional", "Langsing Anggun", "Fit & Atletis Kencang", "Berisi Sehat", "Mungil Imut (Petite)", "Tinggi Model", "Chubby Manis"]),
    "rambut": ("Rambut", ["Rambut Terurai Panjang", "Rambut Pendek Rapi", "Bob Modern", "Ikal Bervolume", "Lurus Sleek", "Cepak Maskulin", "Undercut Rapi", "Sanggul Elegan"]),
    "hijab": ("Hijab", ["Tanpa Hijab", "Pashmina Silk", "Paris Segiempat", "Bergo Instan", "Syar'i Flowy", "Turban Modern Chic", "Voile Lembut", "Satin Putih Bersih"]),
    "brewok": ("Brewok", ["Tanpa Brewok", "Brewok Tipis Rapi", "Janggut Pendek", "Kumis Tipis", "Brewok Lebat Maskulin", "Stubble Natural"]),
    "busana": ("Busana", ["Blazer Modern", "Dress Midi Elegan", "Kemeja Putih Bersih", "Knit Sweater Lembut", "Kebaya Modern", "Setelan Kasual Chic", "Streetwear Hoodie", "Batik Premium", "Gaun Malam Elegan", "Jas Formal"]),
    "aksesoris": ("Aksesoris", ["Tanpa Aksesoris", "Anting Emas Kecil", "Kalung Tipis Elegan", "Kacamata Fashion", "Jam Tangan Mewah", "Tas Selempang Kecil", "Topi Kasual", "Syal Lembut"]),
    "latar": ("Latar", ["Kafe Outdoor Sore", "Kamar Estetik", "Trotoar Jalanan Kota", "Ruang Kerja / Kantor", "Balkon Apartemen", "Toko Buku", "Pantai Senja", "Lobi Hotel Mewah", "Rooftop Lounge", "Taman Hijau", "Studio Warna Solid", "Dalam Mobil"]),
    "pencahayaan": ("Pencahayaan", ["Cahaya Siang Lembut", "Sunset Golden Hour", "Direct On-Camera Flash", "Sinematik Rembrandt", "Studio Softbox Beauty", "Cahaya Neon Malam Kota", "Sinar Matahari Masuk Jendela", "Alami Seimbang"]),
    "kamera": ("Kamera", ["iPhone 15 Pro", "Samsung S24", "Sony A7IV 85mm", "Fujifilm Film", "Canon 5D DSLR", "Leica M6 Analog"]),
    "framing": ("Framing", ["Close-Up Wajah", "1/2 Badan", "3/4 Knee", "Full Body", "Selfie HP", "Potret Bahu ke Atas"]),
    "efek_sinematik": ("Efek Sinematik", ["Tanpa Efek", "Cinematic Haze", "Golden Lens Flare", "Depth of Field (Bokeh)", "Soft Pro-Mist Glow", "Subtle Film Grain", "f/1.4 Bokeh Lebat", "f/2.8 Semi-Bokeh"]),
}


def _ringkasan_kategori_karakter(opsi):
    """Validasi pilihan/custom/gembok kategori -> (ringkasan, terkunci).

    Pilihan di luar daftar hanya diterima lewat custom (teks bebas
    terbatas), jadi prompt tidak bisa disusupi kategori karangan.
    """
    opsi = opsi or {}
    pilihan = opsi.get("pilihan") if isinstance(opsi.get("pilihan"), dict) else {}
    custom = opsi.get("custom") if isinstance(opsi.get("custom"), dict) else {}
    terkunci_in = opsi.get("terkunci") if isinstance(opsi.get("terkunci"), list) else []
    bagian, terkunci = [], []
    for kunci, (label, daftar) in KARAKTER_KATEGORI.items():
        nilai_custom = " ".join(str(custom.get(kunci) or "").split())[:120]
        nilai = " ".join(str(pilihan.get(kunci) or "").split())[:120]
        if nilai_custom:
            nilai = nilai_custom
        elif nilai not in daftar:
            nilai = daftar[0]
        bagian.append(label + ": " + nilai)
        if kunci in terkunci_in:
            terkunci.append(label + ": " + nilai)
    return "; ".join(bagian), terkunci


def _harga_mulai_model(kunci):
    return katalog.harga_mulai(kunci)


def _katalog_karakter():
    model = [{"key": k, "nama": WEB_MODELS[k], "tier": katalog.tier(k),
              "harga": _harga_mulai_model(k),
              "aspek": katalog.metadata(k).get("aspek") or [],
              "varian": katalog.varian(k)}
             for k in KARAKTER_MODEL_KEYS if katalog.tersedia_model(k)]
    harga_mulai = min((m["harga"] for m in model), default=0)
    aksi = [dict({"key": k, "harga_mulai": harga_mulai}, **v)
            for k, v in KARAKTER_AKSI.items()]
    kategori = [{"key": k, "label": v[0], "opsi": v[1]}
                for k, v in KARAKTER_KATEGORI.items()]
    return {"aksi": aksi, "model": model, "kategori": kategori,
            "harga_mulai": harga_mulai,
            "catatan": "Estimasi per hasil mengikuti model, resolusi, dan "
                       "jumlah hasil. Harga final terlihat sebelum generate; "
                       "generate gagal kredit kembali otomatis."}


def _prompt_karakter(karakter, aksi, opsi):
    opsi = opsi or {}
    identitas = (karakter.get("prompt") or
                 fitur.prompt_identitas_karakter(karakter))
    pose = " ".join(str(opsi.get("pose") or "").split())[:200]
    ekspresi = " ".join(str(opsi.get("ekspresi") or "").split())[:200]
    outfit = " ".join(str(opsi.get("outfit") or "").split())[:300]
    latar = " ".join(str(opsi.get("latar") or "").split())[:300]
    tambahan = " ".join(str(opsi.get("prompt") or "").split())[:1000]
    punya_foto = bool(karakter.get("punya_foto"))
    acuan = ("Foto pertama adalah referensi identitas karakter: pertahankan "
             "wajah, bentuk wajah, warna kulit, rambut/hijab, dan ciri khas "
             "yang sama persis. " if punya_foto else "")
    ringkasan, terkunci = _ringkasan_kategori_karakter(opsi)
    instruksi = {
        "pembuat": ("Ciptakan satu karakter original baru sesuai kategori "
                    "berikut, satu orang saja, identitas konsisten."),
        "sheet": ("Buat character sheet profesional satu gambar berisi "
                  "tampak depan, samping, dan belakang, 4 ekspresi wajah, "
                  "detail outfit, dan palet warna karakter; latar studio "
                  "bersih, label rapi, karakter yang sama di semua panel."),
        "portrait": ("Buat potret utama karakter, 3/4 badan, menatap kamera, "
                     "pencahayaan studio lembut, detail tinggi."),
        "pose": f"Buat variasi pose: {pose or 'berdiri percaya diri, satu tangan di pinggang'}.",
        "ekspresi": f"Buat variasi ekspresi: {ekspresi or 'senyum hangat percaya diri'}, close-up wajah dan bahu.",
        "outfit": f"Ganti outfit karakter menjadi: {outfit or 'outfit kasual elegan modern'}. Wajah dan identitas tidak berubah.",
        "latar": f"Pindahkan karakter ke latar: {latar or 'kafe hangat cahaya sore'}. Sesuaikan cahaya dan bayangan secara alami.",
        "face_swap": ("Foto kedua adalah foto target. Pasang wajah karakter "
                      "dari foto pertama ke orang di foto target; pertahankan "
                      "rambut/hijab, outfit, pose, dan latar foto target, "
                      "hasil fotorealistik tanpa distorsi wajah."),
        "background_swap": ("Foto kedua adalah latar tujuan. Tempatkan "
                            "karakter dari foto pertama ke latar foto kedua "
                            "dengan skala, cahaya, dan bayangan alami."),
        "outfit_swap": ("Foto kedua adalah referensi outfit. Pakaikan outfit "
                        "itu ke karakter dari foto pertama; wajah dan "
                        "identitas karakter tidak berubah."),
        "pose_swap": ("Foto kedua adalah acuan pose dan sudut kamera. "
                      "Samakan pose karakter dari foto pertama dengan acuan "
                      "itu; wajah, outfit khas, dan identitas tetap sama."),
    }.get(aksi, "Buat hasil karakter yang konsisten.")
    bagian = [acuan + instruksi]
    if aksi == "pembuat" or opsi.get("pilihan") or opsi.get("custom"):
        bagian.append("Kategori karakter: " + ringkasan + ".")
    if terkunci:
        bagian.append("Gembok anti-acak, pertahankan persis tanpa diubah: "
                      + "; ".join(terkunci) + ".")
    if identitas:
        bagian.append("Identitas karakter: " + identitas)
    if pose and aksi not in ("pose", "pose_swap"):
        bagian.append("Pose: " + pose)
    if ekspresi and aksi != "ekspresi":
        bagian.append("Ekspresi: " + ekspresi)
    if outfit and aksi not in ("outfit", "outfit_swap"):
        bagian.append("Outfit: " + outfit)
    if latar and aksi not in ("latar", "background_swap"):
        bagian.append("Latar: " + latar)
    if tambahan:
        bagian.append(tambahan)
    bagian.append("Fotorealistik, detail tinggi, tidak ada orang lain, "
                  "tidak ada teks acak.")
    return " ".join(bagian)[:5000]


def _media_id_karakter(uid, karakter):
    """Media id supplier segar dari foto lokal karakter (anti kedaluwarsa)."""
    c = _web_db(db())
    berkas = fitur.bytes_referensi_karakter(c, uid, karakter["id"])
    if berkas:
        data, nama, _mime = berkas
        hasil = unggah_muller_info(data, nama)
        media_id = hasil.get("id")
        if media_id:
            fitur.simpan_media_id_karakter(c, uid, karakter["id"], media_id)
            return media_id
    return fitur.media_id_referensi_karakter(c, uid, karakter["id"])


def _generate_karakter(uid, data):
    data = data or {}
    c = _web_db(db())
    aksi = str(data.get("aksi") or "sheet")
    karakter = fitur.ambil_karakter(c, uid, data.get("character_id"))
    if not karakter and aksi != "pembuat":
        return 404, {"error": "Karakter tidak ditemukan. Simpan karakter dulu."}
    if not karakter:
        karakter = {"id": None, "nama": "Karakter Baru", "prompt": "",
                    "punya_foto": False}
    if aksi not in KARAKTER_AKSI:
        return 400, {"error": "Aksi Studio Karakter tidak dikenal."}
    model = str(data.get("model") or KARAKTER_MODEL_KEYS[0])
    if model not in KARAKTER_MODEL_KEYS:
        return 400, {"error": "Model gambar karakter tidak tersedia."}
    info_aksi = KARAKTER_AKSI[aksi]
    ekstra = data.get("images") or []
    if not isinstance(ekstra, list) or len(ekstra) > 2 or not all(
            _media_id_valid(x) for x in ekstra):
        return 400, {"error": "Foto kedua tidak valid."}
    if info_aksi["foto_kedua"] and not ekstra:
        return 400, {"error": info_aksi["label"] + " butuh " +
                              info_aksi.get("label_foto_kedua", "foto kedua") +
                              ". Upload dulu ya."}
    if info_aksi["foto_kedua"] and not karakter.get("punya_foto"):
        return 400, {"error": "Aksi swap butuh karakter berfoto. Upload foto "
                              "karakter dulu."}
    images = []
    if karakter.get("punya_foto"):
        if not MULLER_KEY:
            return 503, {"error": "Server generate belum tersambung. "
                                  "Kredit tidak dipotong."}
        try:
            media_id = _media_id_karakter(uid, karakter)
        except Exception:
            return 502, {"error": "Foto karakter gagal disiapkan. "
                                  "Kredit tidak dipotong, coba lagi."}
        if not media_id:
            return 502, {"error": "Foto karakter tidak terbaca. Upload ulang "
                                  "foto karakter."}
        images.append(media_id)
    for media_id in ekstra:
        if media_id not in images:
            images.append(media_id)
    prompt = _prompt_karakter(karakter, aksi, data)
    rasio = str(data.get("aspect_ratio") or info_aksi["rasio"])
    kode_http, hasil = web_generate(
        uid, model, prompt, rasio,
        str(data.get("idempotency_key") or "")[:80],
        {"mode": "default", "resolution": data.get("resolution"),
         "count": data.get("count") or 1, "images": images},
        source="web-character")
    if kode_http in (200, 202):
        order_ids = hasil.get("order_ids") or [hasil.get("order_id")]
        hasil = dict(hasil)
        if karakter.get("id"):
            fitur.tautkan_aset_karakter(
                c, uid, karakter["id"], [x for x in order_ids if x], aksi,
                info_aksi["label"] + " · " + karakter["nama"])
            hasil["karakter"] = fitur.ambil_karakter(c, uid, karakter["id"])
        hasil["aksi"] = aksi
    return kode_http, hasil


def _pakai_karakter(uid, data):
    data = data or {}
    c = _web_db(db())
    karakter = fitur.ambil_karakter(c, uid, data.get("character_id"))
    if not karakter:
        return 404, {"error": "Karakter tidak ditemukan."}
    tujuan = str(data.get("tujuan") or "gambar")
    if tujuan not in ("gambar", "video", "motion"):
        return 400, {"error": "Tujuan studio tidak dikenal."}
    media = None
    if karakter.get("punya_foto"):
        if not MULLER_KEY:
            return 503, {"error": "Server upload belum tersambung."}
        try:
            media_id = _media_id_karakter(uid, karakter)
        except Exception:
            return 502, {"error": "Foto karakter gagal disiapkan. Coba lagi."}
        if media_id:
            media = {"id": media_id, "nama": karakter["nama"] + " (karakter)",
                     "preview": karakter.get("cover_url") or
                                karakter.get("reference_url") or "",
                     "size": 0}
    identitas = karakter.get("prompt") or fitur.prompt_identitas_karakter(karakter)
    if tujuan == "gambar":
        model, mode = KARAKTER_MODEL_KEYS[0], "default"
        prompt = ("Buat gambar karakter yang sama persis dengan foto acuan. "
                  "Identitas: " + identitas +
                  ". Adegan: [tulis adegan, pose, outfit, dan latar di sini]")
    elif tujuan == "video":
        model = "m_omni" if "m_omni" in WEB_MODELS else "m_muse"
        mode = "ingredients" if media and model == "m_omni" else (
            "text" if model == "m_omni" else "default")
        prompt = ("Video karakter yang sama persis dengan foto acuan, wajah "
                  "konsisten. Identitas: " + identitas +
                  ". Gerakan/adegan: [tulis gerakan dan adegan di sini]")
    else:
        model, mode = "m_mc30std", "default"
        prompt = ("Gerakkan karakter dari foto acuan mengikuti video gerakan. "
                  "Identitas: " + identitas)
    return 200, {"ok": True, "karakter": karakter, "tujuan": tujuan,
                 "model": model, "mode": mode, "prompt": prompt[:5000],
                 "media": media}


def _identitas_web(uid):
    """Semua identitas login yang menempel ke uid kanonik yang sama."""
    return _web_db(db()).execute(
        "SELECT email,pw_hash,google_sub,nama FROM web_accounts "
        "WHERE uid=? ORDER BY last_login DESC,id DESC", (uid,)).fetchall()

def _email_web(uid):
    rows = _identitas_web(uid)
    # Utamakan email terverifikasi (Google/OTP), bukan baris pertama
    # yang kebetulan terbaca bila akun hasil gabungan punya >1 identitas.
    for email, pw_hash, google_sub, _nama in rows:
        if email and (str(pw_hash or "").startswith("!") or google_sub):
            return email
    return rows[0][0] if rows else None

def _nama_web(uid):
    for _email, _pw, _sub, nama in _identitas_web(uid):
        if nama:
            return nama
    return None

def _status_admin_web(uid):
    """Status admin untuk akun yang sedang login, tanpa membocorkan
    daftar ADMIN_EMAILS/ADMIN_IDS ke browser.

    Email admin hanya diakui dari identitas yang kepemilikannya terbukti
    (Google terverifikasi / OTP inbox; pw_hash sentinel "!..." atau
    google_sub terisi). Daftar password tanpa verifikasi email TIDAK
    boleh jadi admin hanya dengan memakai alamat email admin.
    Semua identitas pada uid yang sama diperiksa, bukan satu baris saja.
    """
    rows = _identitas_web(uid)
    identitas = []
    for email, pw_hash, google_sub, _nama in rows:
        email_norm = str(email or "").strip().lower()
        if not email_norm:
            continue
        terverifikasi = bool(str(pw_hash or "").startswith("!")
                             or google_sub)
        identitas.append({"email": email_norm,
                          "terverifikasi": terverifikasi,
                          "terdaftar_admin": email_norm in ADMIN_EMAILS})
    email_utama = _email_web(uid)
    terverifikasi = any(x["terverifikasi"] for x in identitas)
    cocok = [x for x in identitas
             if x["terdaftar_admin"] and x["terverifikasi"]]
    belum_verifikasi = [x for x in identitas
                        if x["terdaftar_admin"] and not x["terverifikasi"]]
    terkonfigurasi = bool(ADMIN_EMAILS or ADMIN_IDS)
    if uid in ADMIN_IDS:
        alasan, is_admin = "admin_id", True
    elif cocok:
        alasan, is_admin = "admin_email", True
        email_utama = cocok[0]["email"]
    elif belum_verifikasi:
        alasan, is_admin = "email_unverified", False
        email_utama = belum_verifikasi[0]["email"]
    elif not terkonfigurasi:
        alasan, is_admin = "not_configured", False
    elif not identitas:
        alasan, is_admin = "no_email", False
    else:
        alasan, is_admin = "email_not_listed", False
    return {"is_admin": is_admin,
            "configured": terkonfigurasi,
            "reason": alasan,
            "email": email_utama,
            "email_verified": terverifikasi}

def _is_admin_web(uid):
    return bool(_status_admin_web(uid)["is_admin"])
def _kode_referral_web(uid):
    """Kode referral publik tanpa uid negatif mentah.

    Akun web uid negatif tampil PMW<abs(uid)>, akun bot positif
    PM<uid>. Link lama ?ref=-2 / ?ref=123 tetap diterima klaim.
    """
    uid = int(uid)
    return f"PMW{abs(uid)}" if uid < 0 else f"PM{uid}"


def _link_referral_web(uid):
    return f"https://pinmedia.biz.id/?ref={_kode_referral_web(uid)}"


def _uid_dari_ref_web(ref):
    if isinstance(ref, bool) or ref is None:
        return None
    if isinstance(ref, int):
        return ref
    teks = str(ref).strip()
    cocok = _re.fullmatch(r"(?i)PM(W)?([0-9]{1,19})", teks)
    if cocok:
        nilai = int(cocok.group(2))
        return -nilai if cocok.group(1) else nilai
    if _re.fullmatch(r"-?[0-9]{1,19}", teks):
        return int(teks)
    return None


def _data_poin_web(uid):
    c = db()
    saldo_kredit = saldo(uid)
    saldo_poin_user = saldo_poin(uid)
    row = c.execute("SELECT pengajak FROM users WHERE id=?",
                    (uid,)).fetchone()
    total_bawaan = c.execute(
        "SELECT COUNT(*) FROM users WHERE pengajak=?", (uid,)).fetchone()[0]
    return {"saldo": saldo_kredit, "poin": saldo_poin_user,
            "cair_minimal": dompet.CAIR_MINIMAL,
            "qris_aktif": pembayaran.aktif(),
            "qris": pembayaran.status_publik(),
            "link_referral_web": _link_referral_web(uid),
            "total_bawaan": int(total_bawaan or 0),
            "pengajak_saya": bool(row and row[0]),
            "riwayat_poin": dompet.riwayat_poin(c, uid, 10),
            "pencairan": dompet.pencairan_user(c, uid, 5)}
def _klaim_referral_web(uid, ref, c=None, kini=None):
    """Hubungkan pengajak untuk akun web baru (maks. 7 hari sejak daftar).

    Satu pengajak seumur akun: klaim ulang tidak mengubah apa pun dan
    tetap sukses (idempotent). Akun bot tanpa web_accounts tidak bisa
    klaim lewat web. Aturan poin referral tidak diubah di sini.
    Return (kode_http, dict)."""
    ref_uid = _uid_dari_ref_web(ref)
    if ref_uid is None or ref_uid == 0:
        return 400, {"error": "Link referral tidak valid."}
    if not (-(2 ** 63) <= ref_uid <= 2 ** 63 - 1):
        return 400, {"error": "Link referral tidak valid."}
    try:
        uid = int(uid)
    except Exception:
        return 401, {"error": "Belum login."}
    kini = int(time.time()) if kini is None else int(kini)
    c = _web_db(db()) if c is None else c
    c.execute("BEGIN IMMEDIATE")
    try:
        uid = _uid_kanonik(c, uid)
        row = c.execute("SELECT pengajak FROM users WHERE id=?",
                        (uid,)).fetchone()
        if not row:
            c.execute("ROLLBACK")
            return 404, {"error": "Akun tidak ditemukan."}
        if row[0]:
            # Sudah punya pengajak: sukses tanpa ubah (dobel klik /
            # retry aman, termasuk bila akun kini sudah >7 hari).
            c.execute("COMMIT")
            return 200, {"ok": True, "pengajak_saya": True,
                         "sudah_terhubung": True,
                         "link_referral_web":
                             _link_referral_web(uid),
                         "pesan": "Akunmu sudah terhubung ke pengajak."}
        ref_uid = _uid_kanonik(c, ref_uid)
        if ref_uid == uid:
            c.execute("ROLLBACK")
            return 400, {"error": "Tidak bisa memakai link referral sendiri."}
        if not c.execute("SELECT 1 FROM users WHERE id=?",
                         (ref_uid,)).fetchone():
            c.execute("ROLLBACK")
            return 400, {"error": "Link referral tidak valid."}
        dibuat = c.execute(
            "SELECT MIN(created) FROM web_accounts WHERE uid=?",
            (uid,)).fetchone()[0]
        if dibuat is None:
            c.execute("ROLLBACK")
            return 403, {"error": "Referral web hanya untuk akun yang "
                                  "terdaftar di web."}
        if kini - int(dibuat) > 7 * 86400:
            c.execute("ROLLBACK")
            return 403, {"error": "Referral hanya bisa diklaim dalam "
                                  "7 hari pertama sejak daftar di web."}
        # Anti-siklus sederhana: ikuti rantai pengajak ref; bila
        # kembali ke uid (atau berputar), tolak.
        terlihat, simpul = set(), ref_uid
        for _ in range(100):
            if simpul == uid or simpul in terlihat:
                c.execute("ROLLBACK")
                return 400, {"error": "Link referral tidak valid."}
            terlihat.add(simpul)
            berikut = c.execute(
                "SELECT pengajak FROM users WHERE id=?",
                (simpul,)).fetchone()
            if not berikut or not berikut[0]:
                break
            simpul = _uid_kanonik(c, berikut[0])
        else:
            c.execute("ROLLBACK")
            return 400, {"error": "Link referral tidak valid."}
        cur = c.execute(
            "UPDATE users SET pengajak=? WHERE id=? "
            "AND (pengajak IS NULL OR pengajak=0)", (ref_uid, uid))
        if cur.rowcount != 1:
            c.execute("ROLLBACK")
            return 409, {"error": "Akunmu sudah terhubung ke pengajak."}
        c.execute("COMMIT")
        return 200, {"ok": True, "pengajak_saya": True,
                     "sudah_terhubung": False,
                     "link_referral_web":
                         _link_referral_web(uid),
                     "pesan": "Referral terhubung. Pengajakmu mendapat "
                              "poin 10% dari nilai top up kamu."}
    except Exception:
        try: c.execute("ROLLBACK")
        except Exception: pass
        raise
def _jadwalkan_sinkron_jira(ticket_id):
    """Sinkron Jira di latar belakang; tiket lokal tetap sumber utama."""
    if not jira_support.aktif():
        return False
    def _kerja():
        try:
            jira_support.sinkronkan_tiket(_web_db(db()), int(ticket_id))
        except Exception:
            # Kegagalan dicatat sebagai status tiket oleh modul bila
            # sempat mengklaim; jangan ganggu user/admin dengan log rahasia.
            pass
    threading.Thread(target=_kerja, daemon=True).start()
    return True
def _buat_tiket_support(uid, data):
    data = dict(data or {})
    referensi = str(data.get("referensi") or "").strip()
    if referensi:
        c = _web_db(db())
        milik_order = c.execute(
            "SELECT 1 FROM orders WHERE oid=? AND uid=?",
            (referensi, uid)).fetchone()
        milik_invoice = c.execute(
            "SELECT 1 FROM invoice_topup WHERE ref=? AND user=?",
            (referensi, uid)).fetchone()
        if not milik_order and not milik_invoice:
            return 400, {"error": "ID order/invoice tidak ditemukan "
                                  "di akunmu. Kosongkan bila tidak yakin."}
    kode_http, hasil = jira_support.buat_tiket(_web_db(db()), uid, data)
    if kode_http in (200, 201) and not hasil.get("duplikat"):
        _jadwalkan_sinkron_jira(hasil["tiket"]["id"])
    hasil = dict(hasil)
    hasil["support"] = jira_support.status_publik()
    return kode_http, hasil
def _data_admin_web(paksa_stok=False):
    r = dompet.ringkasan_admin(db())
    c = _web_db(db())
    pembayaran.migrasi(c)
    r["pencairan_menunggu"] = dompet.daftar_pencairan(db(), "menunggu", 20)
    r["harga_tertahan"] = katalog.daftar_tertahan()
    r["katalog_harga"] = katalog.info_harga()
    r["qris_aktif"] = pembayaran.aktif()
    r["qris"] = pembayaran.status_admin(c)
    r["otp_email_aktif"] = otp_email_aktif()
    r["otp_email_status"] = email_otp.status_publik()
    r["google_aktif"] = google_aktif()
    r["anti_temp_mail"] = True
    r["turnstile_aktif"] = turnstile_aktif()
    # Saldo/order per identitas: akun terbelah langsung terlihat
    # (uid baru saldo 0 vs uid lama saldo/order besar) untuk digabung.
    r["pengguna"] = [
        {"email": x[0], "nama": x[1], "uid": x[2], "created": x[3],
         "last_login": x[4], "via_google": bool(x[5]),
         "saldo": int(x[6] or 0), "poin": int(x[7] or 0),
         "orders": int(x[8] or 0), "karya": int(x[9] or 0),
         "verified": fitur.kreator_terverifikasi(c, x[2])}
        for x in c.execute(
            "SELECT a.email,a.nama,a.uid,a.created,a.last_login,a.google_sub,"
            "COALESCE(u.kredit,0),COALESCE(u.poin,0),"
            "(SELECT COUNT(*) FROM orders o WHERE o.uid=a.uid),"
            "(SELECT COUNT(*) FROM orders o WHERE o.uid=a.uid AND o.status='succeeded') "
            "FROM web_accounts a LEFT JOIN users u ON u.id=a.uid "
            "ORDER BY a.id DESC LIMIT 50").fetchall()]
    r["invoice_terbaru"] = fitur.daftar_invoice(c, batas=30, admin=True)
    r["laporan_menunggu"] = [
        {"id": x[0], "user": x[1], "oid": x[2], "comment_id": x[3],
         "alasan": x[4], "dibuat": x[5]}
        for x in c.execute(
            "SELECT id,uid,oid,comment_id,alasan,created FROM web_reports "
            "WHERE status='menunggu' ORDER BY id DESC LIMIT 30").fetchall()]
    r["pembelian_formula"] = fitur.daftar_pembelian_admin(c, 30)
    r["admin_config"] = {"configured": bool(ADMIN_EMAILS or ADMIN_IDS),
                         "email_count": len(ADMIN_EMAILS),
                         "id_count": len(ADMIN_IDS)}
    r["stok_supplier"] = _stok_supplier_admin(paksa=paksa_stok)
    r["downloader"] = fitur.status_downloader_admin()
    r["jira"] = jira_support.status_admin()
    r["tiket_support_ringkasan"] = jira_support.ringkasan(c)
    r["tiket_support"] = jira_support.daftar_tiket_admin(c, batas=50)
    r["storage"] = {
        "file": c.execute("SELECT COUNT(*) FROM stored_assets").fetchone()[0],
        "bytes": c.execute("SELECT COALESCE(SUM(size_bytes),0) FROM stored_assets").fetchone()[0],
        "posting": c.execute("SELECT COUNT(*) FROM web_posts WHERE status='published'").fetchone()[0],
        "api_key_aktif": c.execute("SELECT COUNT(*) FROM web_api_keys WHERE revoked=0").fetchone()[0]}
    return r


def _katalog_publik():
    hasil = []
    for k, v in sorted(MODELS.items(), key=lambda kv: (kv[1][1], kv[1][2])):
        if k.startswith("f_"):
            continue
        if k == "m_omni15":
            # Duplikat web m_omni: slug & varian sama persis (10/15
            # detik), durasi 15 detik tetap bisa dipilih di m_omni.
            # Kunci ini hanya dipakai menu bot.
            continue
        meta = katalog.metadata(k)
        varian = katalog.varian(k)
        harga_mulai = min((x["harga"] for x in varian if x["tersedia"]),
                          default=0)
        if not harga_mulai:
            # Semua varian mati di supplier: sembunyikan model dari
            # katalog publik, jangan tampilkan harga seed lama.
            continue
        hasil.append({
            "key": k, "nama": WEB_MODELS.get(k, katalog.nama_tampil(k)),
            "jenis": v[1],
            "kelompok": ("motion" if k.startswith("m_mc") or k == "m_wanmotion"
                         else "audio" if v[1] == "musik" else v[1]),
            "harga": harga_mulai, "durasi": v[3],
            "web": True, "tier": katalog.tier(k),
            "deskripsi": meta.get("deskripsi") or "",
            "aspek": meta.get("aspek") or [],
            "resolusi": meta.get("resolusi") or [],
            "resolusi_bawaan": meta.get("resolusi_bawaan"),
            "modes": meta.get("modes") or [],
            "status": meta.get("status") or "available",
            "varian": varian,
            "motion": k.startswith("m_mc") or k == "m_wanmotion",
            "harga_video_acuan": k in katalog.MODEL_HARGA_VIDEO_ACUAN,
            "per_detik": k in katalog.MODEL_PER_DETIK_VIDEO,
        })
    return hasil

from dashboard import WEB_PANEL  # tahap 4: sidebar semua menu + tema emas

LANDING = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="dark">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0' stop-color='%23e6c887'/%3E%3Cstop offset='1' stop-color='%23b98a3e'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='64' height='64' rx='16' fill='url(%23g)'/%3E%3Cpath d='M18 51V13h16.3a13.4 13.4 0 1 1 0 26.8H26V51z' fill='white'/%3E%3Cpath d='M26 21.3v10.2h8a5.1 5.1 0 0 0 0-10.2z' fill='%238a6428'/%3E%3C/svg%3E">
<meta name="theme-color" content="#100e0b">
<title>PIN MEDIA AI — Studio Video &amp; Gambar AI</title>
<meta name="description" content="Buat video, gambar, dan motion karakter AI dalam satu akun PIN MEDIA AI. Bayar pakai kredit, tanpa langganan wajib.">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<link rel="canonical" href="https://pinmedia.biz.id/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="PIN MEDIA AI">
<meta property="og:locale" content="id_ID">
<meta property="og:title" content="PIN MEDIA AI — Studio Video &amp; Gambar AI">
<meta property="og:description" content="Buat video, gambar, dan motion karakter AI dalam satu akun. Bayar pakai kredit, tanpa langganan wajib.">
<meta property="og:url" content="https://pinmedia.biz.id/">
<meta property="og:image" content="https://pinmedia.biz.id/og-image.svg">
<meta property="og:image:type" content="image/svg+xml">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="PIN MEDIA AI — Studio Video dan Gambar AI">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="PIN MEDIA AI — Studio Video &amp; Gambar AI">
<meta name="twitter:description" content="Buat video, gambar, dan motion karakter AI dalam satu akun. Bayar pakai kredit, tanpa langganan wajib.">
<meta name="twitter:image" content="https://pinmedia.biz.id/og-image.svg">
<script type="application/ld+json">
{"@context":"https://schema.org","@graph":[{"@type":"Organization","@id":"https://pinmedia.biz.id/#organization","name":"PIN MEDIA AI","url":"https://pinmedia.biz.id/","logo":"https://pinmedia.biz.id/og-image.svg","sameAs":["https://t.me/pinmediaai_bot"]},{"@type":"WebSite","@id":"https://pinmedia.biz.id/#website","name":"PIN MEDIA AI","url":"https://pinmedia.biz.id/","inLanguage":"id-ID","publisher":{"@id":"https://pinmedia.biz.id/#organization"}}]}
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
:root{--bg:#0c0a08;--panel:#16130e;--panel2:#201b13;--line:#2c2619;--ink:#f3ecdd;--muted:#a89e8a;--faint:#a89e8a;--gold:#c9a45c;--gold-deep:#c9a45c}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Plus Jakarta Sans",system-ui,sans-serif;line-height:1.6}
h1,h2,h3{font-family:Fraunces,Georgia,serif;line-height:1.12;margin:0}
p{margin:0}
a{color:var(--gold)}
.wrap{width:min(1024px,100% - 32px);margin-inline:auto}
/* Header seperti landing studio AI: logo, menu, Masuk / Mulai Gratis */
header{position:sticky;top:0;z-index:40;background:rgba(16,14,10,.86);backdrop-filter:blur(14px);border-bottom:1px solid rgba(216,179,106,.16)}
.nav{display:flex;align-items:center;gap:26px;padding:14px 0}
.brand{display:flex;align-items:center;gap:11px;font-weight:800;letter-spacing:.03em;color:var(--ink);text-decoration:none;flex:none}
.brand .mark{width:40px;height:40px;display:grid;place-items:center;border-radius:50%;border:1px solid var(--line);background:var(--panel2);color:var(--gold);font-family:Fraunces,Georgia,serif;font-size:13px}
.brand .ai{color:var(--gold)}
.brand small{display:block;font-size:.58rem;letter-spacing:.26em;color:var(--faint);font-weight:700}
.menu{display:flex;gap:4px;margin-inline:auto}
.menu a{color:var(--muted);text-decoration:none;font-weight:600;font-size:.96rem;padding:9px 14px;border-radius:999px}
.menu a:hover{color:var(--ink);background:rgba(230,200,135,.10)}
.nav-cta{display:flex;align-items:center;gap:10px;flex:none}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:11px 24px;border-radius:999px;font-weight:800;text-decoration:none;font-size:.97rem;border:1px solid transparent;cursor:pointer;font-family:inherit}
.btn-gold{background:linear-gradient(120deg,var(--gold),#d8b36a);color:#241a08;box-shadow:0 10px 30px rgba(230,200,135,.32)}
.btn-gold:hover{box-shadow:0 12px 40px rgba(230,200,135,.5)}
.btn-ghost{border-color:rgba(216,179,106,.45);color:var(--ink);background:transparent}
.btn-ghost:hover{background:rgba(230,200,135,.10)}
@media(max-width:820px){.menu{display:none}.nav{justify-content:space-between}}
@media(max-width:430px){.brand small{display:none}.btn{padding:10px 16px;min-height:42px;font-size:.9rem}}
/* Hero besar + prompt box contoh */
.hero{text-align:center;padding:76px 0 30px}
.eyebrow{display:inline-block;font-size:.72rem;font-weight:800;letter-spacing:.24em;color:var(--gold);border:1px solid var(--line);border-radius:999px;padding:8px 16px;background:rgba(230,200,135,.08)}
.hero h1{font-size:clamp(2.4rem,7vw,4.4rem);font-weight:700;max-width:15em;margin:26px auto 18px}
.hero h1 .accent{color:var(--gold);font-style:italic}
.hero .sub{color:var(--muted);font-size:clamp(1rem,2.6vw,1.18rem);max-width:38em;margin:0 auto}
.hero .sub b{color:#fff}
.promptbox{max-width:780px;margin:40px auto 0;text-align:left;background:linear-gradient(170deg,var(--panel2),var(--panel));border:1px solid rgba(216,179,106,.4);border-radius:22px;padding:18px;box-shadow:0 28px 70px rgba(0,0,0,.5)}
.promptbox label{font-size:.72rem;font-weight:800;letter-spacing:.22em;color:var(--gold)}
.promptbox textarea{width:100%;margin-top:10px;resize:vertical;min-height:74px;background:rgba(0,0,0,.28);border:1px solid rgba(216,179,106,.25);border-radius:14px;color:var(--ink);padding:14px 16px;font:inherit;font-size:1rem;line-height:1.55}
.promptbox textarea:focus{outline:2px solid rgba(230,200,135,.55);outline-offset:1px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.chip{border:1px solid rgba(255,255,255,.25);background:transparent;color:#e8e2d2;border-radius:999px;padding:6px 14px;font:inherit;font-size:13px;font-weight:700;cursor:pointer}
.chip:hover{color:var(--ink)}
.chip.aktif{background:#f3ecdd;color:#171310;border-color:transparent}
.prompt-row{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-top:16px}
.prompt-row .est{color:var(--faint);font-size:.9rem}
.prompt-row .est b{color:var(--gold)}
.prompt-row .btn{margin-left:auto;min-height:52px;padding:13px 30px;font-size:1rem}
.hero .note{margin-top:20px;color:var(--faint);font-size:.92rem}
.stats{display:flex;justify-content:center;flex-wrap:wrap;gap:14px 44px;margin-top:38px;color:var(--faint);font-size:.92rem}
.stats b{display:block;font-family:Fraunces,Georgia,serif;font-size:1.5rem;color:var(--gold);line-height:1.2}
section{padding:52px 0 8px;scroll-margin-top:84px}
.sec-head{text-align:center;max-width:42em;margin:0 auto 30px}
.sec-head .kicker{font-size:.72rem;font-weight:800;letter-spacing:.26em;color:var(--gold);margin-bottom:10px}
.sec-head h2{font-size:clamp(1.8rem,5vw,2.5rem)}
.sec-head p{color:var(--muted);margin-top:10px}
.grid{display:grid;gap:16px}
@media(min-width:760px){.grid{grid-template-columns:repeat(4,1fr)}.grid.c3{grid-template-columns:repeat(3,1fr)}}
@media(min-width:520px) and (max-width:759px){.grid{grid-template-columns:repeat(2,1fr)}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:20px}
.card h3{font-size:1.12rem;margin-bottom:8px}
.card p{color:var(--muted);font-size:.94rem}
.card .ic{font-size:1.7rem;margin-bottom:12px}
.big{font-family:Fraunces,Georgia,serif;font-size:2rem;color:var(--gold);line-height:1.15;margin-bottom:8px}
/* Katalog kartu model dengan badge brand */
.model-card{display:flex;flex-direction:column;background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:20px;transition:border-color .15s,transform .15s}
.model-card:hover{border-color:rgba(230,200,135,.55);transform:translateY(-2px)}
.model-top{display:flex;align-items:center;gap:12px;margin-bottom:14px}
.badge-brand{width:46px;height:46px;flex:none;display:grid;place-items:center;border-radius:14px;font-family:Fraunces,Georgia,serif;font-weight:700;font-size:1.05rem;color:#241a08;background:linear-gradient(145deg,#f0d9a8,var(--gold) 50%,var(--gold-deep));box-shadow:0 6px 18px rgba(230,200,135,.25)}
.badge-brand img{width:34px;height:34px;object-fit:contain;border-radius:9px;background:#fff;padding:3px;box-sizing:border-box}
.badge-brand.alt{background:linear-gradient(145deg,#3a2f1d,#241c11);color:var(--gold);border:1px solid rgba(216,179,106,.45);box-shadow:none}
.model-top .kat{margin-left:auto;font-size:.64rem;font-weight:800;letter-spacing:.14em;color:var(--gold);border:1px solid var(--line);border-radius:999px;padding:4px 10px;background:rgba(230,200,135,.08);white-space:nowrap}
.model-card h3{font-size:1.08rem;margin-bottom:6px}
.model-card .brand-name{font-size:.72rem;font-weight:800;letter-spacing:.18em;color:var(--faint);margin-bottom:8px}
.model-card p{color:var(--muted);font-size:.92rem;flex:1}
.model-note{margin-top:16px;padding-top:14px;border-top:1px solid rgba(216,179,106,.14);color:var(--faint);font-size:.85rem}
.model-note b{color:var(--gold)}
/* Cara mulai */
.steps{display:grid;gap:16px}
@media(min-width:760px){.steps{grid-template-columns:repeat(3,1fr)}}
.step-num{width:44px;height:44px;display:grid;place-items:center;border-radius:50%;border:1px solid rgba(216,179,106,.5);color:var(--gold);font-family:Fraunces,Georgia,serif;font-size:1.2rem;font-weight:700;margin-bottom:14px;background:rgba(230,200,135,.08)}
/* Paket kredit */
.pack{position:relative}
.pack.pop{border-color:rgba(230,200,135,.65);box-shadow:0 18px 44px rgba(230,200,135,.14)}
.pack .tag{position:absolute;top:-13px;left:50%;transform:translateX(-50%);background:linear-gradient(120deg,var(--gold),#d8b36a);color:#241a08;font-size:.68rem;font-weight:800;letter-spacing:.12em;padding:5px 14px;border-radius:999px;white-space:nowrap}
.pack .nominal{font-family:Fraunces,Georgia,serif;font-size:2.1rem;color:var(--gold);line-height:1.15}
.pack .dapat{color:var(--ink);font-weight:700;margin:6px 0 12px}
.pack ul{margin:0 0 20px;padding-left:18px;color:var(--muted);font-size:.92rem}
.pack .btn{width:100%}
/* FAQ */
.faq{max-width:780px;margin:0 auto;display:grid;gap:12px}
.faq details{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:18px 22px}
.faq summary{cursor:pointer;font-weight:700;font-size:1rem;list-style:none}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";float:right;color:var(--gold);font-size:1.25rem;line-height:1}
.faq details[open] summary::after{content:"–"}
.faq details p{color:var(--muted);margin-top:10px;font-size:.95rem}
footer{border-top:1px solid rgba(216,179,106,.14);margin-top:56px;padding:34px 0 44px;color:var(--faint);font-size:.92rem}
.foot{display:flex;flex-wrap:wrap;gap:18px 40px;align-items:flex-start;justify-content:space-between}
.foot nav{display:flex;flex-wrap:wrap;gap:8px 22px}
.foot nav a{color:var(--muted);text-decoration:none;font-weight:600}
.foot nav a:hover{color:var(--gold)}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.model-card{transition:none}}

/* Landing bersih clean seperti screenshot mobile: header ringkas,
   hero penuh beranimasi CSS, prompt box, Mulai Buat. */
header{position:sticky;top:0;z-index:50;background:var(--bg)}
.nav-clean{display:flex;align-items:center;gap:10px;padding:12px 0}.nav-desktop{display:none;align-items:center;gap:4px;margin-left:16px;font-size:.9rem;font-weight:600}.nav-desktop a{color:var(--muted);text-decoration:none;border-radius:999px;padding:8px 12px}.nav-desktop a:hover{color:var(--ink)}@media(min-width:1024px){.nav-desktop{display:flex}}
.nav-clean .brand{margin-right:auto}
.btn-studio{margin-left:auto;background:#f3ecdd;color:#171310;border-radius:12px;padding:10px 16px;font-size:.9rem;font-weight:700;text-decoration:none;white-space:nowrap}
.burger{width:44px;height:44px;flex:none;display:grid;place-items:center;border-radius:12px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
.burger span{display:block;width:20px;height:2px;background:currentColor;margin:2.5px 0;border-radius:2px}
/* Panel garis tiga di pojok kanan: drawer meluncur seperti studio AI,
   berisi menu lengkap. Tamu: jelajahi + akun. Masuk: workspace penuh. */
.nav-scrim{position:fixed;inset:0;z-index:88;background:rgba(5,4,3,.62);backdrop-filter:blur(3px);opacity:0;pointer-events:none;transition:opacity .25s}
.nav-scrim.buka{opacity:1;pointer-events:auto}
.nav-sheet{position:fixed;top:0;right:0;z-index:90;width:min(364px,90vw);height:100dvh;overflow-y:auto;
  background:linear-gradient(180deg,#1b1610,#100d09);border-left:1px solid rgba(216,179,106,.35);
  box-shadow:-28px 0 70px rgba(0,0,0,.55);padding:18px 20px 28px;box-sizing:border-box;
  transform:translateX(106%);transition:transform .3s cubic-bezier(.32,.72,.24,1)}
.nav-sheet.buka{transform:translateX(0)}
.nav-sheet .panel-head{display:flex;align-items:center;gap:12px;padding-bottom:16px;border-bottom:1px solid rgba(216,179,106,.22)}
.nav-sheet .panel-head .brand{margin-right:auto}
.nav-close{width:44px;height:44px;flex:none;border-radius:12px;border:1px solid rgba(245,239,228,.28);background:rgba(255,255,255,.04);color:#f5efe4;font-size:1.25rem;cursor:pointer}
.nav-sheet h5{font-family:monospace;font-size:.66rem;letter-spacing:.26em;color:#9a8b72;margin:20px 2px 6px}
.nav-sheet a{display:flex;align-items:center;gap:10px;padding:11px 10px;color:var(--ink);text-decoration:none;font-weight:700;border-radius:11px}
.nav-sheet a:hover{background:rgba(216,179,106,.12)}
.nav-sheet a .pm-badge{margin-left:auto;font-size:9px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:2px 7px;border-radius:99px;border:1px solid #c9a45c;color:#c9a45c;white-space:nowrap}
.nav-profil{display:flex;gap:12px;align-items:center;margin-top:18px;padding:14px;border:1px solid rgba(216,179,106,.3);border-radius:16px;background:rgba(216,179,106,.07)}
.nav-profil b{display:block}.nav-profil small{color:#cbbfa8;word-break:break-all}
body:not(.pm-masuk) .grup-masuk{display:none!important}
body.pm-masuk .grup-tamu{display:none!important}
.burger span{transition:transform .25s,opacity .25s}
.burger.buka span:nth-child(1){transform:translateY(7px) rotate(45deg)}
.burger.buka span:nth-child(2){opacity:0}
.burger.buka span:nth-child(3){transform:translateY(-7px) rotate(-45deg)}
@media(prefers-reduced-motion:reduce){.nav-sheet,.nav-scrim,.burger span{transition:none}}
/* Sudah masuk: Masuk/Daftar hilang, diganti Log out. Tamu sebaliknya. */
body.pm-masuk .auth-tamu{display:none!important}
body:not(.pm-masuk) .auth-masuk{display:none!important}
.nav-sheet button.auth-masuk{display:flex;width:100%;padding:11px 10px;color:#ffb4a2;background:transparent;border:0;border-radius:11px;font:inherit;font-weight:800;text-align:left;cursor:pointer}
.nav-sheet button.auth-masuk:hover{background:rgba(255,120,90,.12)}
.foot nav button.auth-masuk{padding:0;color:var(--muted);background:transparent;border:0;font:inherit;font-weight:600;cursor:pointer}
.foot nav button.auth-masuk:hover{color:var(--gold)}
.hero-clean{position:relative;isolation:isolate;overflow:hidden;text-align:center;
  min-height:calc(100svh - 68px);display:flex;flex-direction:column;justify-content:center;align-items:center;
  padding:48px 20px 64px;margin:0 calc(50% - 50vw)}
.hero-img{position:absolute;inset:0;z-index:-3;width:100%;height:100%;object-fit:cover;animation:heroZoom 28s ease-in-out infinite alternate}
.hero-overlay{position:absolute;inset:0;z-index:-2;background:linear-gradient(180deg,rgba(12,10,8,.52) 0%,rgba(12,10,8,.22) 36%,rgba(12,10,8,.86) 80%,var(--bg) 100%)}

.hero-glow{position:absolute;inset:0;z-index:-2;pointer-events:none;
  background:radial-gradient(58% 42% at 30% 22%,rgba(233,201,130,.34),transparent 70%),radial-gradient(46% 38% at 76% 68%,rgba(217,138,106,.2),transparent 70%);
  mix-blend-mode:screen;animation:heroGlow 15s ease-in-out infinite alternate}
.hero-particle{position:absolute;z-index:-1;border-radius:9999px;background:radial-gradient(circle,rgba(243,226,178,.9),rgba(243,226,178,0) 70%);animation:heroParticle linear infinite;pointer-events:none}
@keyframes heroZoom{from{transform:scale(1.04) translateX(0)}to{transform:scale(1.17) translateX(-2.2%)}}
@keyframes heroGlow{0%{transform:translate3d(-7%,-5%,0) scale(1);opacity:.45}50%{opacity:.8}100%{transform:translate3d(7%,6%,0) scale(1.14);opacity:.55}}
@keyframes heroParticle{0%{transform:translate3d(0,0,0);opacity:0}12%{opacity:.65}82%{opacity:.4}100%{transform:translate3d(3vw,-44vh,0);opacity:0}}
.hero-clean.jeda .hero-img,.hero-clean.jeda .hero-glow,.hero-clean.jeda .hero-particle{animation-play-state:paused}
.hero-kicker{font-size:11px;font-weight:700;letter-spacing:.28em;color:#e8dfc9;text-transform:uppercase}
.hero-clean h1{font-family:"Plus Jakarta Sans",system-ui,sans-serif;font-weight:800;
  font-size:clamp(2.55rem,9vw,3.75rem);line-height:1.06;max-width:11em;margin:20px auto 0;letter-spacing:-.02em}
.hero-clean h1 .accent{display:block;font-family:Fraunces,Georgia,serif;font-style:italic;font-weight:500;color:#e9d9ae}
.hero-clean .sub{color:#efe9da;font-size:15px;line-height:1.65;max-width:28em;margin:20px auto 0}
.hero-prompt{width:min(576px,100%);margin:36px auto 0;text-align:left;
  background:rgba(0,0,0,.45);border:1px solid rgba(255,255,255,.15);border-radius:26px;
  padding:10px;backdrop-filter:blur(12px)}
.hero-prompt .chips{margin:4px 0 0;justify-content:center;gap:6px}
.hero-prompt textarea{width:100%;resize:none;background:transparent;border:0;color:var(--ink);
  font:inherit;font-size:1.02rem;line-height:1.55;padding:4px 2px}
.hero-prompt textarea:focus{outline:none}
.hero-prompt textarea::placeholder{color:rgba(233,223,202,.55)}
.btn-mulai{display:flex;align-items:center;justify-content:center;width:100%;min-height:52px;margin-top:4px;
  border-radius:999px;background:#f5f1e6;color:#171310;font-weight:800;font-size:1rem;text-decoration:none}
.hero-unggul{margin-top:40px;display:grid;gap:12px;color:#e8e2d2;font-size:15px;list-style:none;padding:0}
.hero-pause{position:absolute;right:16px;bottom:16px;width:40px;height:40px;border-radius:50%;
  border:1px solid rgba(245,239,228,.35);background:rgba(12,10,8,.55);color:#f5efe4;cursor:pointer;font-size:.85rem}
@media(max-width:430px){.btn-studio{padding:10px 13px}.brand small{display:none}}
@media(prefers-reduced-motion:reduce){.hero-img,.hero-glow,.hero-particle{animation:none}}

/* Ikon mewah senada: garis tipis emas lembut di hitam hangat */
.pm-ic{width:19px;height:19px;flex:none;color:var(--gold);vertical-align:-4px}
.nav-sheet a .pm-ic,.nav-sheet button .pm-ic{width:20px;height:20px}
.chip .pm-ic{width:16px;height:16px;vertical-align:-3px;margin-right:5px}
.chip.aktif .pm-ic{color:#8a6d33}
.pm-ic.gelap{color:#221a08}
.hero-pause .pm-ic{width:16px;height:16px;color:#f3ecdd;vertical-align:middle}
/* Audit bug tampilan: hero/drawer 100vw tidak membuat scroll samping,
   drawer tertutup tidak mengintip, header HP tidak tumpang tindih. */
html,body{overflow-x:clip}
img,video{max-width:100%}
.nav-clean .brand{min-width:0}
.nav-clean .brand>span:last-child{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.btn-studio{flex:none}
.nav-sheet{visibility:hidden;transition:transform .3s cubic-bezier(.32,.72,.24,1),visibility 0s linear .3s}
.nav-sheet.buka{visibility:visible;transition:transform .3s cubic-bezier(.32,.72,.24,1)}
.nav-scrim{visibility:hidden;transition:opacity .25s,visibility 0s linear .25s}
.nav-scrim.buka{visibility:visible;transition:opacity .25s}
.grid>*,.steps>*,.foot>*{min-width:0}
.model-card h3,.model-card p,.card p{overflow-wrap:anywhere}
@media(max-width:430px){
 .nav-clean{gap:8px}
 .btn-studio{padding:9px 11px;font-size:.84rem}
 .burger{width:42px;height:42px}
 .hero-clean{padding-inline:16px}
 .hero-prompt{padding:8px}
}
@media(prefers-reduced-motion:reduce){.nav-sheet,.nav-scrim{transition:none}}

/* Sistem font & warna final: kecil bersih, hitam hangat/ivory/emas,
   kontras nyaman untuk landing, drawer, katalog, harga, dan FAQ. */
:root{--bg:#100e0b;--panel:#171410;--panel2:#1e1a15;--line:#403627;
 --ink:#f4eee1;--muted:#c6b99f;--faint:#c6b99f;--gold:#dab96f;
 --gold-deep:#b98f45;--gold-bright:#eed49c;--on-gold:#211806}
body{font-family:"Plus Jakarta Sans",Inter,system-ui,-apple-system,"Segoe UI",sans-serif;
 font-size:15px;line-height:1.6;letter-spacing:-.003em;
 text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased}
::selection{background:var(--gold);color:var(--on-gold)}
h1,h2,h3{font-family:"Plus Jakarta Sans",Inter,system-ui,sans-serif;
 font-weight:800;letter-spacing:-.025em}
.hero-clean h1{font-size:clamp(2.35rem,8vw,3.55rem);line-height:1.08}
.hero-clean h1 .accent{color:var(--gold-bright)}
.hero-clean .sub{color:#f0e8d7;font-size:15px;line-height:1.65}
.sec-head h2{font-size:clamp(1.65rem,4.5vw,2.25rem);line-height:1.18}
.card h3,.model-card h3{font-size:1rem;line-height:1.4;letter-spacing:-.01em}
.card p,.model-card p,.pack ul,.faq details p{color:var(--muted);
 font-size:.92rem;line-height:1.65}
.menu a,.nav-desktop a{color:var(--muted);font-size:.9rem;font-weight:650}
.menu a:hover,.nav-desktop a:hover{color:var(--ink);background:#1e1a15}
.btn{font-size:.92rem;font-weight:750;min-height:44px}
.btn-gold{background:linear-gradient(120deg,var(--gold-bright),var(--gold));
 color:var(--on-gold);box-shadow:0 8px 24px rgba(218,185,111,.22)}
.btn-ghost{border-color:var(--line);color:var(--ink);background:#171410}
.btn-studio{background:var(--ink);color:#211806;font-size:.9rem;font-weight:750}
.brand small,.eyebrow,.promptbox label,.sec-head .kicker,
.model-card .brand-name,.model-top .kat{color:var(--gold-bright);
 font-size:.6875rem;font-weight:750;letter-spacing:.16em}
.card,.model-card,.faq details{background:var(--panel);border-color:#2e2820}
.model-card:hover{border-color:rgba(218,185,111,.58)}
.promptbox{background:linear-gradient(170deg,#1e1a15,#14110d);border-color:var(--line)}
.promptbox textarea,.hero-prompt textarea{color:var(--ink);font-size:1rem;line-height:1.6}
.promptbox textarea::placeholder,.hero-prompt textarea::placeholder{color:#aa9d84;opacity:1}
.chip{min-height:40px;color:var(--ink);border-color:var(--line);
 background:rgba(23,20,16,.72);font-size:.875rem;font-weight:650}
.chip.aktif{background:var(--ink);color:#211806}
.btn-mulai{background:var(--ink);color:#211806;font-size:.95rem;font-weight:800}
.stats,.hero .note,.model-note,footer{color:var(--muted);font-size:.9rem}
.stats b,.big,.pack .nominal{font-family:"Plus Jakarta Sans",Inter,system-ui,sans-serif;
 color:var(--gold-bright);font-weight:800;letter-spacing:-.025em}
.nav-sheet{background:linear-gradient(180deg,#1d1913,#12100d);border-color:var(--line)}
.nav-sheet h5{font-family:inherit;color:var(--muted);font-size:.6875rem;
 font-weight:750;letter-spacing:.16em}
.nav-sheet a,.nav-sheet button.auth-masuk{font-size:.94rem;font-weight:650;min-height:44px}
.nav-sheet a:hover{background:#292219}
.nav-profil small{color:var(--muted)}
a:focus-visible,button:focus-visible,textarea:focus-visible,summary:focus-visible{
 outline:2px solid var(--gold-bright);outline-offset:2px}
@media(max-width:760px){
 body{font-size:14.5px}
 .btn,.chip{min-height:44px}
 .card p,.model-card p,.pack ul,.faq details p{font-size:.92rem}
}
@media(prefers-reduced-motion:reduce){
 *,*::before,*::after{animation-duration:.01ms!important;
 animation-iteration-count:1!important;scroll-behavior:auto!important;
 transition-duration:.01ms!important}
}
</style>
</head>
<body class="__PM_AUTH_CLASS__">
<script>if(location.hash.indexOf('#/')===0||location.hash==='#studio-web')document.body.classList.add('pm-app');</script>
<header>
  <div class="wrap nav-clean">
    <a class="brand" href="/">
      <span class="mark">PM</span>
      <span style="font-size:1.13rem;font-weight:800;letter-spacing:-.02em">PIN MEDIA</span>
    </a>
    <nav class="nav-desktop" aria-label="Navigasi landing">
      <a href="#cara-kerja">Cara kerja</a><a href="#katalog">Katalog</a><a href="#harga">Harga</a><a href="#poin-landing">Poin &amp; referral</a><a href="#faq">FAQ</a>
    </nav>
    <a class="btn-studio" href="#/dashboard">Buka Studio</a>
    <button class="burger" id="burgerBtn" type="button" aria-label="Buka menu" aria-expanded="false" aria-controls="navSheet">
      <span></span><span></span><span></span>
    </button>
  </div>
</header>
<div class="nav-scrim" id="navScrim" aria-hidden="true"></div>
<nav class="nav-sheet" id="navSheet" aria-label="Menu utama" aria-hidden="true">
    <div class="panel-head">
      <a class="brand" href="/">
        <span class="mark">PM</span>
        <span style="font-size:1.13rem;font-weight:800;letter-spacing:-.02em">PIN MEDIA</span>
      </a>
      <button class="nav-close" id="navClose" type="button" aria-label="Tutup menu">×</button>
    </div>
    <div class="grup-tamu">
      <h5>MENU</h5>
      <a href="#cara-kerja"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg> Cara kerja <span aria-hidden="true" style="margin-left:auto;color:var(--muted)">→</span></a>
      <a href="#katalog"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="4" y="9" width="16" height="11" rx="3"/><path d="M12 9V5"/><circle cx="12" cy="3.8" r="1.2"/><circle cx="9" cy="14" r="1" fill="currentColor" stroke="none"/><circle cx="15" cy="14" r="1" fill="currentColor" stroke="none"/><path d="M2.5 13v3M21.5 13v3"/></svg> Katalog model <span aria-hidden="true" style="margin-left:auto;color:var(--muted)">→</span></a>
      <a href="#harga"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.1" fill="currentColor" stroke="none"/></svg> Harga &amp; paket <span aria-hidden="true" style="margin-left:auto;color:var(--muted)">→</span></a>
      <a href="#poin-landing"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Poin &amp; referral <span aria-hidden="true" style="margin-left:auto;color:var(--muted)">→</span></a>
      <a href="#faq"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M9.5 9.2A2.6 2.6 0 1 1 12 12.4V14"/><circle cx="12" cy="17.2" r=".6" fill="currentColor" stroke="none"/></svg> FAQ <span aria-hidden="true" style="margin-left:auto;color:var(--muted)">→</span></a>
      <a href="#studio-web" data-open-auth="masuk" style="justify-content:center;background:var(--gold);color:#221a08;border-radius:12px;margin-top:14px"><svg class="pm-ic gelap" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/></svg> Masuk dashboard</a>
      <a class="auth-tamu" href="#studio-web" data-open-auth="masuk"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="8" cy="15" r="4.5"/><path d="m11.2 11.8 8.8-8.8M16 7l3 3M13.5 9.5 16 12"/></svg> Masuk</a>
      <a class="auth-tamu" href="#studio-web" data-open-auth="daftar"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/></svg> Daftar gratis</a>
    </div>
    <div class="grup-masuk">
      <a href="#/profil" data-panel-link style="text-decoration:none;color:inherit"><div class="nav-profil"><span class="pm-avatar" id="navAvatar">P</span><span><b id="navProfilNama">Kreator PIN MEDIA</b><small id="navProfilEmail"></small><small id="navSaldo" style="display:block;color:#e6c887;font-weight:800"></small></span></div></a>
      <h5>WORKSPACE</h5>
      <a href="#/dashboard" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg> Dashboard</a>
      <a href="#/studio-kreasi" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/></svg> Studio Kreasi</a>
      <a href="#/studio-karakter" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M3.5 20c.6-3.2 2.8-5 5.5-5 1.1 0 2.1.3 3 1"/><path d="m14.5 13.5 5-5 2 2-5 5-2.6.6z"/></svg> Studio Karakter</a>
      <a href="#/riwayat" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg> Riwayat</a>
      <a href="#/aset-saya" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg> Aset Saya</a>
      <a href="#/posting-karya" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg> Posting Karya</a>
      <a href="#/auto-post" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m17 3 3 3-3 3"/><path d="M20 6H8a4 4 0 0 0-4 4v1"/><path d="m7 21-3-3 3-3"/><path d="M4 18h12a4 4 0 0 0 4-4v-1"/></svg> Auto Post</a>
      <a href="#/ai-editing" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M8.2 7.6 20 19M8.2 16.4 20 5"/></svg> AI Editing</a>
      <a href="#/buat-prompt-ai" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg> Buat Prompt AI</a>
      <a href="#/video-faceless" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16v6c0 5-3.6 8.5-8 8.5S4 16 4 11z"/><circle cx="8.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><circle cx="15.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><path d="M9.5 15.5c.8.7 4.2.7 5 0"/></svg> Video Faceless</a>
      <a href="#/remake-video" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 3v5h-5"/></svg> Remake Video</a>
      <a href="#/motion-grafis" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 9c3-5 6 5 9 0s6 5 9 0"/><path d="M3 16c3-5 6 5 9 0s6 5 9 0"/></svg> Motion Grafis</a>
      <a href="#/prompt-tool" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 4a2 2 0 0 1 2-2h13v18H7a2 2 0 0 0-2 2z"/><path d="M5 20a2 2 0 0 1 2-2h13"/></svg> Prompt Tool <span class="pm-badge">Gratis</span></a>
      <a href="#/galeri-kreator" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg> Galeri Kreator</a>
      <h5>AKUN</h5>
      <a href="#/profil" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c1-4 4-6 7.5-6s6.5 2 7.5 6"/></svg> Profil Saya</a>
      <a href="#/kreator-afiliasi" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Kreator &amp; Afiliasi</a>
      <a href="#/top-up-langganan" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg> Top up &amp; Langganan</a>
      <a href="#/daftar-harga-model" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.1" fill="currentColor" stroke="none"/></svg> Daftar Harga Model</a>
      <a href="#/video-downloader" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 4v11"/><path d="m6.5 10.5 5.5 5.5 5.5-5.5"/><path d="M4 21h16"/></svg> Video Downloader</a>
      <a href="#/integrasi-kalodata" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 4h2l2.4 12.2A2 2 0 0 0 9.4 18h8.9a2 2 0 0 0 2-1.6L22 8H6"/><circle cx="10" cy="21" r="1"/><circle cx="18" cy="21" r="1"/></svg> Kalodata <span class="pm-badge">Coming Soon</span></a>
      <a href="#/developer-api" data-panel-link><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m8 6-5 6 5 6M16 6l5 6-5 6"/></svg> Developer API</a>
      <h5>HALAMAN UTAMA</h5>
      <a href="#beranda"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg> Beranda</a>
      <a href="#katalog"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="4" y="9" width="16" height="11" rx="3"/><path d="M12 9V5"/><circle cx="12" cy="3.8" r="1.2"/><circle cx="9" cy="14" r="1" fill="currentColor" stroke="none"/><circle cx="15" cy="14" r="1" fill="currentColor" stroke="none"/><path d="M2.5 13v3M21.5 13v3"/></svg> Model AI</a>
      <a href="#harga"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M7 15h4"/></svg> Harga</a>
      <button class="auth-masuk" type="button" data-logout><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 21H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/></svg> Log out</button>
    </div>
  </nav>

<div class="wrap">
  <main>
    <div class="hero-clean" id="beranda"><span id="heroClean" hidden></span>
      <img class="hero-img" src="/hero-cine.webp" alt="" aria-hidden="true">
      <div class="hero-glow" aria-hidden="true"></div>
      <span class="hero-particle" style="left:12%;bottom:16%;width:7px;height:7px;animation-duration:17s" aria-hidden="true"></span>
      <span class="hero-particle" style="left:26%;bottom:8%;width:5px;height:5px;animation-duration:21s;animation-delay:4s" aria-hidden="true"></span>
      <span class="hero-particle" style="left:44%;bottom:20%;width:6px;height:6px;animation-duration:19s;animation-delay:8s" aria-hidden="true"></span>
      <span class="hero-particle" style="left:61%;bottom:10%;width:4px;height:4px;animation-duration:23s;animation-delay:2s" aria-hidden="true"></span>
      <span class="hero-particle" style="left:74%;bottom:18%;width:6px;height:6px;animation-duration:18s;animation-delay:11s" aria-hidden="true"></span>
      <span class="hero-particle" style="left:86%;bottom:12%;width:5px;height:5px;animation-duration:22s;animation-delay:6s" aria-hidden="true"></span>
      <div class="hero-overlay" aria-hidden="true"></div>
      <p class="hero-kicker">STUDIO AI UNTUK KREATOR INDONESIA</p>
      <h1>Video, gambar &amp; musik AI,<span class="accent">dalam satu studio.</span></h1>
      <p class="sub">Pakai Kling, Veo, Omni Flash, Nano Banana, Lyria, dan puluhan model lain dari satu akun. Bayar pakai kredit, tanpa langganan wajib.</p>

      <div class="hero-prompt">
        <div class="chips" role="group" aria-label="Jenis konten">
          <button type="button" class="chip aktif" data-placeholder="Contoh: drone Jakarta golden hour"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/></svg> Video</button>
          <button type="button" class="chip" data-placeholder="Contoh: poster es kopi susu"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg> Gambar</button>
          <button type="button" class="chip" data-placeholder="Contoh: karakter menari"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M9 18V5l11-2v13"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/></svg> Motion</button>
          <button type="button" class="chip" data-placeholder="Contoh: jingle pop kopi pagi">Musik</button>
        </div>
        <textarea id="contohPrompt" rows="2" aria-label="Tulis prompt untuk dicoba di studio" placeholder="Contoh: drone Jakarta golden hour"></textarea>
        <a class="btn-mulai" id="mulaiBuat" href="#/studio-kreasi">Mulai Buat</a>
      </div>

      <ul class="hero-unggul">
        <li>Bayar pakai kredit · invoice manual terverifikasi</li>
        <li>Kredit untuk semua model</li>
        <li>Kredit kembali jika gagal karena sistem</li>
      </ul>
      <button class="hero-pause" id="heroPause" type="button" aria-label="Jeda animasi latar" aria-pressed="false"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M8 5v14M16 5v14"/></svg></button>
    </div>

    <section id="cara-kerja" aria-label="Cara kerja">
      <div class="sec-head">
        <h2>Mulai dalam tiga langkah</h2>
        <p>Baru pertama kali pakai studio AI? Tenang — alurnya dibuat sesederhana memesan kopi.</p>
      </div>
      <div class="steps">
        <article class="card"><div class="big">1</div><h3>Pilih model</h3><p>Tentukan mau bikin video, gambar, musik, atau motion, lalu pilih modelnya. Harga kredit tiap model terlihat jelas di Studio sebelum kamu generate.</p></article>
        <article class="card"><div class="big">2</div><h3>Tulis prompt</h3><p>Ceritakan hasil yang kamu mau dengan bahasa sehari-hari. Ada contoh prompt siap pakai kalau bingung mulai dari mana.</p></article>
        <article class="card"><div class="big">3</div><h3>Generate &amp; unduh</h3><p>Tekan satu tombol, tunggu render selesai, lalu unduh hasilnya. Hasil masuk Riwayat dan Aset Saya; generate tidak memberi poin.</p></article>
      </div>
    </section>

    <section id="katalog" aria-label="Katalog model AI">
      <div class="sec-head">
        <p class="kicker">MODEL AI</p>
        <h2>Satu akun, banyak model ternama</h2>
        <p>Harga setiap model terlihat di Studio sebelum kamu generate. 1 kredit = Rp1.</p>
      </div>
      <div class="grid" id="katalogModel"></div>
      <p style="text-align:center;color:var(--faint);margin-top:22px;font-size:.92rem">Model lain tersedia di dalam studio setelah masuk — video, gambar, musik, motion, galeri kreator, Developer API, dan alat bantu konten.</p>
    </section>

    <section id="harga" aria-label="Harga dan top up kredit">
      <div class="sec-head">
        <p class="kicker">HARGA</p>
        <h2>Bayar sesuai pemakaian</h2>
        <p>1 kredit = Rp1. Kredit bisa dipakai untuk semua model. Harga setiap model terlihat di Studio sebelum kamu generate.</p>
      </div>
      <div class="grid c3">
        <article class="card pack">
          <p class="nominal">Rp5.000</p>
          <p class="dapat">5.000 kredit</p>
          <ul><li>Kredit untuk semua model</li><li>Invoice manual terverifikasi</li><li>Pengajakmu dapat poin referral 10%</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Isi kredit</a>
        </article>
        <article class="card pack">
          <p class="nominal">Rp10.000</p>
          <p class="dapat">10.000 kredit</p>
          <ul><li>Kredit untuk semua model</li><li>Invoice manual terverifikasi</li><li>Pengajakmu dapat poin referral 10%</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Isi kredit</a>
        </article>
        <article class="card pack">
          <p class="nominal">Rp20.000</p>
          <p class="dapat">20.000 kredit</p>
          <ul><li>Kredit untuk semua model</li><li>Invoice manual terverifikasi</li><li>Pengajakmu dapat poin referral 10%</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Isi kredit</a>
        </article>
        <article class="card pack pop">
          <span class="tag">POPULER</span>
          <p class="nominal">Rp50.000</p>
          <p class="dapat">50.000 kredit</p>
          <ul><li>Kredit untuk semua model</li><li>Invoice manual terverifikasi</li><li>Pengajakmu dapat poin referral 10%</li></ul>
          <a class="btn btn-gold" href="#studio-web" data-open-auth="daftar">Isi kredit</a>
        </article>
        <article class="card pack">
          <p class="nominal">Rp100.000</p>
          <p class="dapat">100.000 kredit</p>
          <ul><li>Kredit untuk semua model</li><li>Invoice manual terverifikasi</li><li>Pengajakmu dapat poin referral 10%</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Isi kredit</a>
        </article>
        <article class="card pack">
          <p class="nominal">Rp200.000</p>
          <p class="dapat">200.000 kredit</p>
          <ul><li>Kredit untuk semua model</li><li>Invoice manual terverifikasi</li><li>Pengajakmu dapat poin referral 10%</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Isi kredit</a>
        </article>
        <article class="card pack">
          <p class="nominal">Rp500.000</p>
          <p class="dapat">500.000 kredit</p>
          <ul><li>Kredit untuk semua model</li><li>Invoice manual terverifikasi</li><li>Pengajakmu dapat poin referral 10%</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Isi kredit</a>
        </article>
      </div>
      <p style="text-align:center;color:var(--faint);margin-top:22px;font-size:.92rem">Buat invoice manual di studio, transfer, lalu kirim bukti ke admin untuk verifikasi. QRIS otomatis belum aktif. Tanpa langganan wajib. Keunggulan kami: poin referral 10% dari nilai top up teman, bisa ditukar kredit atau dicairkan.</p>
    </section>

    <section id="paket-bulanan" aria-label="Paket bulanan">
      <div class="sec-head">
        <p class="kicker">PAKET BULANAN</p>
        <h2>Lebih sering bikin? Ambil paket</h2>
        <p>Paket aktif 30 hari setelah invoice manual diverifikasi admin. Kredit paket masuk ke saldo yang sama dan storage naik sesuai paket.</p>
      </div>
      <div class="grid">
        <article class="card pack">
          <p class="nominal">Gratis</p>
          <p class="dapat">Basic</p>
          <ul><li>Kredit sesuai top up kamu</li><li>Riwayat &amp; Aset Saya</li><li>Akses semua model</li><li>Storage salinan hasil 1 GB</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Mulai gratis</a>
        </article>
        <article class="card pack">
          <p class="nominal">Rp75.000</p>
          <p class="dapat">Standar · 75.750 kredit/bulan</p>
          <ul><li>Termasuk bonus 750 kredit</li><li>Riwayat &amp; Aset Saya</li><li>Storage salinan hasil 5 GB</li><li>Akses semua model</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Ambil Standar</a>
        </article>
        <article class="card pack pop">
          <span class="tag">PALING DIPILIH</span>
          <p class="nominal">Rp299.000</p>
          <p class="dapat">Pro · 308.000 kredit/bulan</p>
          <ul><li>Termasuk bonus 9.000 kredit</li><li>Riwayat &amp; Aset Saya</li><li>Storage salinan hasil 20 GB</li><li>Akses semua model</li></ul>
          <a class="btn btn-gold" href="#studio-web" data-open-auth="daftar">Ambil Pro</a>
        </article>
        <article class="card pack">
          <p class="nominal">Rp500.000</p>
          <p class="dapat">Ultra · 530.000 kredit/bulan</p>
          <ul><li>Termasuk bonus 30.000 kredit</li><li>Riwayat &amp; Aset Saya</li><li>Storage salinan hasil 50 GB</li><li>Akses semua model</li></ul>
          <a class="btn btn-ghost" href="#studio-web" data-open-auth="daftar">Ambil Ultra</a>
        </article>
      </div>
      <p style="text-align:center;color:var(--faint);margin-top:22px;font-size:.92rem">Poin referral dan royalti marketplace tetap berlaku di semua paket — 1 poin = Rp1, cair mulai Rp50.000.</p>
    </section>

    <section id="poin-landing" aria-label="Poin dan referral">
      <div class="card" style="padding:28px">
        <div class="sec-head" style="text-align:left;margin:0 0 18px">
          <h2><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Kredit buat generate, poin buat cuan</h2>
          <p>Dua saldo dengan fungsi jelas: kredit khusus membayar generate, sedangkan poin hanya kamu kumpulkan dari referral (10% dari pembelian teman) dan royalti marketplace formula; generate tidak memberi poin. 1 poin = Rp1 — tukar jadi kredit 1:1 atau cairkan ke rupiah mulai Rp50.000.</p>
        </div>
        <a class="btn btn-gold" href="#/kreator-afiliasi" data-open-auth="daftar">Buka halaman poin →</a>
      </div>
    </section>

    <section id="faq" aria-label="Sering ditanyakan">
      <div class="sec-head">
        <h2>Sering ditanyakan</h2>
        <p>Jawaban singkat untuk pertanyaan yang paling sering masuk sebelum mulai berkarya.</p>
      </div>
      <div class="faq">
        <details>
          <summary>Apakah harus langganan?</summary>
          <p>Tidak. Kamu cukup isi kredit seperlunya dan memakainya untuk generate. Kredit dipakai sesuai kebutuhan generate kamu.</p>
        </details>
        <details>
          <summary>Berapa biaya satu kali generate?</summary>
          <p>Tergantung modelnya. Harga setiap model terlihat di Studio sebelum kamu generate, jadi tidak ada potongan kredit yang mengejutkan.</p>
        </details>
        <details>
          <summary>Kalau generate gagal, kredit saya bagaimana?</summary>
          <p>Kredit kembali utuh secara otomatis bila kegagalan berasal dari sistem. Kamu hanya membayar hasil yang berhasil dibuat.</p>
        </details>
        <details>
          <summary>Apa bedanya kredit dan poin?</summary>
          <p>Kredit khusus untuk generate. Poin hanya kamu dapat dari referral (10% nilai top up teman) dan royalti marketplace formula; generate tidak memberi poin; poin bisa ditukar ke kredit 1:1 atau dicairkan ke rupiah mulai Rp50.000.</p>
        </details>
        <details>
          <summary>Bisa dipakai di Telegram juga?</summary>
          <p>Bisa. Bot resmi <a href="https://t.me/pinmediaai_bot" target="_blank" rel="noopener">@pinmediaai_bot</a> memakai saldo yang sama dengan web. Sambungkan akunmu lewat menu Profil di bot.</p>
        </details>
        <details>
          <summary>Bagaimana cara top up?</summary>
          <p>Top up mulai Rp5.000 lewat invoice manual: buat invoice di studio, transfer, kirim bukti ke admin, lalu kredit aktif setelah verifikasi. QRIS otomatis belum aktif.</p>
        </details>
      </div>
    </section>

    <!--STUDIO-->
  </main>
</div>

<footer>
  <div class="wrap foot">
    <div>
      <p><b style="color:var(--ink)">PIN MEDIA <span style="color:var(--gold)">AI</span></b> · pinmedia.biz.id</p>
      <p style="margin-top:6px">Studio video &amp; gambar AI untuk kreator Indonesia.<br>Bot resmi: <a href="https://t.me/pinmediaai_bot" target="_blank" rel="noopener">@pinmediaai_bot</a></p>
    </div>
    <nav aria-label="Menu bawah">
      <a href="#katalog">Model AI</a>
      <a href="#cara-kerja">Cara kerja</a>
      <a href="#harga">Harga</a>
      <a href="#faq">FAQ</a>
      <a href="/syarat">Syarat &amp; Ketentuan</a>
      <a href="/privasi">Kebijakan Privasi</a>
      <a href="/refund">Refund</a>
      <a href="/kontak">Kontak</a>
      <a class="auth-tamu" href="#studio-web" data-open-auth="masuk">Masuk</a>
      <button class="auth-masuk" type="button" data-logout>Log out</button>
    </nav>
    <p>© 2026 PIN MEDIA AI</p>
  </div>
</footer>

<script>
(function(){
  // Prompt box contoh: chip mengganti contoh prompt.
  var ta=document.getElementById('contohPrompt');
  document.querySelectorAll('.chip[data-placeholder]').forEach(function(c){
    c.addEventListener('click',function(){
      document.querySelectorAll('.chip[data-placeholder]').forEach(function(x){x.classList.remove('aktif')});
      c.classList.add('aktif');ta.placeholder=c.dataset.placeholder;ta.focus();
    });
  });
  var burger=document.getElementById('burgerBtn'),sheet=document.getElementById('navSheet'),
      scrim=document.getElementById('navScrim'),tutupBtn=document.getElementById('navClose');
  function setPanel(buka){
    sheet.classList.toggle('buka',buka);scrim.classList.toggle('buka',buka);
    burger.classList.toggle('buka',buka);
    burger.setAttribute('aria-expanded',buka?'true':'false');
    burger.setAttribute('aria-label',buka?'Tutup menu':'Buka menu');
    sheet.setAttribute('aria-hidden',buka?'false':'true');
    document.body.style.overflow=buka?'hidden':'';
    if(buka&&tutupBtn)tutupBtn.focus({preventScroll:true});
  }
  if(burger&&sheet){
    burger.addEventListener('click',function(){setPanel(!sheet.classList.contains('buka'));});
    if(scrim)scrim.addEventListener('click',function(){setPanel(false);});
    if(tutupBtn)tutupBtn.addEventListener('click',function(){setPanel(false);burger.focus({preventScroll:true});});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'&&sheet.classList.contains('buka'))setPanel(false);});
    sheet.querySelectorAll('a,button[data-logout]').forEach(function(a){a.addEventListener('click',function(){
      setPanel(false);
      /* tautan panel: hash #/... membuka halaman aplikasi layar penuh */
    });});
  }
  var pause=document.getElementById('heroPause'),hero=document.getElementById('beranda');
  if(pause&&hero){pause.addEventListener('click',function(){
    var jeda=hero.classList.toggle('jeda');
    pause.innerHTML=jeda?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 4.5v15l13-7.5z"/></svg>':'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M8 5v14M16 5v14"/></svg>';
    pause.setAttribute('aria-pressed',jeda?'true':'false');
    pause.setAttribute('aria-label',jeda?'Putar animasi latar':'Jeda animasi latar');});}
  var mulai=document.getElementById('mulaiBuat');
  if(mulai&&ta){mulai.addEventListener('click',function(){
    try{sessionStorage.setItem('pm_prompt',ta.value||'');}catch(e){}});}
  // Katalog kartu model: harga per model tidak ditampilkan di landing,
  // harga terlihat di Studio sebelum generate (pola studio AI).
  var KURASI=[
    {brand:'KLING',icon:'klingai.com',mono:'K',nama:'Kling 4.0',kat:'VIDEO',desc:'Video premium paling sinematik untuk iklan dan film pendek.'},
    {brand:'KLING',icon:'klingai.com',mono:'K',nama:'Kling 3.0',kat:'VIDEO',desc:'Gerakan halus dan detail tajam untuk konten berkualitas tinggi.'},
    {brand:'OMNI FLASH',icon:'deepmind.google',mono:'O',nama:'Omni Flash',kat:'VIDEO',desc:'Video cepat dan hemat untuk konten harian media sosial.'},
    {brand:'SEEDANCE',icon:'bytedance.com',mono:'S',nama:'Seedance 2.5',kat:'VIDEO',desc:'Video ekspresif dengan konsistensi karakter yang kuat.'},
    {brand:'SEEDANCE',icon:'bytedance.com',mono:'S',nama:'Seedance 2.0 Mini',kat:'VIDEO',desc:'Video hemat dan cepat untuk konten harian yang tetap ekspresif.'},
    {brand:'VEO',icon:'deepmind.google',mono:'V',nama:'Veo 3.1 Lite',kat:'VIDEO',desc:'Video ringan dari Google untuk ide cepat yang tetap rapi.'},
    {brand:'GROK',icon:'grok.com',mono:'G',nama:'Grok Video',kat:'VIDEO',desc:'Video berani dan dinamis untuk konten yang mencuri perhatian.'},
    {brand:'MOTION CONTROL',icon:'klingai.com',mono:'M',nama:'MC Kling 3.0 Pro',kat:'MOTION',desc:'Gerakkan karakter mengikuti referensi, wajah tetap konsisten.'},
    {brand:'NANO BANANA',icon:'gemini.google.com',mono:'N',nama:'Nano Banana Pro Detail',kat:'GAMBAR',desc:'Gambar premium detail tinggi untuk poster dan thumbnail.'},
    {brand:'GPT IMAGE',icon:'openai.com',mono:'G',nama:'GPT Image',kat:'GAMBAR',desc:'Gambar akurat mengikuti instruksi, enak untuk desain dan feed.'},
    {brand:'SEEDREAM',icon:'bytedance.com',mono:'S',nama:'Seedream 5.5',kat:'GAMBAR',desc:'Gambar artistik dengan warna kaya untuk karya visual.'},
    {brand:'NANO BANANA',icon:'gemini.google.com',mono:'N',nama:'Gambar AI Ekonomis',kat:'GAMBAR',desc:'Pilihan paling hemat untuk mulai berkarya setiap hari.'},
    {brand:'MOTION',icon:'klingai.com',mono:'M',nama:'Motion Control',kat:'MOTION',desc:'Gerakkan foto karakter mengikuti video acuan.'},
    {brand:'WAN',icon:'aliyun.com',mono:'W',nama:'Wan Motion',kat:'MOTION',desc:'Motion karakter dari foto dan video referensi.'}
  ];
  document.getElementById('katalogModel').innerHTML=KURASI.map(function(m,i){
    return '<article class="model-card"><div class="model-top">'
      +'<span class="badge-brand'+(i%2?' alt':'')+'"><img alt="Ikon '+m.brand+'" loading="lazy" src="https://www.google.com/s2/favicons?domain='+m.icon+'&sz=128" data-mono="'+m.mono+'" onerror="this.replaceWith(document.createTextNode(this.dataset.mono))"></span>'
      +'<span class="kat">'+m.kat+'</span></div>'
      +'<p class="brand-name">'+m.brand+'</p><h3>'+m.nama+'</h3><p>'+m.desc+'</p>'
      +'<p class="model-note">Harga terlihat di <b>Studio</b> sebelum generate</p></article>';
  }).join('');
})();
</script>
</body>
</html>
"""
LANDING = LANDING.replace("<!--STUDIO-->", WEB_PANEL, 1)
# Tombol Google dirender server-side: langsung tampil di HTML bila
# GOOGLE_CLIENT_ID terisi, tanpa menunggu JS/fetch auth-config.
LANDING = (LANDING
           .replace("__PM_GOOGLE_DISPLAY__", "flex" if google_tampil() else "none")
           .replace("__PM_GOOGLE_OFF_DISPLAY__", "none" if google_tampil() else "block"))
if pembayaran.aktif():
    LANDING = (LANDING
               .replace("Buat invoice manual di studio, transfer, lalu kirim bukti ke admin untuk verifikasi. QRIS otomatis belum aktif.",
                        "Bayar QRIS otomatis mulai Rp10.000 di studio, kredit masuk sendiri setelah gateway mengonfirmasi. Invoice manual mulai Rp5.000 tetap tersedia.")
               .replace("Paket aktif 30 hari setelah invoice manual diverifikasi admin.",
                        "Paket aktif 30 hari setelah pembayaran QRIS terkonfirmasi otomatis atau invoice manual diverifikasi admin.")
               .replace("Invoice manual jelas; QRIS otomatis belum aktif.",
                        "QRIS otomatis aktif mulai Rp10.000; invoice manual mulai Rp5.000 tetap tersedia.")
               .replace("Paket bulanan aktif lewat invoice manual terverifikasi.",
                        "Paket bulanan aktif lewat QRIS otomatis atau invoice manual terverifikasi.")
               .replace("1 kredit = Rp1, tanpa langganan wajib. Invoice manual jelas: buat invoice, transfer, kirim bukti ke admin, kredit/paket aktif setelah verifikasi.",
                        "1 kredit = Rp1, tanpa langganan wajib. QRIS otomatis mulai Rp10.000; invoice manual mulai Rp5.000 tetap tersedia sebagai fallback.")
               .replace("Top up mulai Rp5.000 lewat invoice manual: buat invoice di studio, transfer, kirim bukti ke admin, lalu kredit aktif setelah verifikasi. QRIS otomatis belum aktif.",
                        "Top up QRIS otomatis mulai Rp10.000: buat invoice di studio, scan QRIS, kredit masuk sendiri setelah gateway mengonfirmasi. Nominal Rp5.000 dan fallback lain memakai invoice manual terverifikasi admin."))

# --- SEO: robots.txt, sitemap.xml, gambar Open Graph ---
SITE_URL = "https://pinmedia.biz.id"
ROBOTS_TXT = """User-agent: *
Allow: /
Disallow: /api/
Disallow: /auth/
Disallow: /webhook/
Disallow: /health
Disallow: /contoh-asli.json

Sitemap: https://pinmedia.biz.id/sitemap.xml
"""
SITEMAP_XML = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://pinmedia.biz.id/</loc>
    <lastmod>2026-12-17</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://pinmedia.biz.id/syarat</loc>
    <lastmod>2026-12-17</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.5</priority>
  </url>
  <url>
    <loc>https://pinmedia.biz.id/privasi</loc>
    <lastmod>2026-12-17</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.5</priority>
  </url>
  <url>
    <loc>https://pinmedia.biz.id/refund</loc>
    <lastmod>2026-12-17</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.5</priority>
  </url>
  <url>
    <loc>https://pinmedia.biz.id/kontak</loc>
    <lastmod>2026-12-17</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.6</priority>
  </url>
</urlset>
"""

# --- Halaman legal publik (siap merchant): HTML mandiri, tanpa JS ---
def _teks_qris_legal():
    if pembayaran.aktif():
        return ("QRIS otomatis aktif untuk nominal yang tersedia di studio; "
                "kredit masuk setelah pembayaran terkonfirmasi sistem. "
                "Top up manual tetap tersedia untuk nominal dan paket "
                "yang ditandai manual.")
    return ("QRIS otomatis belum aktif sampai gateway pembayaran selesai "
            "disiapkan dan diaktifkan. Untuk saat ini top up dilakukan "
            "manual: buat invoice di studio, transfer sesuai instruksi, "
            "lalu kirim bukti ke admin untuk diverifikasi sebelum kredit "
            "atau paket aktif.")

_HALAMAN_LEGAL = {
    "syarat": (
        "Syarat & Ketentuan",
        "Syarat penggunaan PIN MEDIA AI: kredit, poin referral, top up, "
        "konten terlarang, dan hak atas karya pengguna.",
        """
<h2>1. Layanan</h2>
<p>PIN MEDIA AI (pinmedia.biz.id) adalah studio pembuatan konten dengan
kecerdasan buatan, antara lain video, gambar, musik, dan motion karakter.
Saldo kredit dan poin yang sama dapat dipakai di web dan bot Telegram
resmi <a href="https://t.me/pinmediaai_bot" rel="noopener">@pinmediaai_bot</a>
setelah akun tersambung. Dengan membuat akun atau memakai layanan, kamu
menyetujui syarat ini, <a href="/privasi">Kebijakan Privasi</a>, dan
<a href="/refund">Kebijakan Refund</a>.</p>
<h2>2. Akun</h2>
<p>Kamu wajib memakai email aktif milikmu sendiri. Email sekali pakai
(temp mail) ditolak sistem. Jaga kerahasiaan password, kode OTP, dan kode
login bot; aktivitas dari akunmu adalah tanggung jawabmu. Satu orang
tidak boleh membuat banyak akun untuk menyalahgunakan referral, promo,
atau batas layanan. Kami dapat membatasi atau menutup akun yang
melanggar syarat ini atau hukum yang berlaku.</p>
<h2>3. Kredit dan harga generate</h2>
<p>1 kredit = Rp1. Harga kredit tiap model dan pilihan tampil di studio
sebelum kamu menekan tombol generate, dan kredit dipotong sesuai harga
yang tampil itu. Hasil AI bersifat probabilistik: kemiripan, gerakan,
teks, dan detail hasil tidak dijamin persis seperti prompt atau contoh.
Periksa hasil sebelum dipakai untuk keperluan komersial atau publik.</p>
<p>Bila generate gagal karena kesalahan sistem, kredit yang terpotong
untuk generate itu kembali otomatis. Kredit yang sudah terpakai untuk
generate yang berhasil tidak dapat di-refund tunai, kecuali terbukti ada
kesalahan sistem; rincian ada di <a href="/refund">Kebijakan Refund</a>.</p>
<h2>4. Top up dan pembayaran</h2>
<p>Top up manual tersedia mulai Rp5.000 dengan nominal yang tampil di
studio. __QRIS__ Jangan transfer ke rekening atau nomor di luar instruksi
invoice dan admin resmi. Kredit atau paket hanya aktif setelah
pembayaran terverifikasi; bukti transfer palsu atau pembayaran dari
sumber yang tidak sah dapat membuat saldo dibatalkan dan akun dibatasi.</p>
<h2>5. Poin dan referral</h2>
<p>1 poin = Rp1. Pengajak mendapat poin referral sebesar 10% dari nilai
top up pengguna yang ia ajak, setelah top up itu terverifikasi. Poin
juga diperoleh dari royalti marketplace formula sebesar 80% harga
formula yang terjual. Generate tidak memberi poin. Saldo poin lama
tetap berlaku. Poin dapat ditukar menjadi kredit 1:1 atau diajukan
untuk dicairkan ke rupiah mulai Rp50.000; pengajuan pencairan diperiksa
admin sebelum dibayar.</p>
<p>Link referral web hanya dapat diklaim oleh akun web baru dalam
7 hari pertama sejak daftar, satu pengajak untuk satu akun, dan tidak
dapat diganti setelah terhubung. Referral ke diri sendiri, akun ganda,
atau cara curang lain tidak berhak atas poin; poin dari transaksi yang
di-refund dapat ditarik kembali.</p>
<h2>6. Konten terlarang</h2>
<p>Dilarang memakai layanan untuk membuat, mengunggah, atau menyebarkan
konten yang: melanggar hukum; mengeksploitasi atau membahayakan anak;
pornografi atau konten intim seseorang tanpa persetujuan, termasuk
deepfake; penipuan, impersonasi, atau informasi menyesatkan yang
merugikan; kekerasan ekstrem atau terorisme; melanggar hak cipta, merek,
privasi, atau hak orang lain; spam, malware, atau upaya membobol dan
mengganggu sistem. Konten yang melanggar dapat dihapus dan akunnya
dibatasi tanpa pemberitahuan bila risikonya mendesak.</p>
<h2>7. Hak atas karya</h2>
<p>Kamu mempertahankan hak yang kamu miliki atas media dan teks yang
kamu unggah. Sepanjang diizinkan hukum dan hak pihak lain atas bahan
masukan, hasil generate adalah milikmu untuk dipakai, termasuk untuk
keperluan komersial, dan PIN MEDIA AI tidak mengklaim kepemilikan atas
hasil itu. Kamu memberi kami izin terbatas untuk menyimpan, memproses,
dan menampilkan masukan serta hasil hanya sejauh diperlukan menjalankan
layanan dan fitur yang kamu pilih, misalnya mempublikasikan karya ke
galeri. Kamu bertanggung jawab memastikan bahan masukan dan pemakaian
hasil tidak melanggar hak orang lain.</p>
<h2>8. Video Downloader</h2>
<p>Downloader TikTok dan Reels hanya untuk video publik yang
kamu miliki atau kamu punya izin/hak mengunduhnya, dan kamu wajib
menyetujui pernyataan hak sebelum proses. YouTube/Shorts sementara
tidak tersedia karena platform itu menolak alamat server kami; kami
tidak memakai cookies atau akun login untuk melewati pembatasan
tersebut. PIN MEDIA tidak menyediakan
cara melewati akun/konten privat, login, DRM, paywall, pembatasan
platform, atau menghapus watermark. Batas durasi, ukuran, kualitas, dan
jumlah unduhan yang tampil di fitur berlaku; hasil tersimpan di Riwayat
dan Aset Saya sesuai kuota storage. Kamu bertanggung jawab atas hak dan
pemakaian ulang konten yang kamu unduh.</p>
<h2>9. Ketersediaan dan perubahan</h2>
<p>Model, harga, fitur, dan batas pemakaian dapat berubah; harga yang
berlaku adalah yang tampil sebelum generate atau sebelum invoice dibuat.
Layanan dapat terganggu untuk pemeliharaan atau gangguan pihak ketiga.
Sejauh diizinkan hukum, tanggung jawab kami terbatas pada kredit atau
poin yang terbukti salah potong karena kesalahan sistem.</p>
<h2>10. Kontak dan hukum</h2>
<p>Pertanyaan dan keluhan disampaikan lewat <a href="/kontak">halaman
kontak</a>. Syarat ini tunduk pada hukum Republik Indonesia.</p>
"""),
    "privasi": (
        "Kebijakan Privasi",
        "Data yang dikumpulkan PIN MEDIA AI, tujuan pemakaian, email "
        "sekali pakai yang ditolak, dan cara meminta penghapusan data.",
        """
<h2>1. Data yang kami kumpulkan</h2>
<ul>
<li><b>Data akun:</b> alamat email, nama tampilan bila kamu isi, dan ID
akun internal. Password akun email disimpan sebagai hash, bukan teks
asli; kode OTP juga disimpan sebagai hash.</li>
<li><b>Media dan karya:</b> foto, video, audio, dan teks prompt yang
kamu unggah atau tulis, hasil generate, serta judul/caption bila kamu
mempublikasikan karya.</li>
<li><b>Data transaksi:</b> riwayat kredit dan poin, invoice, nominal,
status pembayaran, dan data yang kamu isi untuk invoice (misalnya nama,
email, atau nomor telepon bila diminta pada metode pembayaran tertentu).
Kami tidak meminta PIN, password perbankan, atau kode OTP bankmu.</li>
<li><b>Log teknis:</b> catatan aktivitas akun dan sistem, termasuk waktu
login, order generate, alamat IP atau hash IP untuk keamanan dan batas
permintaan, serta cookie sesi login.</li>
<li><b>Tiket support:</b> kategori, judul, isi laporan, halaman terkait,
referensi order/invoice yang kamu cantumkan, status penanganan, dan
waktu laporan dari menu Bantuan &amp; Tiket. Jangan menulis password,
kode OTP, PIN, atau API key di tiket.</li>
</ul>
<h2>2. Tujuan pemakaian</h2>
<p>Data dipakai untuk membuat dan mengamankan akun, menjalankan
generate, menyimpan karya dan saldo, memproses top up, poin, referral,
dan pencairan, mencegah penyalahgunaan, serta menjawab keluhan. Karya
yang kamu pilih untuk dipublikasikan ke galeri dapat dilihat pengguna
lain; karya yang tidak dipublikasikan tidak kami tampilkan ke publik.</p>
<h2>3. Email sekali pakai</h2>
<p>Alamat email sekali pakai (temp mail), termasuk subdomainnya,
ditolak saat pendaftaran dan permintaan OTP. Pakai email aktif milikmu
agar akun, saldo, dan pemulihan akses tetap aman.</p>
<h2>4. Pihak ketiga</h2>
<p>Agar layanan berjalan, data seperlunya diproses oleh penyedia
infrastruktur, pengiriman email, pembayaran, pemrosesan AI, dan—bila
diaktifkan admin—sistem tiket internal Jira (Atlassian) yang kami
gunakan. Tiket support yang disinkronkan ke Jira berisi laporan kendala,
ID akun internal, halaman, dan referensi terkait; alamat email akun
tidak ikut kecuali admin mengaktifkan pengiriman email untuk keperluan
penanganan. Media dan prompt yang kamu kirim untuk generate diteruskan ke
layanan pemrosesan AI untuk menghasilkan karya yang kamu minta. Kami
tidak menjual data pribadi pengguna.</p>
<h2>5. Keamanan dan penyimpanan</h2>
<p>Sesi web memakai cookie HttpOnly dan token sesi disimpan sebagai
hash. Data disimpan selama akun aktif dan selama diperlukan untuk
transaksi, keamanan, serta kewajiban hukum; catatan transaksi dapat
tetap disimpan setelah akun ditutup bila diwajibkan hukum atau untuk
menyelesaikan sengketa pembayaran.</p>
<h2>6. Hak kamu</h2>
<p>Kamu dapat meminta akses, koreksi, atau penghapusan data pribadi dan
penutupan akun lewat <a href="/kontak">halaman kontak</a>. Kami akan
memverifikasi kepemilikan akun sebelum memproses permintaan, dan
penghapusan dapat dibatasi untuk data yang wajib disimpan menurut
hukum.</p>
<h2>7. Email otomatis</h2>
<p>Email dari noreply@pinmedia.biz.id adalah pengiriman otomatis
(misalnya kode OTP) dan tidak menerima balasan. Untuk bantuan, pakai
WhatsApp resmi di <a href="/kontak">halaman kontak</a>.</p>
"""),
    "refund": (
        "Kebijakan Refund",
        "Kebijakan refund PIN MEDIA AI: generate gagal kredit kembali, "
        "kredit terpakai, top up manual, QRIS, dan pencairan poin.",
        """
<h2>1. Generate gagal</h2>
<p>Bila generate gagal karena kesalahan sistem, kredit yang terpotong
untuk generate tersebut kembali otomatis ke saldo akunmu. Kamu tidak
perlu mengajukan refund untuk kegagalan yang sudah tercatat gagal di
riwayat.</p>
<h2>2. Kredit yang sudah terpakai</h2>
<p>Kredit yang sudah terpakai untuk generate yang berhasil tidak dapat
di-refund tunai dan tidak dapat ditukar kembali menjadi uang, kecuali
terbukti ada kesalahan sistem, misalnya potongan ganda atau hasil tidak
pernah terkirim padahal status tercatat berhasil. Hasil yang kurang
sesuai selera, prompt yang salah ketik, atau pilihan model yang keliru
bukan kesalahan sistem.</p>
<h2>3. Saldo kredit belum terpakai</h2>
<p>Saldo kredit adalah saldo layanan (1 kredit = Rp1) dan pada dasarnya
tidak dicairkan menjadi uang tunai. Pengecualian hanya untuk kesalahan
sistem, kewajiban hukum, atau persetujuan tertulis admin setelah
verifikasi, misalnya pembayaran ganda yang terbukti.</p>
<h2>4. Top up manual dan QRIS</h2>
<p>__QRIS__ Bila kamu sudah transfer untuk invoice manual tetapi kredit
belum aktif, kirim bukti transfer, nominal, waktu transfer, dan email
akun ke admin lewat <a href="/kontak">halaman kontak</a> agar dapat
diverifikasi. Transfer ke rekening atau nomor di luar instruksi invoice
dan admin resmi berada di luar tanggung jawab kami. Pembayaran yang
terbukti ganda atau salah karena kesalahan sistem akan dikreditkan atau
dikembalikan sesuai hasil verifikasi.</p>
<h2>5. Poin dan pencairan</h2>
<p>Poin hanya berasal dari referral 10% nilai top up pengguna yang kamu
ajak dan royalti marketplace formula 80%, dalam bentuk poin
(1 poin = Rp1), bukan uang tunai yang langsung masuk. Generate tidak
memberi poin; saldo poin lama tetap berlaku.
Poin dapat ditukar menjadi kredit 1:1 atau diajukan untuk dicairkan
mulai Rp50.000. Pengajuan pencairan diperiksa admin; bila ditolak, poin
yang ditahan kembali ke saldo. Poin dari top up yang kemudian di-refund
dapat ditarik kembali, termasuk bila saldo poin menjadi minus.</p>
<h2>6. Cara mengajukan</h2>
<p>Hubungi WhatsApp resmi di <a href="/kontak">halaman kontak</a> dengan
email akun, waktu kejadian, nominal, dan bukti pendukung. Jangan pernah
mengirim password, kode OTP, atau PIN. Setiap pengajuan diperiksa dari
catatan sistem sebelum keputusan diambil.</p>
"""),
    "kontak": (
        "Kontak",
        "Kontak resmi PIN MEDIA AI lewat WhatsApp 0856-4030-0109 untuk "
        "bantuan akun, top up, refund, dan pencairan poin.",
        """
<h2>WhatsApp resmi</h2>
<p class="kontak-besar"><a href="https://wa.me/6285640300109"
rel="noopener">0856-4030-0109</a></p>
<p>Pakai nomor ini untuk bantuan akun, verifikasi top up manual,
keluhan generate, refund, pencairan poin, dan permintaan data pribadi.
Agar cepat diperiksa, sertakan email akunmu, waktu kejadian, dan bukti
pendukung yang relevan. Jangan pernah mengirim password, kode OTP, atau
PIN kepada siapa pun, termasuk yang mengaku admin.</p>
<h2>Tiket support di web</h2>
<p>Pengguna yang sudah login dapat melaporkan bug, kendala generate,
pembayaran, akun, atau poin lewat menu <b>Bantuan &amp; Tiket</b> di
studio dan melihat status tiketnya di sana. Untuk kendala mendesak atau
bila tidak bisa login, gunakan WhatsApp resmi di atas.</p>
<h2>Email otomatis</h2>
<p>noreply@pinmedia.biz.id hanya dipakai sistem untuk mengirim email
otomatis seperti kode OTP. Alamat itu bukan untuk balasan dan pesan ke
sana tidak dibaca admin; gunakan WhatsApp resmi di atas.</p>
<h2>Kanal resmi lain</h2>
<p>Situs: <a href="https://pinmedia.biz.id/">pinmedia.biz.id</a><br>
Bot Telegram: <a href="https://t.me/pinmediaai_bot"
rel="noopener">@pinmediaai_bot</a></p>
<h2>Halaman terkait</h2>
<p><a href="/syarat">Syarat &amp; Ketentuan</a> ·
<a href="/privasi">Kebijakan Privasi</a> ·
<a href="/refund">Kebijakan Refund</a></p>
"""),
}

def _halaman_legal(slug):
    data = _HALAMAN_LEGAL.get(slug)
    if not data:
        return None
    judul, deskripsi, isi = data
    isi = isi.replace("__QRIS__", _teks_qris_legal())
    return f"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#100e0b">
<title>{judul} — PIN MEDIA AI</title>
<meta name="description" content="{deskripsi}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="https://pinmedia.biz.id/{slug}">
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#100e0b;color:#f4eee1;
font-family:Inter,system-ui,-apple-system,"Segoe UI",sans-serif;
font-size:15px;line-height:1.7;letter-spacing:-.003em;
-webkit-font-smoothing:antialiased}}
::selection{{background:#dab96f;color:#211806}}
.wrap{{width:min(760px,100% - 32px);margin-inline:auto}}
header{{border-bottom:1px solid #2e2820;background:#12100d}}
.nav{{display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center;
padding:14px 0}}
.brand{{color:#f4eee1;text-decoration:none;font-weight:800;
letter-spacing:-.01em;margin-right:auto}}
.brand span{{color:#eed49c}}
.nav a{{color:#c6b99f;text-decoration:none;font-weight:650;font-size:.92rem;
min-height:40px;display:inline-flex;align-items:center}}
.nav a:hover{{color:#f4eee1}}
main{{padding:34px 0 8px}}
h1{{font-size:1.85rem;font-weight:800;letter-spacing:-.025em;
line-height:1.18;margin:0 0 6px}}
.tanggal{{color:#c6b99f;font-size:.88rem;margin:0 0 24px}}
h2{{font-size:1.05rem;font-weight:750;letter-spacing:-.01em;
margin:26px 0 6px;color:#eed49c}}
p,ul{{margin:0 0 12px;color:#e2d7c1}}
ul{{padding-left:20px}}
li{{margin-bottom:6px}}
a{{color:#eed49c;text-underline-offset:3px}}
a:focus-visible{{outline:2px solid #eed49c;outline-offset:2px}}
.kontak-besar{{font-size:1.55rem;font-weight:800;letter-spacing:-.02em;
margin:6px 0 12px}}
.kontak-besar a{{text-decoration:none}}
footer{{border-top:1px solid #2e2820;margin-top:40px;padding:22px 0 34px;
color:#c6b99f;font-size:.9rem}}
footer nav{{display:flex;flex-wrap:wrap;gap:8px 20px;margin-bottom:10px}}
footer a{{color:#c6b99f;text-decoration:none;font-weight:650}}
footer a:hover{{color:#f4eee1}}
@media(max-width:760px){{body{{font-size:14.5px}}h1{{font-size:1.65rem}}}}
</style>
</head>
<body>
<header><div class="wrap nav">
<a class="brand" href="/">PIN MEDIA <span>AI</span></a>
<a href="/syarat">Syarat</a><a href="/privasi">Privasi</a>
<a href="/refund">Refund</a><a href="/kontak">Kontak</a>
</div></header>
<main class="wrap">
<h1>{judul}</h1>
<p class="tanggal">Terakhir diperbarui: 17 Desember 2026 ·
pinmedia.biz.id</p>
{isi}
</main>
<footer><div class="wrap">
<nav aria-label="Halaman legal">
<a href="/syarat">Syarat &amp; Ketentuan</a>
<a href="/privasi">Kebijakan Privasi</a>
<a href="/refund">Refund</a><a href="/kontak">Kontak</a>
</nav>
<p>© 2026 PIN MEDIA AI · WhatsApp resmi
<a href="https://wa.me/6285640300109" rel="noopener">0856-4030-0109</a></p>
</div></footer>
</body>
</html>
"""
OG_IMAGE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="#e6c887"/><stop offset="1" stop-color="#b98a3e"/>
</linearGradient></defs>
<rect width="1200" height="630" fill="#100e0a"/>
<rect x="90" y="150" width="150" height="150" rx="36" fill="url(#g)"/>
<path d="M132 272V178h38.4a31.5 31.5 0 1 1 0 63H151v31z" fill="#fff"/>
<path d="M151 197.5v24h18.8a12 12 0 0 0 0-24z" fill="#8a6428"/>
<text x="285" y="245" font-family="Georgia,serif" font-size="82" font-weight="700" fill="#f7f1e5">PIN MEDIA <tspan fill="#e6c887">AI</tspan></text>
<text x="288" y="320" font-family="Arial,sans-serif" font-size="40" fill="#cbbfa8">Studio Video &amp; Gambar AI</text>
<text x="288" y="385" font-family="Arial,sans-serif" font-size="30" fill="#9a8b72">Video, gambar, musik &amp; motion karakter dalam satu akun</text>
<text x="90" y="540" font-family="Arial,sans-serif" font-size="28" letter-spacing="4" fill="#e6c887">PINMEDIA.BIZ.ID</text>
</svg>
"""

def _halaman_upload_link(token):
    token_aman = _re.sub(r"[^A-Za-z0-9_\-]", "", str(token or ""))[:200]
    return """<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Upload Media — PIN MEDIA AI</title><style>
body{margin:0;background:#14100c;color:#f5ead6;font-family:system-ui,sans-serif;
display:grid;place-items:center;min-height:100vh;padding:20px;box-sizing:border-box}
.kartu{max-width:440px;width:100%;background:#211a13;border:1px solid #8a6d3b;
border-radius:18px;padding:24px}h1{font-size:20px;margin:0 0 8px}
p{color:#cbbfa8;font-size:13px;line-height:1.5}input{width:100%;margin:14px 0}
button{width:100%;padding:12px;border:0;border-radius:12px;background:#d4af37;
color:#1c1508;font-weight:700;cursor:pointer}button:disabled{opacity:.5}
#hasil{white-space:pre-wrap;word-break:break-all;font-size:12px}
.upload-video{display:flex;align-items:center;gap:13px;border:1px solid #4a3a20;
background:linear-gradient(145deg,#1b150d,#100c07);border-radius:16px;
padding:12px 13px;margin-top:14px;overflow:hidden}.upload-video[hidden]{display:none}
.cincin{position:relative;width:64px;height:64px;flex:0 0 64px;display:grid;place-items:center}
.cincin::before{content:"";position:absolute;inset:0;border-radius:50%;
border:5px solid #3a3124;border-top-color:#dab96f;border-right-color:#eed49c;
animation:putar 1.15s linear infinite}.ikon{position:absolute;top:9px;width:25px;
height:25px;color:#eed49c;animation:naik 1.5s ease-in-out infinite}
.ikon svg{width:100%;height:100%;display:block}.persen{position:absolute;bottom:10px;
color:#eed49c;font-weight:900;font-size:.78rem;line-height:1;animation:none;transform:none}
.centang{position:absolute;inset:0;display:none;place-items:center;color:#eed49c;
font-size:2rem;font-weight:900}.upload-video.selesai .cincin::before{animation:none;border-color:#dab96f}
.upload-video.selesai .ikon,.upload-video.selesai .persen{display:none}
.upload-video.selesai .centang{display:grid;animation:centang .45s ease both}
.upload-video.gagal .cincin::before{animation:none;border-color:#8a4a3a;border-top-color:#d98a70}
.upload-video.gagal .ikon{animation:none;color:#d98a70}.info{min-width:0;flex:1}
.info b{display:block;color:#f4eee1;font-size:.88rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.info small{display:block;color:#cbbfa8;font-size:.76rem;line-height:1.45;margin-top:2px;overflow-wrap:anywhere}
.track{height:9px;background:#2a2114;border-radius:99px;overflow:hidden;margin-top:9px;position:relative}
.fill{height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#8a6d35,#dab96f,#f2dfae);
transition:width .25s ease;position:relative}.fill::after{content:"";position:absolute;inset:0;
background:linear-gradient(110deg,transparent 20%,rgba(255,255,255,.45) 50%,transparent 80%);
animation:kilau 1.6s linear infinite}@keyframes putar{to{transform:rotate(360deg)}}
@keyframes naik{0%,100%{transform:translateY(3px);opacity:.72}50%{transform:translateY(-3px);opacity:1}}
@keyframes centang{from{transform:scale(.45);opacity:0}70%{transform:scale(1.18)}to{transform:scale(1);opacity:1}}
@keyframes kilau{from{transform:translateX(-100%)}to{transform:translateX(100%)}}
@media(max-width:430px){.upload-video{gap:10px;padding:10px}.cincin{width:56px;height:56px;flex-basis:56px}
.ikon{top:7px;width:22px;height:22px}.persen{bottom:8px;font-size:.72rem}}
@media(prefers-reduced-motion:reduce){.cincin::before,.ikon,.fill,.fill::after,
.upload-video.selesai .centang{animation:none!important;transition:none!important}}
</style></head>
<body><main class="kartu"><h1>Upload Media PIN MEDIA</h1>
<p>Link ini sekali pakai dan kedaluwarsa otomatis. Pilih satu file
sesuai jenis yang diminta pembuat link.</p>
<input id="file" type="file"><button id="kirim">Upload Sekarang</button>
<div id="animasi"></div><p id="hasil"></p></main><script>
const token=__TOKEN__;
function ukuran(b){if(!b)return '';if(b<1024)return b+' B';
 if(b<1048576)return (b/1024).toFixed(1).replace('.',',')+' KB';
 return (b/1048576).toFixed(1).replace('.',',')+' MB'}
function fileVideo(f){return (f.type||'').indexOf('video/')===0||
 /[.](mp4|mov|webm|m4v)$/i.test(f.name||'')}
function mulaiAnimasi(f){
 const host=document.getElementById('animasi');
 if(!fileVideo(f)){host.innerHTML='';return null}
 host.innerHTML='<div class="upload-video" role="progressbar" '+
 'aria-label="Progres upload video" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">'+
 '<div class="cincin" aria-hidden="true"><span class="ikon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3"/><path d="m10 9.5 4 2.5-4 2.5z" fill="currentColor" stroke="none"/></svg></span>'+
 '<span class="persen">0%</span><span class="centang">✓</span></div>'+
 '<div class="info"><b>Mengunggah video</b><small></small>'+
 '<div class="track"><div class="fill"></div></div></div></div>';
 const box=host.firstElementChild,persen=box.querySelector('.persen'),
 fill=box.querySelector('.fill'),info=box.querySelector('small'),
 judul=box.querySelector('b');let terakhir=-1;
 const nama=f.name,besar=ukuran(f.size);
 function atur(n,teks){n=Math.max(0,Math.min(100,Math.round(n)));
  if(n<terakhir)n=terakhir;terakhir=n;persen.textContent=n+'%';
  fill.style.width=n+'%';box.setAttribute('aria-valuenow',String(n));
  info.textContent=nama+(besar?' · '+besar:'')+' · '+teks}
 atur(0,'menyiapkan upload…');
 return {atur,
  proses(){atur(100,'file terkirim, memproses di server PIN MEDIA…')},
  selesai(){box.classList.add('selesai');judul.textContent='Video berhasil diunggah';
   info.textContent=nama+(besar?' · '+besar:'')+' · siap dipakai';
   fill.style.width='100%';box.setAttribute('aria-valuenow','100')},
  gagal(pesan){box.classList.add('gagal');judul.textContent='Upload video gagal';
   info.textContent=pesan||'Coba upload lagi.'}};
}
document.getElementById('kirim').onclick=()=>{
 const f=document.getElementById('file').files[0];
 const hasil=document.getElementById('hasil');
 if(!f){hasil.textContent='Pilih file dulu.';return}
 const btn=document.getElementById('kirim');btn.disabled=true;
 hasil.textContent='Mengunggah...';
 const animasi=mulaiAnimasi(f),xhr=new XMLHttpRequest();
 xhr.open('PUT','/api/v1/upload/'+token,true);
 xhr.setRequestHeader('X-File-Name',encodeURIComponent(f.name));
 if(xhr.upload){xhr.upload.onprogress=e=>{
   if(e.lengthComputable&&animasi)
    animasi.atur(e.loaded/e.total*100,'mengunggah ke server PIN MEDIA…')};
  xhr.upload.onload=()=>{if(animasi)animasi.proses()}}
 xhr.onload=()=>{let d={};try{d=JSON.parse(xhr.responseText||'{}')}catch(e){}
  const ok=xhr.status>=200&&xhr.status<300;
  if(ok){if(animasi)animasi.selesai();
   hasil.textContent='Berhasil. media_id: '+d.media_id}
  else{if(animasi)animasi.gagal(d.error||('Server menjawab '+xhr.status));
   hasil.textContent='Gagal: '+(d.error||xhr.status)}
  btn.disabled=false};
 xhr.onerror=()=>{if(animasi)animasi.gagal('Koneksi upload terputus. Coba lagi.');
  hasil.textContent='Gagal: koneksi terputus';btn.disabled=false};
 xhr.onabort=()=>{if(animasi)animasi.gagal('Upload video dibatalkan.');
  hasil.textContent='Gagal: upload dibatalkan';btn.disabled=false};
 xhr.send(f);
};
</script></body></html>""".replace("__TOKEN__", json.dumps(token_aman))


MCP_TOOLS = [
    {"name": "list_models", "description": "Daftar model PIN MEDIA AI dan harga kredit.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "get_balance", "description": "Saldo kredit dan poin.",
     "inputSchema": {"type": "object", "properties": {}}},
    {"name": "generate", "description": "Mulai generate gambar/video/audio. "
     "video_start/audio_start memotong media referensi mulai detik itu.",
     "inputSchema": {"type": "object", "required": ["model", "prompt"],
      "properties": {
        "model": {"type": "string"}, "prompt": {"type": "string"},
        "mode": {"type": "string"}, "aspect_ratio": {"type": "string"},
        "duration": {"type": "integer"}, "resolution": {"type": "string"},
        "count": {"type": "integer", "minimum": 1, "maximum": 4},
        "images": {"type": "array", "items": {"type": "string"}},
        "video": {"type": "string"}, "audio": {"type": "string"},
        "video_start": {"type": "number", "minimum": 0, "maximum": 3600},
        "audio_start": {"type": "number", "minimum": 0, "maximum": 3600},
        "idempotency_key": {"type": "string"}}}},
    {"name": "get_order_status",
     "description": "Status, queue, progress, deadline, dan hasil order.",
     "inputSchema": {"type": "object", "required": ["order_id"],
      "properties": {"order_id": {"type": "string"}}}},
    {"name": "get_ledger",
     "description": "Ledger rinci kredit atau poin dengan cursor.",
     "inputSchema": {"type": "object", "properties": {
        "jenis": {"type": "string", "enum": ["kredit", "poin"]},
        "limit": {"type": "integer", "minimum": 1, "maximum": 200},
        "before_id": {"type": "integer"}}}},
    {"name": "create_upload_link",
     "description": "Buat link upload media sekali pakai 5-60 menit.",
     "inputSchema": {"type": "object", "properties": {
        "kind": {"type": "string", "enum": ["image", "video", "audio"]},
        "expires_minutes": {"type": "integer", "minimum": 5,
                            "maximum": 60}}}},
]


def _mcp_tangani(uid, payload):
    """MCP dasar JSON-RPC 2.0 (tools saja, tanpa SSE/sampling)."""
    if not isinstance(payload, dict):
        return 400, {"jsonrpc": "2.0", "id": None,
                     "error": {"code": -32600, "message": "Invalid Request"}}
    metode = str(payload.get("method") or "")
    id_req = payload.get("id")
    params = payload.get("params") or {}
    if metode.startswith("notifications/"):
        return 202, None
    def hasil(nilai):
        return 200, {"jsonrpc": "2.0", "id": id_req, "result": nilai}
    def galat(kode, pesan):
        return 200, {"jsonrpc": "2.0", "id": id_req,
                     "error": {"code": kode, "message": pesan}}
    if metode == "initialize":
        return hasil({
            "protocolVersion": str(params.get("protocolVersion")
                                   or "2025-03-26"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "PIN MEDIA AI", "version": "1.0.0"}})
    if metode == "ping":
        return hasil({})
    if metode == "tools/list":
        return hasil({"tools": MCP_TOOLS})
    if metode != "tools/call":
        return galat(-32601, "Method not found")
    nama = str(params.get("name") or "")
    args = params.get("arguments") or {}
    if not isinstance(args, dict):
        return galat(-32602, "arguments harus object")
    c = _web_db(db())
    if nama == "list_models":
        kode, data = 200, {"models": _katalog_publik()}
    elif nama == "get_balance":
        kode, data = 200, {"saldo_kredit": saldo(uid),
                           "poin": saldo_poin(uid)}
    elif nama == "generate":
        if not _rate_ok(f"developer-api:{uid}", 60, 3600):
            kode, data = 429, {"error": "Batas Developer API per jam tercapai."}
        else:
            kode, data = web_generate(
                uid, str(args.get("model") or ""), args.get("prompt"),
                str(args.get("aspect_ratio") or "9:16"),
                str(args.get("idempotency_key") or "")[:80], args,
                source="developer-mcp")
    elif nama == "get_order_status":
        data = _cek_order_web(uid, str(args.get("order_id") or ""))
        kode = 200 if data else 404
        data = data or {"error": "Order tidak ditemukan."}
    elif nama == "get_ledger":
        data = dompet.daftar_ledger(
            c, uid, args.get("jenis") or "kredit",
            args.get("limit") or 50, args.get("before_id"))
        kode = 200 if data else 400
        data = data or {"error": "jenis ledger harus kredit atau poin."}
    elif nama == "create_upload_link":
        kode, data = fitur.buat_upload_link(
            c, uid, args.get("kind") or "image",
            args.get("expires_minutes") or 15)
    else:
        return galat(-32602, "Tool tidak dikenal: " + nama[:80])
    return hasil({
        "content": [{"type": "text",
                     "text": json.dumps(data, ensure_ascii=False)}],
        "structuredContent": data,
        "isError": kode >= 400})


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 60  # anti slowloris: koneksi menggantung diputus
    def _send(self, code, body, ctype="text/html; charset=utf-8", extra=None):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; script-src 'self' 'unsafe-inline' https://challenges.cloudflare.com; "
                         "style-src 'self' 'unsafe-inline'; img-src 'self' https: data: blob:; "
                         "media-src 'self' https: blob:; connect-src 'self' https://challenges.cloudflare.com; "
                         "frame-src https://challenges.cloudflare.com; font-src 'self' data:; "
                         "object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        if self._https():
            self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        for k, v in (extra or {}).items():
            for nilai in (v if isinstance(v, (list, tuple)) else [v]):
                self.send_header(k, nilai)
        self.end_headers()
        if not getattr(self, "_head_only", False): self.wfile.write(b)
    def _json(self, code, obj, extra=None):
        extra = {"Cache-Control": "no-store", **(extra or {})}
        self._send(code, json.dumps(obj), "application/json", extra)
    def _ip(self):
        # CF-Connecting-IP hanya dipercaya bila bentuknya IP valid.
        # Catatan: header ini tetap bisa dipalsukan bila origin Altare
        # diakses langsung melewati Cloudflare (lihat laporan audit).
        import ipaddress as _ipa
        cf = (self.headers.get("CF-Connecting-IP") or "").strip()
        try:
            return str(_ipa.ip_address(cf)) if cf else self.client_address[0]
        except Exception:
            return self.client_address[0]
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
    def _https(self):
        proto = (self.headers.get("X-Forwarded-Proto") or "").split(",")[0].strip().lower()
        cf = self.headers.get("CF-Visitor") or ""
        host = (self.headers.get("Host") or "").split(":")[0].lower()
        return proto == "https" or '"scheme":"https"' in cf.replace(" ", "") or host in ("pinmedia.biz.id", "www.pinmedia.biz.id")
    def _cookie_sesi(self, token):
        aman = "; Secure" if self._https() else ""
        return f"pm_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={7*86400}" + aman
    def _api_key_uid(self):
        auth = self.headers.get("Authorization") or ""
        if not auth.lower().startswith("bearer "):
            return None
        c = _web_db(db())
        uid = fitur.uid_dari_api_key(c, auth[7:].strip(), ip=self._ip())
        return _uid_kanonik(c, uid) if uid else None
    def _send_file(self, info, unduh=False):
        path = info["path"]; ukuran = os.path.getsize(path)
        mulai, akhir = 0, ukuran - 1
        status = 200
        rentang = self.headers.get("Range") or ""
        if rentang.startswith("bytes="):
            try:
                a, b = rentang[6:].split("-", 1)
                mulai = int(a) if a else max(0, ukuran - int(b))
                akhir = int(b) if a and b else ukuran - 1
                akhir = min(akhir, ukuran - 1)
                if mulai < 0 or mulai > akhir:
                    raise ValueError
                status = 206
            except Exception:
                self._send(416, "Range tidak valid", "text/plain",
                           {"Content-Range": f"bytes */{ukuran}"}); return
        panjang = akhir - mulai + 1
        self.send_response(status)
        self.send_header("Content-Type", info["mime"])
        self.send_header("Content-Length", str(panjang))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'none'; sandbox")
        self.send_header("Cache-Control", "public, max-age=86400" if info.get("publik") else "private, max-age=3600")
        if status == 206:
            self.send_header("Content-Range", f"bytes {mulai}-{akhir}/{ukuran}")
        if unduh:
            self.send_header("Content-Disposition", f'attachment; filename="{info["filename"]}"')
        self.end_headers()
        if getattr(self, "_head_only", False):
            return
        with open(path, "rb") as f:
            f.seek(mulai); sisa = panjang
            while sisa:
                blok = f.read(min(1024 * 512, sisa))
                if not blok: break
                self.wfile.write(blok); sisa -= len(blok)
    def do_HEAD(self):
        self._head_only = True
        self.do_GET()
    def do_PUT(self):
        from urllib.parse import urlparse as _up_put, unquote as _unq_put
        jalur = _up_put(self.path).path
        if not jalur.startswith("/api/v1/upload/"):
            self._send(404, "Not found", "text/plain"); return
        token = _unq_put(jalur[len("/api/v1/upload/"):])
        if not _rate_ok(f"upload-link:{self._ip()}", 30, 3600):
            self._json(429, {"error": "Batas upload link per jam tercapai."}); return
        c = _web_db(db())
        info = fitur.info_upload_link(c, token)
        if not info:
            self._json(404, {"error": "Upload link tidak ditemukan."}); return
        if info["kedaluwarsa"] or info["status"] == "used":
            self._json(410, {"error": "Upload link sudah dipakai/kedaluwarsa."}); return
        batas = {"image": 20, "video": 100, "audio": 50}[info["kind"]] * 1024 * 1024
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except Exception:
            self._json(400, {"error": "Content-Length tidak valid."}); return
        if n <= 0 or n > batas:
            self._json(413, {"error": "File kosong/terlalu besar untuk jenis ini."}); return
        raw = self.rfile.read(n)
        if len(raw) != n:
            self._json(400, {"error": "Body tidak lengkap."}); return
        mime = fitur._sniff_media(raw[:32])
        awalan = {"image": "image/", "video": "video/",
                  "audio": "audio/"}[info["kind"]]
        if not mime or not mime.startswith(awalan):
            self._json(400, {"error": "Isi file tidak cocok dengan jenis link."}); return
        if not fitur.klaim_upload_link(c, token):
            self._json(409, {"error": "Upload link sedang/sudah dipakai."}); return
        nama = _unq_put(self.headers.get("X-File-Name") or "media")[:120]
        try:
            if not MULLER_KEY:
                raise RuntimeError("Layanan upload belum aktif.")
            hasil_up = unggah_muller_info(raw, nama)
            media_id = hasil_up.get("id")
            if not media_id:
                raise RuntimeError("Upload gagal: media_id kosong.")
            durasi_ref = (_durasi_video_bytes(raw)
                          if info["kind"] == "video" else None)
            _catat_media_upload(info["uid"], media_id, info["kind"],
                                durasi_ref)
            fitur.selesai_upload_link(c, token, media_id, nama)
            self._json(201, {"ok": True, "media_id": media_id,
                             "kind": info["kind"],
                             "duration_seconds": durasi_ref})
        except Exception as e:
            fitur.lepas_upload_link(c, token)
            self._json(502, {"error": katalog.teks_tampil(e)[:200] or "Upload gagal."})

    def do_GET(self):
        from urllib.parse import urlparse, parse_qs
        u = urlparse(self.path)
        if u.path == "/robots.txt":
            self._send(200, ROBOTS_TXT, "text/plain; charset=utf-8",
                       {"Cache-Control": "public, max-age=3600"})
        elif u.path == "/sitemap.xml":
            self._send(200, SITEMAP_XML, "application/xml; charset=utf-8",
                       {"Cache-Control": "public, max-age=3600"})
        elif u.path.rstrip("/") in ("/syarat", "/privasi", "/refund",
                                    "/kontak") and u.path != "/":
            if u.path.endswith("/"):
                self._redirect(u.path.rstrip("/"))
            else:
                self._send(200, _halaman_legal(u.path[1:]),
                           extra={"Cache-Control": "public, max-age=300"})
        elif u.path == "/hero-cine.webp":
            try:
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hero-cine.webp"), "rb") as _hf:
                    self._send(200, _hf.read(), "image/webp", {"Cache-Control": "public, max-age=86400"})
            except OSError:
                self._send(404, "Not found", "text/plain")
        elif u.path == "/og-image.svg":
            self._send(200, OG_IMAGE_SVG, "image/svg+xml; charset=utf-8",
                       {"Cache-Control": "public, max-age=86400"})
        elif u.path in ("/", "/index.html"):
                html = (LANDING.replace("380 kredit", f"{katalog.harga_termurah('video')} kredit")
                        .replace("Rp380", f"Rp{katalog.harga_termurah('video')}")
                        .replace("250 kredit", f"{katalog.harga_termurah('gambar')} kredit")
                        .replace('data-cost="380"', f'data-cost="{katalog.harga_termurah('video')}"')
                        .replace("from:'380'", f"from:'{katalog.harga_termurah('video')}'")
                        .replace("from:'250'", f"from:'{katalog.harga_termurah('gambar')}'")
                        .replace('value="380"', f'value="{katalog.harga_termurah('video')}"'))
                # Gerbang login server-side: sesi valid -> halaman lengkap
                # user langsung tampil; tamu hanya landing + login.
                try:
                    _masuk = _uid_dari_sesi(self._sesi_token()) is not None
                except Exception:
                    _masuk = False
                html = html.replace("__PM_AUTH_CLASS__",
                                    "pm-masuk" if _masuk else "pm-tamu")
                self._send(200, html, extra={"Cache-Control": "no-store"})
        elif u.path.startswith("/media/avatar/") or u.path.startswith("/media/cover/"):
            bagian = u.path.strip("/").split("/")
            try: uid_media = int(bagian[2])
            except Exception: uid_media = None
            info = fitur.info_avatar_cover(_web_db(db()), uid_media, bagian[1]) if uid_media is not None else None
            if not info: self._send(404, "Not found", "text/plain")
            else: self._send_file(info)
        elif u.path.startswith("/media/"):
            from urllib.parse import unquote as _unq
            oid_media = _unq(u.path[len("/media/"):])
            uid_media = _uid_dari_sesi(self._sesi_token())
            info = fitur.info_media(_web_db(db()), oid_media, uid_media,
                                    bool(uid_media and _is_admin_web(uid_media)))
            if not info: self._send(404, "Not found", "text/plain")
            else: self._send_file(info, unduh=(parse_qs(u.query).get("download") or [""])[0] == "1")
        elif u.path == "/api/v1/openapi.json":
            self._json(200, {"openapi": "3.1.0", "info": {"title": "PIN MEDIA AI Developer API", "version": "1.0.0"}, "servers": [{"url": "https://pinmedia.biz.id"}], "security": [{"bearerAuth": []}], "components": {"securitySchemes": {"bearerAuth": {"type": "http", "scheme": "bearer"}}}, "paths": {"/api/v1/models": {"get": {"summary": "Daftar model dan harga kredit"}}, "/api/v1/balance": {"get": {"summary": "Saldo kredit dan poin"}}, "/api/v1/generate": {"post": {"summary": "Mulai generate", "requestBody": {"required": True, "content": {"application/json": {"schema": {"type": "object", "required": ["model", "prompt"], "properties": {"model": {"type": "string"}, "prompt": {"type": "string"}, "mode": {"type": "string"}, "aspect_ratio": {"type": "string"}, "duration": {"type": "integer"}, "resolution": {"type": "string"}, "count": {"type": "integer", "minimum": 1, "maximum": 4}, "images": {"type": "array", "items": {"type": "string"}}, "video": {"type": "string"}, "audio": {"type": "string"}, "video_start": {"type": "number", "minimum": 0, "maximum": 3600, "description": "Potong video referensi mulai detik ini"}, "audio_start": {"type": "number", "minimum": 0, "maximum": 3600}, "idempotency_key": {"type": "string"}}}}}}}}, "/api/v1/status/{order_id}": {"get": {"summary": "Status, queue_ahead, progress, deadline, hasil order", "parameters": [{"name": "order_id", "in": "path", "required": True, "schema": {"type": "string"}}]}}, "/api/v1/ledger": {"get": {"summary": "Ledger kredit/poin (?jenis=kredit|poin&limit=&before_id=)"}}, "/api/v1/webhooks": {"get": {"summary": "Daftar webhook"}, "post": {"summary": "Buat webhook order.succeeded/order.failed; secret tampil sekali, verifikasi X-Pinmedia-Signature sha256=HMAC(timestamp.body)"}}, "/api/v1/webhooks/revoke": {"post": {"summary": "Cabut webhook {id}"}}, "/api/v1/webhooks/test": {"post": {"summary": "Kirim webhook.test {id}"}}, "/api/v1/upload-links": {"post": {"summary": "Buat upload link sekali pakai {kind,expires_minutes}; PUT file mentah ke upload_url"}}, "/mcp": {"post": {"summary": "MCP dasar JSON-RPC tools/list dan tools/call (Bearer API key yang sama)"}}}})
        elif u.path in ("/api/v1/models", "/api/v1/balance") or u.path.startswith("/api/v1/status"):
            uid_api = self._api_key_uid()
            if not uid_api:
                self._json(401, {"error": "API key tidak valid."})
            elif u.path == "/api/v1/models":
                self._json(200, {"models": _katalog_publik()})
            elif u.path == "/api/v1/balance":
                self._json(200, {"saldo_kredit": saldo(uid_api), "saldo_poin": saldo_poin(uid_api)})
            else:
                oid_api = u.path.rsplit("/", 1)[-1] if u.path.startswith("/api/v1/status/") else (parse_qs(u.query).get("id") or [""])[0]
                hasil = _cek_order_web(uid_api, oid_api)
                if not hasil: self._json(404, {"error": "Order tidak ditemukan."})
                else:
                    if hasil.get("url", "").startswith("/media/"):
                        hasil["url"] = "https://pinmedia.biz.id" + hasil["url"]
                    self._json(200, hasil)
        elif u.path == "/api/web/auth-config":
            self._json(200, {"google": google_tampil(), "google_aktif": google_aktif(), "otp_email": otp_email_aktif(), "otp_from": SMTP_FROM, "anti_temp_mail": True, "turnstile_site_key": TURNSTILE_SITE_KEY if turnstile_aktif() else ""}, {"Cache-Control": "no-store"})
        elif u.path == "/auth/google":
            if not google_aktif():
                self._send(503, "Login Google belum diaktifkan.", "text/plain"); return
            if not _rate_ok("google-start:" + self._ip(), 20, 600):
                self._send(429, "Terlalu banyak percobaan. Tunggu 10 menit.", "text/plain"); return
            from urllib.parse import urlencode
            state, nonce = _buat_state_google(
                _uid_dari_sesi(self._sesi_token()))
            aman = "; Secure" if self._https() else ""
            tujuan = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({
                "client_id": GOOGLE_CLIENT_ID, "redirect_uri": GOOGLE_REDIRECT_URI,
                "response_type": "code", "scope": "openid email profile",
                "state": state, "nonce": nonce, "prompt": "select_account"})
            self._redirect(tujuan, {"Set-Cookie": f"pm_oauth_state={state}; HttpOnly; SameSite=Lax; Path=/; Max-Age=600" + aman})
        elif u.path == "/auth/google/callback":
            from urllib.parse import quote
            qs = parse_qs(u.query)
            def gagal(pesan):
                self._redirect("/?pm_auth_error=" + quote(pesan) + "#studio-web",
                               {"Set-Cookie": "pm_oauth_state=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0",
                                "Cache-Control": "no-store"})
            if not google_aktif() or qs.get("error"):
                gagal("Login Google dibatalkan."); return
            if not _rate_ok("google-callback:" + self._ip(), 20, 600):
                gagal("Terlalu banyak percobaan. Tunggu 10 menit."); return
            state = (qs.get("state") or [""])[0]
            cookie_state = ""
            for bagian in (self.headers.get("Cookie") or "").split(";"):
                bagian = bagian.strip()
                if bagian.startswith("pm_oauth_state="): cookie_state = bagian[len("pm_oauth_state="):]
            nonce_hash, link_uid = (_pakai_state_google(state)
                                    if state and _hmac.compare_digest(state, cookie_state)
                                    else (None, None))
            if not nonce_hash:
                gagal("Sesi login Google kedaluwarsa. Coba lagi."); return
            code = (qs.get("code") or [""])[0]
            claims = _tukar_code_google(code) if code else None
            if not claims:
                gagal("Login Google gagal diverifikasi. Coba lagi."); return
            kode_http, hasil, token = masuk_google(claims, nonce_hash, link_uid)
            if not token:
                gagal(hasil.get("error") or "Login Google gagal."); return
            self._redirect("/?pm_auth=ok#studio-web",
                           {"Set-Cookie": [self._cookie_sesi(token),
                                           "pm_oauth_state=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0"],
                            "Cache-Control": "no-store"})
        elif u.path == "/contoh-asli.json": self._send(200, json.dumps(_contoh_baca()), "application/json")
        elif u.path == "/health": self._send(200, '{"status":"ok","service":"pinmedia-ai"}', "application/json")
        elif u.path.startswith("/upload/"):
            self._send(200, _halaman_upload_link(u.path[len("/upload/"):]),
                       "text/html; charset=utf-8")
        elif u.path in ("/api/web/ledger", "/api/web/webhooks"):
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."})
            elif u.path == "/api/web/webhooks":
                self._json(200, {"webhooks": fitur.daftar_webhook(_web_db(db()), uid)})
            else:
                qs = parse_qs(u.query)
                data = dompet.daftar_ledger(
                    _web_db(db()), uid, (qs.get("jenis") or ["kredit"])[0],
                    (qs.get("limit") or [50])[0],
                    (qs.get("before_id") or [None])[0])
                self._json(200 if data else 400,
                           data or {"error": "jenis ledger harus kredit atau poin."})
        elif u.path in ("/api/v1/ledger", "/api/v1/webhooks"):
            uid_api = self._api_key_uid()
            if not uid_api: self._json(401, {"error": "API key tidak valid."})
            elif u.path == "/api/v1/webhooks":
                self._json(200, {"webhooks": fitur.daftar_webhook(_web_db(db()), uid_api)})
            else:
                qs = parse_qs(u.query)
                data = dompet.daftar_ledger(
                    _web_db(db()), uid_api, (qs.get("jenis") or ["kredit"])[0],
                    (qs.get("limit") or [50])[0],
                    (qs.get("before_id") or [None])[0])
                self._json(200 if data else 400,
                           data or {"error": "jenis ledger harus kredit atau poin."})
        elif u.path == "/api/web/me":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."})
            else:
                c = _web_db(db())
                status_admin = _status_admin_web(uid)
                prof = fitur._profil_row(c, uid)
                karya = c.execute("SELECT COUNT(*) FROM orders WHERE uid=? AND status='succeeded'", (uid,)).fetchone()[0]
                try:
                    rk = c.execute("SELECT jumlah,ket,ts FROM trx WHERE user=? ORDER BY id DESC LIMIT 20", (uid,)).fetchall()
                except Exception:
                    rk = []
                paket = fitur.paket_aktif(c, uid)
                self._json(200, {"uid": uid, "email": status_admin["email"],
                                 "nama": _nama_web(uid),
                                 "bio": prof[0] if prof else None,
                                 "paket": paket["nama"], "paket_expires": paket["expires"],
                                 "avatar_url": ("/media/avatar/" + str(uid)) if prof and prof[4] else None,
                                 "cover_url": ("/media/cover/" + str(uid)) if prof and prof[5] else None,
                                 **fitur.statistik_profil(c, uid),
                                 "karya": karya,
                                 "storage": fitur.storage_usage(c, uid),
                                 "riwayat_kredit": [{"jumlah": r[0], "ket": r[1], "ts": r[2]} for r in rk],
                                 "saldo": saldo(uid), "poin": saldo_poin(uid),
                                 "telegram_terhubung": bool(uid and uid > 0 and TOKEN),
                                 "telegram_bot": "@pinmediaai_bot",
                                 "verified": fitur.kreator_terverifikasi(c, uid),
                                 "is_admin": status_admin["is_admin"],
                                 "admin_status": status_admin,
                                 "qris_aktif": pembayaran.aktif()})
        elif u.path == "/api/web/points":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."})
            else: self._json(200, _data_poin_web(uid))
        elif u.path == "/api/web/admin":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."})
            elif not _is_admin_web(uid): self._json(403, {"error": "Khusus admin."})
            else: self._json(200, _data_admin_web(
                paksa_stok=parse_qs(u.query).get("stok") == ["1"]))
        elif u.path == "/api/web/support-tickets":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."})
            else:
                self._json(200, {
                    "tiket": jira_support.daftar_tiket_user(
                        _web_db(db()), uid),
                    "kategori": jira_support.KATEGORI,
                    "support": jira_support.status_publik(),
                })
        elif u.path in ("/api/web/gallery", "/api/web/creator", "/api/web/comments", "/api/web/my-posts", "/api/web/my-purchases", "/api/web/invoices", "/api/web/api-keys", "/api/web/storage"):
            uid = _uid_dari_sesi(self._sesi_token())
            # Mode Guest: galeri/profil kreator/komentar publik boleh
            # dibaca tanpa login. Data pribadi tetap wajib sesi.
            if not uid and u.path not in ("/api/web/gallery", "/api/web/creator", "/api/web/comments"):
                self._json(401, {"error": "Belum login."}); return
            c = _web_db(db()); qs = parse_qs(u.query)
            if u.path == "/api/web/gallery":
                creator = (qs.get("creator") or [None])[0]
                mengikuti = (qs.get("mengikuti") or [""])[0] == "1"
                if mengikuti and not uid:
                    self._json(200, {"karya": [], "perlu_login": True}); return
                self._json(200, {"karya": fitur.galeri(c, uid, q=(qs.get("q") or [""])[0], jenis=(qs.get("jenis") or ["semua"])[0], urut=(qs.get("urut") or ["baru"])[0], creator_uid=int(creator) if creator and str(creator).lstrip("-").isdigit() else None, mengikuti_saja=mengikuti, akses=(qs.get("akses") or ["semua"])[0], kategori=(qs.get("kategori") or ["semua"])[0])})
            elif u.path == "/api/web/creator":
                try: creator_uid = int((qs.get("uid") or [""])[0])
                except Exception: self._json(400, {"error": "uid kreator wajib angka."}); return
                self._json(200, fitur.profil_kreator(c, uid, creator_uid))
            elif u.path == "/api/web/comments":
                self._json(200, {"komentar": fitur.daftar_komentar(c, (qs.get("oid") or [""])[0])})
            elif u.path == "/api/web/my-posts":
                self._json(200, {"posting": fitur.daftar_posting_saya(c, uid)})
            elif u.path == "/api/web/my-purchases":
                self._json(200, {"pembelian": fitur.daftar_pembelian_saya(c, uid)})
            elif u.path == "/api/web/invoices":
                self._json(200, {"invoice": fitur.daftar_invoice(c, uid), "paket": fitur.PAKET, "nominal": fitur.NOMINAL_MANUAL, "nominal_qris": pembayaran.NOMINAL_PILIHAN_QRIS, "qris_aktif": pembayaran.aktif(), "qris": pembayaran.status_publik(), "email": _email_web(uid), "nama": _nama_web(uid), "telepon": fitur.telepon_tersimpan(c, uid)})
            elif u.path == "/api/web/api-keys":
                self._json(200, {"api_keys": fitur.daftar_api_key(c, uid)})
            else:
                fitur.jadwalkan_backfill(lambda: _web_db(db()), uid)
                self._json(200, fitur.storage_usage(c, uid))
        elif u.path.startswith("/api/web/invoices/"):
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            bagian = u.path.strip("/").split("/")
            ref = bagian[3] if len(bagian) >= 4 else ""
            admin = _is_admin_web(uid)
            inv = fitur.invoice_milik(_web_db(db()), ref, uid, admin=admin)
            if not inv:
                self._json(404, {"error": "Invoice tidak ditemukan."}); return
            if len(bagian) == 5 and bagian[4] == "qr.svg":
                if not inv.get("qr_string") or inv["status"] not in pembayaran.STATUS_AKTIF_INVOICE:
                    self._json(404, {"error": "QR invoice tidak tersedia."}); return
                try:
                    svg = pembayaran.qr_svg(inv["qr_string"])
                except Exception:
                    self._json(503, {"error": "Renderer QR belum tersedia di server."}); return
                self._send(200, svg, "image/svg+xml",
                           {"Cache-Control": "private, no-store"}); return
            if len(bagian) == 4:
                self._json(200, {"invoice": fitur._serial_invoice(inv, admin=admin),
                                 "saldo": saldo(uid), "poin": saldo_poin(uid),
                                 "qris": pembayaran.status_publik()}); return
            self._send(404, "Not found", "text/plain")
        elif u.path in ("/api/web/catalog", "/api/web/models"):
            self._json(200, {"models": _katalog_publik(),
                             "karakter": _katalog_karakter()})
        elif u.path == "/api/web/gudang-prompt":
            # Guest boleh melihat/menyalin prompt; generate wajib login.
            self._json(200, gudang_prompt.publik(),
                       {"Cache-Control": "public, max-age=3600"})
        elif u.path == "/api/web/motion/options":
            # Guest boleh melihat template/gaya & harga; buat naskah
            # dan render tetap wajib login.
            self._json(200, motion_opsi_publik())
        elif u.path == "/api/web/motion/sample":
            qs_sample = parse_qs(u.query)
            jenis_sample = (qs_sample.get("type") or [""])[0]
            kunci_sample = (qs_sample.get("key") or [""])[0]
            if jenis_sample not in ("gaya", "suara") or not kunci_sample:
                self._json(400, {"error": "Contoh tidak valid."}); return
            if not _rate_ok("motion-sample:" + self._ip(), 120, 3600):
                self._send(429, "Terlalu banyak permintaan contoh.", "text/plain"); return
            contoh = motion_contoh_media(jenis_sample, kunci_sample)
            if not contoh:
                self._send(404, "Contoh belum tersedia.", "text/plain"); return
            self._send(200, contoh[0], contoh[1],
                       {"Cache-Control": "public, max-age=3600"})
        elif u.path == "/api/web/motion/drafts":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            self._json(200, motion_daftar_draft(uid))
        elif u.path == "/api/web/motion/status":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            kode_http, hasil = motion_status(
                uid, (parse_qs(u.query).get("id") or [""])[0])
            self._json(kode_http, hasil)
        elif u.path == "/api/web/faceless/options":
            # Guest boleh melihat jenis/suara/harga; naskah & render login.
            self._json(200, faceless_opsi_publik())
        elif u.path == "/api/web/faceless/sample":
            qs_sample = parse_qs(u.query)
            jenis_sample = (qs_sample.get("type") or [""])[0]
            kunci_sample = (qs_sample.get("key") or [""])[0]
            if jenis_sample not in ("jenis", "suara") or not kunci_sample:
                self._json(400, {"error": "Contoh tidak valid."}); return
            if not _rate_ok("faceless-sample:" + self._ip(), 120, 3600):
                self._send(429, "Terlalu banyak permintaan contoh.", "text/plain"); return
            contoh = faceless_contoh_media(jenis_sample, kunci_sample)
            if not contoh:
                self._send(404, "Contoh belum tersedia.", "text/plain"); return
            self._send(200, contoh[0], contoh[1],
                       {"Cache-Control": "public, max-age=3600"})
        elif u.path == "/api/web/faceless/drafts":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            self._json(200, faceless_daftar_draft(uid))
        elif u.path == "/api/web/faceless/status":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            kode_http, hasil = faceless_status(
                uid, (parse_qs(u.query).get("id") or [""])[0])
            self._json(kode_http, hasil)
        elif u.path == "/api/web/prompt-pribadi":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            qs = parse_qs(u.query)
            self._json(200, prompt_pribadi_daftar(
                _web_db(db()), uid,
                q=(qs.get("q") or [""])[0],
                jenis=(qs.get("jenis") or [""])[0],
                favorit=(qs.get("favorit") or [""])[0] == "1"))
        elif u.path == "/api/web/characters":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            self._json(200, {"karakter": fitur.daftar_karakter(
                                 _web_db(db()), uid),
                             "katalog": _katalog_karakter(),
                             "saldo": saldo(uid)})
        elif u.path == "/api/web/orders":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            c = _web_db(db())
            # Semua sumber (web + bot): akun yang baru tersambung harus
            # langsung melihat karya/riwayat lamanya, bukan kosong.
            fitur.jadwalkan_backfill(lambda: _web_db(db()), uid)
            rows = c.execute("SELECT o.oid,o.cbkey,o.harga,o.status,o.url,o.source,o.jenis,o.prompt,o.dibuat,o.diperbarui,EXISTS(SELECT 1 FROM web_saved_assets s WHERE s.uid=o.uid AND s.oid=o.oid),EXISTS(SELECT 1 FROM stored_assets st WHERE st.oid=o.oid),(SELECT p.status FROM web_posts p WHERE p.oid=o.oid),(SELECT p.publish_at FROM web_posts p WHERE p.oid=o.oid),(SELECT COUNT(*) FROM web_likes l WHERE l.oid=o.oid),o.deadline,o.queue_ahead,o.progress,o.supplier_status,o.rasio,o.durasi,o.resolusi,o.mode_generate FROM orders o WHERE o.uid=? ORDER BY o.rowid DESC LIMIT 100", (uid,)).fetchall()
            self._json(200, {"orders": [{"order_id": r[0],
                "model": WEB_MODELS.get(r[1], katalog.nama_tampil(r[1])),
                "model_key": r[1],
                "harga": r[2], "status": r[3],
                "url": ("/media/" + r[0] if r[11] else r[4]) if r[3] == "succeeded" else None,
                "source": r[5], "jenis": r[6] or (MODELS[r[1]][1] if r[1] in MODELS else None),
                "prompt": r[7] or "", "dibuat": r[8], "diperbarui": r[9],
                "disimpan": bool(r[10]), "tersimpan_storage": bool(r[11]),
                "status_posting": r[12], "publish_at": r[13], "likes": r[14],
                "deadline": r[15], "queue_ahead": r[16],
                "progress": r[17], "supplier_status": r[18],
                "rasio": r[19] or "", "durasi": r[20],
                "resolusi": r[21] or "", "mode_generate": r[22] or ""} for r in rows]})
        elif u.path == "/api/web/order":
            uid = _uid_dari_sesi(self._sesi_token())
            if not uid: self._json(401, {"error": "Belum login."}); return
            oid = (parse_qs(u.query).get("id") or [""])[0]
            hasil = _cek_order_web(uid, oid)
            if not hasil: self._json(404, {"error": "Order tidak ditemukan."})
            else: self._json(200, hasil)
        else: self._send(404, "Not found", "text/plain")
    def do_POST(self):
        from urllib.parse import urlparse as _up_post
        self.path = _up_post(self.path).path
        if (self.headers.get("Transfer-Encoding") or "").lower() not in ("", "identity"):
            self._json(411, {"error": "Content-Length wajib ada."}); return
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except Exception:
            self._json(400, {"error": "Content-Length tidak valid."}); return
        batas = 100 * 1024 * 1024 if self.path == "/api/web/upload" else 20 * 1024 * 1024 if self.path in ("/api/web/characters/upload", "/api/web/characters/photo") else 5 * 1024 * 1024 if self.path in ("/api/web/profile/avatar", "/api/web/profile/cover") else 65536
        if n < 0 or n > batas:
            self._json(413, {"error": "Permintaan terlalu besar."}); return
        # Upload besar: auth + CSRF dicek SEBELUM body dibaca ke memori,
        # agar request tanpa login tidak bisa membanjiri RAM server.
        if self.path in ("/api/web/upload", "/api/web/characters/upload",
                         "/api/web/characters/photo",
                         "/api/web/profile/avatar", "/api/web/profile/cover"):
            if not self._cek_csrf_origin():
                self._json(403, {"error": "Permintaan ditolak."}); return
            if not _uid_dari_sesi(self._sesi_token()):
                self._json(401, {"error": "Belum login."}); return
        raw = self.rfile.read(n) if n else b""
        if len(raw) != n:
            self._json(400, {"error": "Body permintaan tidak lengkap."}); return
        if self.path in ("/webhook/ipaymu", "/webhook/duitku"):
            from urllib.parse import parse_qs as _parse_qs
            provider_hook = "ipaymu" if self.path.endswith("ipaymu") else "duitku"
            ctype = (self.headers.get("Content-Type") or "").lower()
            dari_form = "application/json" not in ctype
            if dari_form:
                mentah_qs = _parse_qs(raw.decode("utf-8", "replace"),
                                      keep_blank_values=True)
                params = {}
                for kunci, nilai in mentah_qs.items():
                    if kunci.endswith("[]"):
                        params[kunci[:-2]] = nilai
                    else:
                        params[kunci] = nilai[0] if nilai else ""
            else:
                try:
                    params = json.loads(raw or b"{}")
                    if not isinstance(params, dict): params = {}
                except Exception:
                    self._send(400, "JSON tidak valid", "text/plain"); return
            headers_hook = {k: v for k, v in self.headers.items()}
            kode, teks = pembayaran.proses_callback(
                db(), params, headers=headers_hook,
                provider_nama=provider_hook, dari_form=dari_form)
            self._send(kode, teks, "text/plain"); return
        if self.path == "/api/v1/generate":
            uid_api = self._api_key_uid()
            if not uid_api:
                self._json(401, {"error": "API key tidak valid."}); return
            if not _rate_ok(f"developer-api:{uid_api}", 60, 3600):
                self._json(429, {"error": "Batas Developer API per jam tercapai."}); return
            try: data_api = json.loads(raw or b"{}")
            except Exception: self._json(400, {"error": "JSON tidak valid."}); return
            if not isinstance(data_api, dict):
                self._json(400, {"error": "JSON harus berupa object."}); return
            kode_http, hasil = web_generate(
                uid_api, str(data_api.get("model") or ""), data_api.get("prompt"),
                str(data_api.get("aspect_ratio") or "9:16"),
                str(data_api.get("idempotency_key") or "")[:80], data_api,
                source="developer-rest")
            self._json(kode_http, hasil); return
        if self.path == "/mcp" or self.path.startswith("/api/v1/") or \
                self.path in ("/api/web/webhooks", "/api/web/webhooks/revoke",
                              "/api/web/webhooks/test",
                              "/api/web/upload-links",
                              "/api/web/admin/verify-creator"):
            try: data_baru = json.loads(raw or b"{}")
            except Exception: self._json(400, {"error": "JSON tidak valid."}); return
            if not isinstance(data_baru, dict):
                self._json(400, {"error": "JSON harus berupa object."}); return
            if self.path.startswith("/api/web/"):
                if not self._cek_csrf_origin():
                    self._json(403, {"error": "Permintaan ditolak."}); return
                uid_baru = _uid_dari_sesi(self._sesi_token())
                if not uid_baru:
                    self._json(401, {"error": "Belum login."}); return
            else:
                uid_baru = self._api_key_uid()
                if not uid_baru:
                    self._json(401, {"error": "API key tidak valid."}); return
            c_baru = _web_db(db())
            if self.path == "/mcp":
                kode_http, hasil = _mcp_tangani(uid_baru, data_baru)
                if hasil is None:
                    self._send(kode_http, "", "application/json")
                else:
                    self._json(kode_http, hasil)
                return
            if self.path in ("/api/web/webhooks", "/api/v1/webhooks"):
                kode_http, hasil = fitur.buat_webhook(
                    c_baru, uid_baru, data_baru.get("url"),
                    data_baru.get("events"))
            elif self.path in ("/api/web/webhooks/revoke",
                               "/api/v1/webhooks/revoke"):
                kode_http, hasil = fitur.cabut_webhook(
                    c_baru, uid_baru, data_baru.get("id"))
            elif self.path in ("/api/web/webhooks/test",
                               "/api/v1/webhooks/test"):
                kode_http, hasil = fitur.antre_webhook_test(
                    c_baru, uid_baru, data_baru.get("id"))
                if kode_http < 300:
                    _jadwalkan_webhook([hasil["delivery_id"]])
            elif self.path in ("/api/web/upload-links",
                               "/api/v1/upload-links"):
                kode_http, hasil = fitur.buat_upload_link(
                    c_baru, uid_baru, data_baru.get("kind") or "image",
                    data_baru.get("expires_minutes") or 15)
            elif self.path == "/api/web/admin/verify-creator":
                if not _is_admin_web(uid_baru):
                    self._json(403, {"error": "Khusus admin."}); return
                kode_http, hasil = fitur.set_verifikasi_kreator(
                    c_baru, data_baru.get("uid"),
                    bool(data_baru.get("verified")),
                    data_baru.get("note") or "")
            else:
                self._send(404, "Not found", "text/plain"); return
            self._json(kode_http, hasil); return
        if self.path not in ("/api/web/login", "/api/web/register", "/api/web/login-email", "/api/web/otp/request", "/api/web/otp/verify", "/api/web/logout", "/api/web/generate", "/api/web/remake/generate", "/api/web/points/exchange", "/api/web/points/payout", "/api/web/referral/claim", "/api/web/topup", "/api/web/link-bot", "/api/web/profile", "/api/web/profile/avatar", "/api/web/profile/cover", "/api/web/upload", "/api/web/assets/save", "/api/web/posts", "/api/web/posts/delete", "/api/web/formula/buy", "/api/web/reference/import", "/api/web/like", "/api/web/follow", "/api/web/comments", "/api/web/comments/delete", "/api/web/report", "/api/web/support-tickets", "/api/web/downloader", "/api/web/api-keys", "/api/web/api-keys/revoke", "/api/web/storage/copy", "/api/web/prompt-pribadi", "/api/web/prompt-pribadi/update", "/api/web/prompt-pribadi/delete", "/api/web/prompt-pribadi/favorite", "/api/web/characters", "/api/web/characters/upload", "/api/web/characters/photo", "/api/web/characters/update", "/api/web/characters/delete", "/api/web/characters/cover", "/api/web/characters/generate", "/api/web/characters/use", "/api/web/motion/scripts", "/api/web/motion/revise", "/api/web/motion/approve", "/api/web/faceless/scripts", "/api/web/faceless/revise", "/api/web/faceless/approve", "/api/web/admin/payout-decision", "/api/web/admin/approve-prices", "/api/web/admin/merge-users", "/api/web/admin/invoice-decision", "/api/web/admin/invoice-reconcile", "/api/web/admin/moderation", "/api/web/admin/credit-adjust", "/api/web/admin/support-ticket-update") and not _re_harga.fullmatch(r"/api/web/invoices/[^/]+/check", self.path):
            self._send(404, "Not found", "text/plain"); return
        if not self._cek_csrf_origin():
            self._json(403, {"error": "Permintaan ditolak."}); return
        if self.path in ("/api/web/characters/upload", "/api/web/characters/photo"):
            uid_kar = _uid_dari_sesi(self._sesi_token())
            if not uid_kar:
                self._json(401, {"error": "Belum login."}); return
            if not _rate_ok(f"karakter-upload:{uid_kar}", 30, 3600):
                self._json(429, {"error": "Batas upload karakter per jam tercapai."}); return
            mime_kar = fitur._sniff_media(raw[:32])
            if mime_kar not in ("image/jpeg", "image/png", "image/webp"):
                self._json(400, {"error": "Foto karakter harus JPG, PNG, atau WEBP."}); return
            from urllib.parse import unquote as _unquote_kar
            def _header_kar(nama):
                return _unquote_kar(self.headers.get(nama) or "")[:2000]
            data_kar = {k: _header_kar("X-Character-" + k.title())
                        for k in ("nama", "peran", "ciri", "gaya", "outfit",
                                  "latar", "prompt")}
            c_kar = _web_db(db())
            try:
                reference_oid = fitur.simpan_foto_referensi_karakter(
                    c_kar, uid_kar, raw, mime_kar)
            except Exception as e:
                self._json(400, {"error": katalog.teks_tampil(e) or "Foto karakter gagal disimpan."}); return
            media_id_kar = None
            if MULLER_KEY:
                try:
                    nama_file_kar = _unquote_kar(
                        self.headers.get("X-File-Name") or "karakter.jpg")[:120]
                    hasil_up_kar = unggah_muller_info(raw, nama_file_kar)
                    media_id_kar = hasil_up_kar.get("id")
                    _catat_media_upload(uid_kar, media_id_kar, "image")
                except Exception:
                    media_id_kar = None  # foto lokal tetap tersimpan; generate unggah ulang
            if self.path == "/api/web/characters/photo":
                kode_http, hasil = fitur.set_foto_karakter(
                    c_kar, uid_kar,
                    _unquote_kar(self.headers.get("X-Character-Id") or ""),
                    reference_oid, media_id_kar)
            else:
                kode_http, hasil = fitur.buat_karakter(
                    c_kar, uid_kar, data_kar, reference_oid, media_id_kar)
            self._json(kode_http, hasil); return
        if self.path == "/api/web/upload":
            uid_upload = _uid_dari_sesi(self._sesi_token())
            if not uid_upload:
                self._json(401, {"error": "Belum login."}); return
            if not _rate_ok(f"upload:{uid_upload}", 30, 3600):
                self._json(429, {"error": "Batas upload per jam tercapai."}); return
            nama = self.headers.get("X-File-Name") or "media"
            from urllib.parse import unquote as _unquote
            nama = _unquote(nama)[:120]
            ext = nama.rsplit(".", 1)[-1].lower() if "." in nama else ""
            jenis_file = None
            if ext in ("jpg", "jpeg", "png", "webp"):
                jenis_file, batas_file = "image", 20 * 1024 * 1024
            elif ext in ("mp4", "mov", "webm"):
                jenis_file, batas_file = "video", 100 * 1024 * 1024
            elif ext in ("mp3", "wav", "m4a", "ogg"):
                jenis_file, batas_file = "audio", 30 * 1024 * 1024
            if not jenis_file:
                self._json(400, {"error": "Format media tidak didukung."}); return
            if not raw or len(raw) > batas_file:
                self._json(413, {"error": "Ukuran media melewati batas."}); return
            tanda = raw[:16]
            cocok = (
                (ext in ("jpg", "jpeg") and tanda[:3] == b"\xff\xd8\xff") or
                (ext == "png" and tanda[:8] == b"\x89PNG\r\n\x1a\n") or
                (ext == "webp" and tanda[:4] == b"RIFF" and tanda[8:12] == b"WEBP") or
                (ext in ("mp4", "mov") and tanda[4:8] == b"ftyp") or
                (ext == "webm" and tanda[:4] == b"\x1a\x45\xdf\xa3") or
                (ext == "mp3" and (tanda[:3] == b"ID3" or tanda[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"))) or
                (ext == "wav" and tanda[:4] == b"RIFF" and tanda[8:12] == b"WAVE") or
                (ext == "m4a" and tanda[4:8] == b"ftyp") or
                (ext == "ogg" and tanda[:4] == b"OggS"))
            if not cocok:
                self._json(400, {"error": "Isi berkas tidak sesuai formatnya."}); return
            if not MULLER_KEY:
                self._json(503, {"error": "Server upload belum tersambung."}); return
            try:
                hasil_upload = unggah_muller_info(raw, nama)
            except Exception:
                self._json(502, {"error": "Upload referensi gagal. Coba lagi."}); return
            if not hasil_upload.get("id"):
                self._json(502, {"error": "Upload referensi gagal. Coba lagi."}); return
            durasi_ref = (_durasi_video_bytes(raw)
                          if jenis_file == "video" else None)
            _catat_media_upload(uid_upload, hasil_upload["id"], jenis_file,
                                durasi_ref)
            self._json(201, {"id": hasil_upload["id"],
                             "kind": hasil_upload.get("kind") or jenis_file,
                             "nama": nama, "duration_seconds": durasi_ref,
                             "size_bytes": len(raw)}); return
        if self.path in ("/api/web/profile/avatar", "/api/web/profile/cover"):
            uid_media = _uid_dari_sesi(self._sesi_token())
            if not uid_media:
                self._json(401, {"error": "Belum login."}); return
            if not _rate_ok(f"profil-media:{uid_media}", 20, 3600):
                self._json(429, {"error": "Batas upload foto profil per jam tercapai."}); return
            mime_media = fitur._sniff_media(raw[:32])
            if not mime_media or not mime_media.startswith("image/"):
                self._json(400, {"error": "Isi berkas bukan gambar yang didukung."}); return
            kode_http, hasil = fitur.simpan_avatar_cover(
                _web_db(db()), uid_media, self.path.rsplit("/", 1)[-1], raw, mime_media)
            self._json(kode_http, hasil); return
        try: data = json.loads(raw or b"{}")
        except Exception: self._json(400, {"error": "JSON tidak valid."}); return
        if not isinstance(data, dict):
            self._json(400, {"error": "JSON harus berupa object."}); return
        if self.path == "/api/web/login":
            if not _rate_ok("login:" + self._ip(), 10, 600) or not _rate_ok("login-global", 300, 600):
                self._json(429, {"error": "Terlalu banyak percobaan. Tunggu 10 menit."}); return
            token, uid_atau_pesan = _tukar_kode_web(data.get("code"))
            if not token:
                self._json(401, {"error": uid_atau_pesan}); return
            uid = uid_atau_pesan
            aman = "; Secure" if self._https() else ""
            cookie = f"pm_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={7*86400}" + aman
            self._json(200, {"uid": uid, "saldo": saldo(uid)}, {"Set-Cookie": cookie}); return
        if self.path == "/api/web/otp/request":
            email_norm = _normal_email(data.get("email")) or ""
            domain_email = email_norm.rsplit("@", 1)[-1] if "@" in email_norm else ""
            if str(data.get("website") or "").strip():
                self._json(400, {"error": "Permintaan tidak valid."}); return
            if not _rate_ok("otp-req:" + self._ip(), 5, 600) or not _rate_ok("otp-req-akun:" + email_norm, 3, 600):
                self._json(429, {"error": "Terlalu banyak permintaan OTP. Tunggu 10 menit."}); return
            if data.get("mode") == "daftar" and (
                    not _rate_ok("otp-daftar-ip:" + self._ip(), 5, 3600)
                    or not _rate_ok("otp-daftar-domain:" + self._ip() + ":" + domain_email, 5, 3600)):
                self._json(429, {"error": "Terlalu banyak pendaftaran dari jaringan ini. Coba lagi nanti."}); return
            if not _verifikasi_turnstile(data.get("captcha_token"), self._ip()):
                self._json(400, {"error": "Verifikasi CAPTCHA gagal. Selesaikan CAPTCHA lalu coba lagi.",
                                 "kode": "captcha"}); return
            kode_http, hasil = minta_otp_email(data.get("email"),
                                               data.get("mode"),
                                               data.get("nama"),
                                               ip=self._ip())
            self._json(kode_http, hasil); return
        if self.path == "/api/web/otp/verify":
            email_norm = _normal_email(data.get("email")) or ""
            if not _rate_ok("otp-verify:" + self._ip(), 15, 600) or not _rate_ok("otp-verify-akun:" + email_norm, 10, 600):
                self._json(429, {"error": "Terlalu banyak percobaan OTP. Tunggu 10 menit."}); return
            kode_http, hasil, token = verifikasi_otp_email(data.get("email"),
                                                           data.get("code"))
            if not token:
                self._json(kode_http, hasil); return
            self._json(kode_http, hasil,
                       {"Set-Cookie": self._cookie_sesi(token)}); return
        if self.path in ("/api/web/register", "/api/web/login-email"):
            email_norm = _normal_email(data.get("email")) or ""
            if self.path == "/api/web/register":
                if str(data.get("website") or "").strip():
                    self._json(400, {"error": "Permintaan tidak valid."}); return
                if not _verifikasi_turnstile(data.get("captcha_token"), self._ip()):
                    self._json(400, {"error": "Verifikasi CAPTCHA gagal. Selesaikan CAPTCHA lalu coba lagi.",
                                     "kode": "captcha"}); return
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
            aman = "; Secure" if self._https() else ""
            cookie = f"pm_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={7*86400}" + aman
            self._json(kode_http, hasil, {"Set-Cookie": cookie}); return
        uid = _uid_dari_sesi(self._sesi_token())
        if not uid:
            self._json(401, {"error": "Belum login."}); return
        if self.path == "/api/web/support-tickets":
            if (not _rate_ok(f"support-tiket:{uid}", 5, 3600)
                    or not _rate_ok("support-tiket-ip:" + self._ip(),
                                    20, 3600)):
                self._json(429, {"error": "Batas tiket support per jam "
                                          "tercapai. Untuk hal mendesak "
                                          "hubungi WhatsApp resmi."})
                return
            if str(data.get("website") or "").strip():
                self._json(400, {"error": "Permintaan tidak valid."})
                return
            kode_http, hasil = _buat_tiket_support(uid, data)
            self._json(kode_http, hasil); return
        if self.path in ("/api/web/posts", "/api/web/posts/delete", "/api/web/formula/buy", "/api/web/reference/import", "/api/web/like", "/api/web/follow", "/api/web/comments", "/api/web/comments/delete", "/api/web/report", "/api/web/downloader", "/api/web/api-keys", "/api/web/api-keys/revoke", "/api/web/storage/copy"):
            c = _web_db(db())
            if self.path == "/api/web/reference/import":
                if not _rate_ok(f"impor-referensi:{uid}", 30, 3600):
                    self._json(429, {"error": "Batas impor referensi per jam tercapai."}); return
                kode_http, hasil = _impor_referensi(uid, data)
            elif self.path == "/api/web/posts":
                if not _rate_ok(f"posting:{uid}", 30, 3600):
                    self._json(429, {"error": "Batas posting per jam tercapai."}); return
                kode_http, hasil = fitur.posting_karya(c, uid, data.get("order_id"), data.get("judul"), data.get("caption"), data.get("publish_at"), data.get("formula_prompt"), data.get("formula_guide"), data.get("formula_harga"), data.get("formula_kategori"), data.get("formula_media"))
                if kode_http == 200:
                    fitur.jadwalkan_salinan(lambda: _web_db(db()), str(data.get("order_id")))
            elif self.path == "/api/web/formula/buy":
                if not _rate_ok(f"beli-formula:{uid}", 60, 3600):
                    self._json(429, {"error": "Batas pembelian per jam tercapai."}); return
                kode_http, hasil = fitur.beli_formula(c, uid, data.get("order_id"), data.get("idem"))
            elif self.path == "/api/web/posts/delete":
                kode_http, hasil = fitur.batal_posting(c, uid, str(data.get("order_id") or ""))
            elif self.path == "/api/web/like":
                if not _rate_ok(f"suka:{uid}", 120, 3600):
                    self._json(429, {"error": "Batas suka per jam tercapai."}); return
                kode_http, hasil = fitur.toggle_like(c, uid, str(data.get("order_id") or ""))
            elif self.path == "/api/web/follow":
                if not _rate_ok(f"ikuti:{uid}", 60, 3600):
                    self._json(429, {"error": "Batas mengikuti per jam tercapai."}); return
                kode_http, hasil = fitur.toggle_follow(c, uid, data.get("uid"))
            elif self.path == "/api/web/comments":
                if not _rate_ok(f"komentar:{uid}", 60, 3600):
                    self._json(429, {"error": "Batas komentar per jam tercapai."}); return
                kode_http, hasil = fitur.tambah_komentar(c, uid, str(data.get("order_id") or ""), data.get("body"))
            elif self.path == "/api/web/comments/delete":
                try: _cid = int(data.get("id") or 0)
                except Exception: _cid = 0
                kode_http, hasil = fitur.hapus_komentar(c, uid, _cid, _is_admin_web(uid))
            elif self.path == "/api/web/report":
                if not _rate_ok(f"lapor:{uid}", 20, 3600):
                    self._json(429, {"error": "Batas laporan per jam tercapai."}); return
                kode_http, hasil = fitur.laporkan(c, uid, str(data.get("order_id") or ""), data.get("comment_id"), data.get("alasan"))
            elif self.path == "/api/web/downloader":
                if not _rate_ok(f"downloader:{uid}", 20, 3600):
                    self._json(429, {"error": "Batas downloader per jam tercapai."}); return
                kode_http, hasil = fitur.unduh_ke_aset(c, uid, data.get("url"), data.get("judul"), bool(data.get("hak")))
            elif self.path == "/api/web/api-keys":
                if not _rate_ok(f"api-key:{uid}", 10, 3600):
                    self._json(429, {"error": "Batas buat API key per jam tercapai."}); return
                kode_http, hasil = fitur.buat_api_key(c, uid, data.get("nama"), data.get("ip_allowlist"))
            elif self.path == "/api/web/api-keys/revoke":
                try: _kid = int(data.get("id") or 0)
                except Exception: _kid = 0
                kode_http, hasil = fitur.cabut_api_key(c, uid, _kid)
            else:
                oid_copy = str(data.get("order_id") or "")
                ada = c.execute("SELECT 1 FROM orders WHERE oid=? AND uid=? AND status='succeeded'", (oid_copy, uid)).fetchone()
                if not ada:
                    kode_http, hasil = 404, {"error": "Aset tidak ditemukan."}
                else:
                    fitur.jadwalkan_salinan(lambda: _web_db(db()), oid_copy)
                    kode_http, hasil = 202, {"ok": True, "pesan": "Salinan storage sedang dibuat.", "storage": fitur.storage_usage(c, uid)}
            self._json(kode_http, hasil); return
        if self.path in ("/api/web/prompt-pribadi",
                         "/api/web/prompt-pribadi/update",
                         "/api/web/prompt-pribadi/delete",
                         "/api/web/prompt-pribadi/favorite"):
            if not _rate_ok(f"prompt-pribadi:{uid}", 240, 3600):
                self._json(429, {"error": "Terlalu sering mengubah prompt. "
                                          "Coba lagi nanti."}); return
            c = _web_db(db())
            if self.path == "/api/web/prompt-pribadi":
                kode_http, hasil = prompt_pribadi_buat(c, uid, data)
            elif self.path == "/api/web/prompt-pribadi/update":
                kode_http, hasil = prompt_pribadi_ubah(
                    c, uid, data.get("id"), data)
            elif self.path == "/api/web/prompt-pribadi/favorite":
                kode_http, hasil = prompt_pribadi_favorit(
                    c, uid, data.get("id"), data.get("favorit"))
            else:
                kode_http, hasil = prompt_pribadi_hapus(
                    c, uid, data.get("id"))
            self._json(kode_http, hasil); return
        if self.path in ("/api/web/characters", "/api/web/characters/update",
                         "/api/web/characters/delete", "/api/web/characters/cover",
                         "/api/web/characters/generate", "/api/web/characters/use"):
            c = _web_db(db())
            if self.path == "/api/web/characters":
                kode_http, hasil = fitur.buat_karakter(c, uid, data)
            elif self.path == "/api/web/characters/update":
                kode_http, hasil = fitur.ubah_karakter(
                    c, uid, data.get("character_id"), data)
            elif self.path == "/api/web/characters/delete":
                kode_http, hasil = fitur.hapus_karakter(
                    c, uid, data.get("character_id"))
            elif self.path == "/api/web/characters/cover":
                kode_http, hasil = fitur.set_cover_karakter(
                    c, uid, data.get("character_id"), data.get("order_id"))
            elif self.path == "/api/web/characters/generate":
                kode_http, hasil = _generate_karakter(uid, data)
            else:
                kode_http, hasil = _pakai_karakter(uid, data)
            self._json(kode_http, hasil); return
        if self.path in ("/api/web/motion/scripts", "/api/web/motion/revise",
                         "/api/web/motion/approve",
                         "/api/web/faceless/scripts", "/api/web/faceless/revise",
                         "/api/web/faceless/approve"):
            if self.path == "/api/web/motion/scripts":
                kode_http, hasil = motion_buat_naskah(uid, data)
            elif self.path == "/api/web/motion/revise":
                kode_http, hasil = motion_revisi_naskah(uid, data)
            elif self.path == "/api/web/motion/approve":
                kode_http, hasil = motion_setujui_render(uid, data)
            elif self.path == "/api/web/faceless/scripts":
                kode_http, hasil = faceless_buat_naskah(uid, data)
            elif self.path == "/api/web/faceless/revise":
                kode_http, hasil = faceless_revisi_naskah(uid, data)
            else:
                kode_http, hasil = faceless_setujui_render(uid, data)
            self._json(kode_http, hasil); return
        if self.path == "/api/web/profile":
            c = _web_db(db())
            hasil = {}
            if "bio" in data:
                bio = str(data.get("bio") or "").strip()[:160]
                c.execute("INSERT INTO web_profiles(uid,bio,paket,updated) VALUES(?,?,COALESCE((SELECT paket FROM web_profiles WHERE uid=?),'Basic'),?) "
                          "ON CONFLICT(uid) DO UPDATE SET bio=excluded.bio, updated=excluded.updated",
                          (uid, bio, uid, int(time.time())))
                hasil["bio"] = bio
            if "nama" in data:
                nama = " ".join(str(data.get("nama") or "").split())[:80]
                if len(nama) < 2:
                    self._json(400, {"error": "Nama minimal 2 karakter."}); return
                c.execute("UPDATE web_accounts SET nama=? WHERE uid=?", (nama, uid))
                hasil["nama"] = nama
            c.commit(); self._json(200, hasil); return
        if self.path == "/api/web/assets/save":
            oid = str(data.get("order_id") or "")
            simpan = bool(data.get("simpan", True))
            c = _web_db(db())
            ada = c.execute("SELECT 1 FROM orders o WHERE o.oid=? AND o.status='succeeded' AND (o.uid=? OR EXISTS(SELECT 1 FROM web_posts p WHERE p.oid=o.oid AND p.status='published'))", (oid, uid)).fetchone()
            if not ada:
                self._json(404, {"error": "Aset tidak ditemukan."}); return
            if simpan:
                c.execute("INSERT OR IGNORE INTO web_saved_assets(uid,oid,created) VALUES(?,?,?)",
                          (uid, oid, int(time.time())))
            else:
                c.execute("DELETE FROM web_saved_assets WHERE uid=? AND oid=?", (uid, oid))
            c.commit(); self._json(200, {"order_id": oid, "disimpan": simpan}); return
        if self.path == "/api/web/logout":
            c = _web_db(db()); c.execute("DELETE FROM web_sessions WHERE token_hash=?", (_hash_rahasia(self._sesi_token()),)); c.commit()
            self._json(200, {"ok": True}, {"Set-Cookie": "pm_session=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0"}); return
        if self.path == "/api/web/link-bot":
            if not _rate_ok(f"link-bot:{uid}", 10, 600):
                self._json(429, {"error": "Terlalu banyak percobaan. Tunggu 10 menit."}); return
            kode_http, hasil, token = sambung_akun_bot(uid, data.get("code"))
            if not token:
                self._json(kode_http, hasil); return
            self._json(kode_http, hasil,
                       {"Set-Cookie": self._cookie_sesi(token)}); return
        if self.path == "/api/web/referral/claim":
            if (not _rate_ok(f"referral-claim:{uid}", 10, 3600)
                    or not _rate_ok("referral-claim-ip:" + self._ip(),
                                    20, 3600)):
                self._json(429, {"error": "Terlalu banyak percobaan "
                                          "referral. Coba lagi nanti."})
                return
            kode_http, hasil = _klaim_referral_web(uid, data.get("ref"))
            if kode_http == 200:
                hasil = dict(_data_poin_web(uid), **hasil)
            self._json(kode_http, hasil); return
        if self.path == "/api/web/points/exchange":
            try: jumlah = int(data.get("jumlah") or 0)
            except Exception: jumlah = 0
            ref = f"web-tukar:{uid}:" + (str(data.get("idempotency_key") or "")[:80] or _uuid.uuid4().hex)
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
            ref = f"web-cair:{uid}:" + (str(data.get("idempotency_key") or "")[:80] or _uuid.uuid4().hex)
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
        if _re_harga.fullmatch(r"/api/web/invoices/[^/]+/check", self.path):
            ref = self.path.strip("/").split("/")[3]
            admin = _is_admin_web(uid)
            inv = fitur.invoice_milik(_web_db(db()), ref, uid, admin=admin)
            if not inv:
                self._json(404, {"error": "Invoice tidak ditemukan."}); return
            if not _rate_ok(f"invoice-check:{uid}", 30, 3600):
                self._json(429, {"error": "Terlalu sering cek status. Tunggu sebentar."}); return
            hasil = pembayaran.cek_status_invoice(db(), ref, paksa=admin)
            inv = pembayaran._baris_invoice(db(), ref)
            hasil = fitur._serial_invoice(inv, admin=admin)
            self._json(200, {"invoice": hasil, "saldo": saldo(uid),
                             "poin": saldo_poin(uid)}); return
        if self.path == "/api/web/topup":
            try: jumlah = int(data.get("jumlah") or 0)
            except Exception: jumlah = 0
            if not _rate_ok(f"topup:{uid}", 10, 3600):
                self._json(429, {"error": "Terlalu banyak invoice. Coba lagi nanti."}); return
            paket = str(data.get("paket") or "").strip().lower()
            metode = str(data.get("metode") or "manual").strip().lower()
            if metode == "qris":
                email = str(data.get("email") or _email_web(uid) or "").strip()
                nama = str(data.get("nama") or _nama_web(uid) or "").strip()
                telepon = str(data.get("telepon") or "").strip()
                if not telepon:
                    telepon = fitur.telepon_tersimpan(_web_db(db()), uid)
                hasil = pembayaran.buat_invoice(
                    db(), uid, jumlah, email=email, nama=nama,
                    telepon=telepon, paket=paket,
                    idem=data.get("idempotency_key") or "")
                if telepon and pembayaran.normalisasi_telepon(telepon):
                    try:
                        fitur.simpan_telepon(_web_db(db()), uid, telepon)
                    except Exception:
                        pass
                kode_http = int(hasil.pop("kode_http", 200))
                if hasil.get("ref"):
                    inv = pembayaran._baris_invoice(db(), hasil["ref"])
                    hasil = fitur._serial_invoice(inv)
                    hasil["qris"] = pembayaran.status_publik()
                self._json(kode_http, hasil); return
            kode_http, hasil = fitur.buat_invoice_manual(
                _web_db(db()), uid, jumlah, paket,
                data.get("idempotency_key"), data.get("catatan"))
            hasil["qris_aktif"] = pembayaran.aktif()
            hasil["qris"] = pembayaran.status_publik()
            self._json(kode_http, hasil); return
        if self.path in ("/api/web/admin/payout-decision", "/api/web/admin/approve-prices", "/api/web/admin/merge-users", "/api/web/admin/invoice-decision", "/api/web/admin/invoice-reconcile", "/api/web/admin/moderation", "/api/web/admin/credit-adjust", "/api/web/admin/support-ticket-update"):
            if not _is_admin_web(uid):
                self._json(403, {"error": "Khusus admin."}); return
            if self.path == "/api/web/admin/support-ticket-update":
                if not _rate_ok(f"admin-support:{uid}", 120, 3600):
                    self._json(429, {"error": "Terlalu banyak update "
                                              "tiket. Coba lagi nanti."})
                    return
                try:
                    ticket_id = int(data.get("id") or 0)
                except Exception:
                    ticket_id = 0
                if ticket_id <= 0:
                    self._json(400, {"error": "ID tiket wajib angka."})
                    return
                hasil = {"ok": True}
                if data.get("status") is not None:
                    kode_http, putusan = jira_support.putuskan_tiket_admin(
                        _web_db(db()), ticket_id, data.get("status"), uid)
                    if kode_http != 200:
                        self._json(kode_http, putusan); return
                    hasil.update(putusan)
                if data.get("retry_jira") is True:
                    if not jira_support.aktif():
                        self._json(409, {
                            "error": "Jira belum aktif. Tiket tetap aman "
                                     "di antrean lokal PIN MEDIA.",
                            "jira": jira_support.status_admin()})
                        return
                    _jadwalkan_sinkron_jira(ticket_id)
                    hasil["jira_retry_dijadwalkan"] = True
                hasil["jira"] = jira_support.status_admin()
                self._json(200, hasil); return
            if self.path == "/api/web/admin/credit-adjust":
                # Penyesuaian kredit manual (bonus/koreksi/refund admin),
                # bukan top up: tanpa poin referral/invoice/revenue.
                # Validasi tipe ketat + atomik + idempotent di dompet.
                if not _rate_ok(f"admin-credit:{uid}", 60, 3600):
                    self._json(429, {"error": "Terlalu banyak penyesuaian kredit. Coba lagi nanti."}); return
                target = data.get("uid")
                c = _web_db(db())
                if type(target) is int:
                    target = _uid_kanonik(c, target)
                kode_http, hasil = dompet.penyesuaian_kredit_admin(
                    c, target, data.get("jumlah"), data.get("alasan"),
                    uid, data.get("idempotency_key"))
                self._json(kode_http, hasil); return
            if self.path == "/api/web/admin/merge-users":
                try:
                    sumber = int(data.get("source_uid"))
                    tujuan = int(data.get("target_uid"))
                except Exception:
                    self._json(400, {"error": "source_uid dan target_uid wajib angka."}); return
                if sumber == tujuan:
                    self._json(400, {"error": "Akun sumber dan tujuan sama."}); return
                c = _web_db(db())
                try:
                    c.execute("BEGIN IMMEDIATE")
                    sumber = _uid_kanonik(c, sumber)
                    tujuan = _uid_kanonik(c, tujuan)
                    if sumber == tujuan:
                        c.rollback()
                        self._json(409, {"error": "Kedua akun sudah tergabung."}); return
                    ada = {r[0] for r in c.execute(
                        "SELECT id FROM users WHERE id IN (?,?)", (sumber, tujuan))}
                    if ada != {sumber, tujuan}:
                        c.rollback()
                        self._json(404, {"error": "Akun sumber/tujuan tidak ditemukan."}); return
                    gabung = _gabung_user(c, sumber, tujuan, "gabung admin")
                    c.commit()
                except Exception:
                    try: c.rollback()
                    except Exception: pass
                    self._json(500, {"error": "Penggabungan akun gagal."}); return
                self._json(200, {"ok": True, "digabung": gabung,
                                 "saldo": saldo(tujuan),
                                 "poin": saldo_poin(tujuan)}); return
            if self.path == "/api/web/admin/invoice-decision":
                kode_http, hasil = fitur.putuskan_invoice(_web_db(db()), data.get("ref"), data.get("disetujui") is True)
                self._json(kode_http, hasil); return
            if self.path == "/api/web/admin/invoice-reconcile":
                ref = str(data.get("ref") or "")
                inv = fitur.invoice_milik(_web_db(db()), ref, admin=True)
                if not inv:
                    self._json(404, {"error": "Invoice tidak ditemukan."}); return
                pembayaran.cek_status_invoice(db(), ref, paksa=True)
                inv = pembayaran._baris_invoice(db(), ref)
                self._json(200, {"ok": True,
                                 "invoice": fitur._serial_invoice(inv, admin=True),
                                 "qris": pembayaran.status_admin(db())}); return
            if self.path == "/api/web/admin/moderation":
                kode_http, hasil = fitur.moderasi(_web_db(db()), str(data.get("aksi") or ""), str(data.get("order_id") or ""), data.get("comment_id"), data.get("report_id"), data.get("pembelian_id"), data.get("alasan"))
                self._json(kode_http, hasil); return
            if self.path == "/api/web/admin/approve-prices":
                diterapkan = katalog.setujui_tertahan()
                self._json(200, {"ok": True, "diterapkan": len(diterapkan)}); return
            try: cair_id = int(data.get("id") or 0)
            except Exception: cair_id = 0
            info = dompet.ambil_pencairan(db(), cair_id)
            if not info or not dompet.putuskan_cair(db(), cair_id, data.get("dibayar") is True):
                self._json(409, {"error": "Pencairan sudah diputuskan / tidak ditemukan."}); return
            if info["user"] and info["user"] > 0:
                try: api("sendMessage", {"chat_id": info["user"], "text": f"💸 Pencairan #{cair_id} Rp{info['jumlah']:,} {'sudah dibayar ✅' if data.get('dibayar') is True else 'ditolak, poin kembali utuh.'}".replace(",", ".")})
                except Exception: pass
            self._json(200, {"ok": True}); return
        if self.path == "/api/web/remake/generate":
            kode_http, hasil = remake_generate(uid, data)
            self._json(kode_http, hasil); return
        kode_http, hasil = web_generate(uid, str(data.get("model") or ""), data.get("prompt"),
                                         str(data.get("aspect_ratio") or "9:16"),
                                         str(data.get("idempotency_key") or "")[:80],
                                         data)
        self._json(kode_http, hasil)
    def log_message(self, *a): pass
def jalankan_http():
    port = int(os.environ.get("PORT", "26097"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    server.daemon_threads = True
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=jalankan_http, daemon=True).start()
    threading.Thread(target=_putaran_webhook, daemon=True).start()
    print("HTTP jalan di port", os.environ.get("PORT", "26097"))
    if os.environ.get("HTTP_ONLY") == "1":
        threading.Event().wait()
    main()
