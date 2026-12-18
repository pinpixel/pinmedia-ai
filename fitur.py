#!/usr/bin/env python3
"""Fitur studio PIN MEDIA: galeri sosial, Developer API, invoice manual,
paket, dan salinan storage hasil generate.

Semua data memakai SQLite yang sama dengan web/bot. Kunci API hanya
disimpan sebagai hash. Salinan media disimpan di folder storage server
dengan kuota per pengguna dan validasi URL publik anti-SSRF.
"""
import glob
import hashlib
import hmac
import importlib.util
import json
import ipaddress
import os
import re
import secrets
import shutil
import site
import socket
import subprocess
import sys
import sysconfig
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

import dompet
import katalog
import pembayaran

FOLDER = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.environ.get(
    "PINMEDIA_STORAGE_DIR", os.path.join(FOLDER, "storage"))
ADMIN_WHATSAPP = "".join(
    ch for ch in os.environ.get("ADMIN_WHATSAPP", "6285640300109")
    if ch.isdigit())
RESERVE_DISK = int(os.environ.get("PINMEDIA_STORAGE_RESERVE_MB", "512")) * 1024 * 1024

# Satu sumber kebenaran harga/bonus paket untuk manual dan QRIS.
PAKET = pembayaran.PAKET
STORAGE_BASIC = 1024 ** 3
NOMINAL_MANUAL = (5000, 10000, 20000, 50000, 100000, 200000, 500000)
# Marketplace formula Galeri Kreator: kreator menerima royalti poin,
# sisanya biaya platform. 1 poin = Rp1, bisa ditukar kredit/cair.
ROYALTI_KREATOR_PERSEN = 80
FORMULA_HARGA_MIN = 100
FORMULA_HARGA_MAKS = 1000000
FORMULA_KATEGORI = ("semua", "affiliate", "reguler", "karakter",
                    "motion", "produk", "edukasi", "lainnya")


def _kolom(c, tabel):
    return {r[1] for r in c.execute(f"PRAGMA table_info({tabel})")}


def _tambah_kolom(c, tabel, kolom, tipe):
    if kolom not in _kolom(c, tabel):
        c.execute(f"ALTER TABLE {tabel} ADD COLUMN {kolom} {tipe}")


def migrasi(c):
    pembayaran.migrasi(c)
    c.execute("""CREATE TABLE IF NOT EXISTS web_profiles(
        uid INTEGER PRIMARY KEY, bio TEXT, paket TEXT DEFAULT 'Basic',
        updated INTEGER)""")
    for kol, tipe in (("paket_expires", "INTEGER"),
                      ("storage_quota", "INTEGER"),
                      ("avatar_path", "TEXT"), ("cover_path", "TEXT"),
                      ("verified", "INTEGER DEFAULT 0"),
                      ("verified_at", "INTEGER"),
                      ("verified_note", "TEXT")):
        _tambah_kolom(c, "web_profiles", kol, tipe)
    c.execute("""CREATE TABLE IF NOT EXISTS web_posts(
        oid TEXT PRIMARY KEY, uid INTEGER NOT NULL, judul TEXT,
        caption TEXT, status TEXT DEFAULT 'published',
        publish_at INTEGER, created INTEGER, updated INTEGER)""")
    if "orders" in {r[0] for r in c.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}:
        for kol, tipe in (("rasio", "TEXT"), ("durasi", "INTEGER"),
                          ("resolusi", "TEXT"), ("mode_generate", "TEXT")):
            _tambah_kolom(c, "orders", kol, tipe)
    c.execute("CREATE INDEX IF NOT EXISTS idx_web_posts_status "
              "ON web_posts(status,publish_at,created)")
    for kol, tipe in (("formula_prompt", "TEXT"), ("formula_guide", "TEXT"),
                      ("formula_harga", "INTEGER DEFAULT 0"),
                      ("formula_kategori", "TEXT DEFAULT 'reguler'"),
                      ("formula_media", "TEXT")):
        _tambah_kolom(c, "web_posts", kol, tipe)
    c.execute("""CREATE TABLE IF NOT EXISTS web_formula_purchases(
        id INTEGER PRIMARY KEY AUTOINCREMENT, oid TEXT NOT NULL,
        buyer INTEGER NOT NULL, seller INTEGER NOT NULL,
        harga INTEGER NOT NULL, royalti INTEGER NOT NULL,
        biaya_platform INTEGER NOT NULL,
        status TEXT DEFAULT 'paid', idem TEXT,
        alasan_refund TEXT, created INTEGER, refunded INTEGER,
        UNIQUE(oid,buyer))""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_formula_purchases_buyer "
              "ON web_formula_purchases(buyer,status,created)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_formula_purchases_seller "
              "ON web_formula_purchases(seller,status,created)")
    c.execute("""CREATE TABLE IF NOT EXISTS web_saved_assets(
        uid INTEGER, oid TEXT, created INTEGER,
        PRIMARY KEY(uid,oid))""")
    c.execute("""CREATE TABLE IF NOT EXISTS web_follows(
        follower INTEGER NOT NULL, followee INTEGER NOT NULL,
        created INTEGER, PRIMARY KEY(follower,followee))""")
    c.execute("""CREATE TABLE IF NOT EXISTS web_likes(
        uid INTEGER NOT NULL, oid TEXT NOT NULL, created INTEGER,
        PRIMARY KEY(uid,oid))""")
    c.execute("""CREATE TABLE IF NOT EXISTS web_comments(
        id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER NOT NULL,
        oid TEXT NOT NULL, body TEXT NOT NULL,
        status TEXT DEFAULT 'published', created INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS web_reports(
        id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER NOT NULL,
        oid TEXT, comment_id INTEGER, alasan TEXT,
        status TEXT DEFAULT 'menunggu', created INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS web_api_keys(
        id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER NOT NULL,
        nama TEXT, key_hash TEXT UNIQUE NOT NULL, prefix TEXT,
        created INTEGER, last_used INTEGER, revoked INTEGER DEFAULT 0)""")
    _tambah_kolom(c, "web_api_keys", "ip_allowlist", "TEXT")
    c.execute("""CREATE TABLE IF NOT EXISTS web_webhooks(
        id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER NOT NULL,
        url TEXT NOT NULL, secret TEXT NOT NULL,
        events TEXT NOT NULL DEFAULT 'order.succeeded,order.failed',
        aktif INTEGER DEFAULT 1, created INTEGER, last_status INTEGER,
        last_error TEXT, last_sent INTEGER)""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_web_webhooks_uid "
              "ON web_webhooks(uid,aktif)")
    c.execute("""CREATE TABLE IF NOT EXISTS web_webhook_deliveries(
        id TEXT PRIMARY KEY, webhook_id INTEGER NOT NULL,
        uid INTEGER NOT NULL, event TEXT NOT NULL, oid TEXT,
        payload TEXT NOT NULL, status TEXT DEFAULT 'pending',
        attempts INTEGER DEFAULT 0, next_attempt INTEGER,
        last_status INTEGER, last_error TEXT,
        created INTEGER, updated INTEGER,
        UNIQUE(webhook_id,event,oid))""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_webhook_deliveries_due "
              "ON web_webhook_deliveries(status,next_attempt)")
    c.execute("""CREATE TABLE IF NOT EXISTS web_upload_links(
        token_hash TEXT PRIMARY KEY, uid INTEGER NOT NULL,
        kind TEXT NOT NULL, status TEXT DEFAULT 'pending',
        media_id TEXT, filename TEXT, created INTEGER,
        expires INTEGER, used INTEGER)""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_upload_links_uid "
              "ON web_upload_links(uid,created)")
    c.execute("""CREATE TABLE IF NOT EXISTS stored_assets(
        oid TEXT PRIMARY KEY, uid INTEGER NOT NULL, filename TEXT NOT NULL,
        mime TEXT, size_bytes INTEGER, sha256 TEXT, source_url TEXT,
        created INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS web_characters(
        id TEXT PRIMARY KEY, uid INTEGER NOT NULL, nama TEXT NOT NULL,
        peran TEXT, ciri TEXT, gaya TEXT, outfit TEXT, latar TEXT,
        prompt TEXT, reference_oid TEXT, reference_media_id TEXT,
        cover_oid TEXT, created INTEGER, updated INTEGER)""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_web_characters_uid "
              "ON web_characters(uid,updated)")
    c.execute("""CREATE TABLE IF NOT EXISTS web_character_assets(
        character_id TEXT NOT NULL, oid TEXT NOT NULL, aksi TEXT,
        label TEXT, created INTEGER, PRIMARY KEY(character_id,oid))""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_web_character_assets_char "
              "ON web_character_assets(character_id,created)")
    for kol, tipe in (("jenis", "TEXT DEFAULT 'topup'"),
                      ("kredit", "INTEGER"), ("paket", "TEXT"),
                      ("metode", "TEXT DEFAULT 'manual'"),
                      ("catatan", "TEXT"), ("kedaluwarsa", "INTEGER"),
                      ("diputus", "INTEGER"), ("idem", "TEXT")):
        _tambah_kolom(c, "invoice_topup", kol, tipe)
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_invoice_user_idem "
              "ON invoice_topup(user,idem) WHERE idem IS NOT NULL")
    return c


def _nama_kreator(c, uid):
    row = c.execute(
        "SELECT nama FROM web_accounts WHERE uid=? AND nama IS NOT NULL "
        "AND trim(nama)<>'' ORDER BY id LIMIT 1", (uid,)).fetchone()
    if row and row[0]:
        return row[0]
    return "Kreator PM-" + str(abs(int(uid))).zfill(6)


def _profil_row(c, uid):
    migrasi(c)
    return c.execute(
        "SELECT bio,paket,paket_expires,storage_quota,avatar_path,cover_path "
        "FROM web_profiles WHERE uid=?", (uid,)).fetchone()


def kreator_terverifikasi(c, uid):
    migrasi(c)
    row = c.execute("SELECT verified FROM web_profiles WHERE uid=?",
                    (uid,)).fetchone()
    return bool(row and row[0])


def set_verifikasi_kreator(c, uid, terverifikasi, catatan=""):
    """Badge verifikasi hanya diubah admin (endpoint memeriksa admin)."""
    migrasi(c)
    try:
        uid = int(uid)
    except Exception:
        return 400, {"error": "uid kreator tidak valid."}
    if not c.execute("SELECT 1 FROM users WHERE id=?", (uid,)).fetchone():
        return 404, {"error": "Pengguna tidak ditemukan."}
    catatan = " ".join(str(catatan or "").split())[:200]
    kini = int(time.time())
    c.execute(
        "INSERT INTO web_profiles(uid,verified,verified_at,verified_note,updated) "
        "VALUES(?,?,?,?,?) ON CONFLICT(uid) DO UPDATE SET "
        "verified=excluded.verified,verified_at=excluded.verified_at,"
        "verified_note=excluded.verified_note,updated=excluded.updated",
        (uid, 1 if terverifikasi else 0,
         kini if terverifikasi else None, catatan, kini))
    c.commit()
    return 200, {"ok": True, "uid": uid,
                 "verified": bool(terverifikasi),
                 "verified_at": kini if terverifikasi else None}


def _formula_media_bersih(c, uid, nilai):
    """Validasi bahan media formula: maks 5 karya berhasil milik kreator.

    Hanya order_id yang disimpan; URL dirakit saat serialisasi agar
    bahan berbayar tidak bocor sebelum unlock dan salinan storage
    sendiri tetap dipakai bila ada.
    Return (list_oid, error|None)."""
    if nilai in (None, ""):
        return [], None
    if isinstance(nilai, str):
        try:
            nilai = json.loads(nilai)
        except Exception:
            nilai = [x.strip() for x in nilai.split(",") if x.strip()]
    if not isinstance(nilai, list) or len(nilai) > 5:
        return None, "Bahan media formula maksimal 5 karya."
    hasil = []
    for item in nilai:
        oid = str(item.get("order_id") or item.get("oid") or "") \
            if isinstance(item, dict) else str(item or "")
        oid = oid.strip()
        if not oid or oid in hasil:
            continue
        if not c.execute(
                "SELECT 1 FROM orders WHERE oid=? AND uid=? "
                "AND status='succeeded' AND url IS NOT NULL AND url<>''",
                (oid, uid)).fetchone():
            return None, "Bahan media harus karya berhasil milikmu sendiri."
        hasil.append(oid)
    return hasil, None


def _formula_media_serial(c, nilai, terbuka):
    try:
        daftar = json.loads(nilai or "[]")
    except Exception:
        daftar = []
    if not isinstance(daftar, list):
        daftar = []
    hasil = []
    hitung = {}
    for oid in daftar[:5]:
        row = c.execute(
            "SELECT jenis,url,prompt FROM orders WHERE oid=?",
            (str(oid),)).fetchone()
        if not row:
            continue
        jenis = row[0] or "video"
        label_jenis = {"gambar": "Foto", "video": "Video",
                       "musik": "Audio", "audio": "Audio"}.get(jenis, "Media")
        hitung[label_jenis] = hitung.get(label_jenis, 0) + 1
        item = {"label": f"{label_jenis} #{hitung[label_jenis]}",
                "jenis": jenis}
        if terbuka:
            item["order_id"] = str(oid)
            item["url"] = _url_media(c, str(oid), row[1])
        hasil.append(item)
    return hasil


def paket_aktif(c, uid):
    row = _profil_row(c, uid)
    kini = int(time.time())
    if row and row[1] and row[1] != "Basic" and (not row[2] or row[2] > kini):
        return {"nama": row[1], "expires": row[2],
                "storage_bytes": int(row[3] or STORAGE_BASIC)}
    return {"nama": "Basic", "expires": None,
            "storage_bytes": STORAGE_BASIC}


def statistik_profil(c, uid):
    migrasi(c)
    _promosikan_terjadwal(c)
    pengikut = c.execute(
        "SELECT COUNT(*) FROM web_follows WHERE followee=?", (uid,)).fetchone()[0]
    mengikuti = c.execute(
        "SELECT COUNT(*) FROM web_follows WHERE follower=?", (uid,)).fetchone()[0]
    likes = c.execute(
        "SELECT COUNT(*) FROM web_likes l JOIN web_posts p ON p.oid=l.oid "
        "WHERE p.uid=? AND p.status='published'", (uid,)).fetchone()[0]
    diposting = c.execute(
        "SELECT COUNT(*) FROM web_posts WHERE uid=? AND status='published'",
        (uid,)).fetchone()[0]
    return {"pengikut": pengikut, "mengikuti": mengikuti, "likes": likes,
            "diposting": diposting}


def _promosikan_terjadwal(c):
    c.execute("UPDATE web_posts SET status='published',updated=? "
              "WHERE status='scheduled' AND publish_at<=?",
              (int(time.time()), int(time.time())))


def _url_media(c, oid, url_asli):
    row = c.execute("SELECT filename FROM stored_assets WHERE oid=?",
                    (oid,)).fetchone()
    if row:
        return "/media/" + urllib.parse.quote(oid, safe="")
    url = str(url_asli or "")
    # Hanya HTTPS publik / path media sendiri yang boleh dirender
    # sebagai href/src (anti javascript:/data: dari data lama/supplier).
    if url.startswith("/media/") or url.startswith("https://"):
        return url
    return ""


def _serial_post(c, row, viewer_uid):
    (oid, uid, judul, caption, status, publish_at, created, cbkey, jenis,
     prompt, url, harga, formula_prompt, formula_guide, formula_harga,
     formula_kategori, formula_media, rasio, durasi, resolusi,
     mode_generate) = row
    formula_harga = int(formula_harga or 0)
    pembelian = None
    if viewer_uid:
        pembelian = c.execute(
            "SELECT id FROM web_formula_purchases WHERE oid=? AND buyer=? "
            "AND status='paid'", (oid, viewer_uid)).fetchone()
    sudah_beli = bool(pembelian)
    terbuka = formula_harga <= 0 or viewer_uid == uid or sudah_beli
    penjualan = c.execute(
        "SELECT COUNT(*) FROM web_formula_purchases WHERE oid=? "
        "AND status='paid'", (oid,)).fetchone()[0]
    likes = c.execute("SELECT COUNT(*) FROM web_likes WHERE oid=?",
                      (oid,)).fetchone()[0]
    komentar = c.execute(
        "SELECT COUNT(*) FROM web_comments WHERE oid=? AND status='published'",
        (oid,)).fetchone()[0]
    disukai = bool(viewer_uid and c.execute(
        "SELECT 1 FROM web_likes WHERE uid=? AND oid=?",
        (viewer_uid, oid)).fetchone())
    disimpan = bool(viewer_uid and c.execute(
        "SELECT 1 FROM web_saved_assets WHERE uid=? AND oid=?",
        (viewer_uid, oid)).fetchone()) if "web_saved_assets" in {
            r[0] for r in c.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")} else False
    mengikuti = bool(viewer_uid and viewer_uid != uid and c.execute(
        "SELECT 1 FROM web_follows WHERE follower=? AND followee=?",
        (viewer_uid, uid)).fetchone())
    prof = _profil_row(c, uid)
    return {
        "order_id": oid, "uid": uid, "kreator": _nama_kreator(c, uid),
        "kreator_verified": kreator_terverifikasi(c, uid),
        "avatar_url": ("/media/avatar/" + str(uid)) if prof and prof[4] else None,
        "judul": judul or "Karya PIN MEDIA", "caption": caption or "",
        "status": status, "publish_at": publish_at, "dibuat": created,
        "model_key": cbkey, "model": katalog.nama_tampil(cbkey),
        "jenis": jenis or "video",
        "rasio": rasio or "", "durasi": durasi,
        "resolusi": resolusi or "", "mode_generate": mode_generate or "",
        # Prompt/formula berbayar tidak pernah dikirim sebelum unlock.
        "prompt": (formula_prompt or prompt or "") if terbuka else "",
        "formula_guide": (formula_guide or "") if terbuka else "",
        # Bahan media: label/jenis boleh terlihat sebagai pratinjau
        # jumlah bahan, URL/order_id hanya setelah terbuka/dibeli.
        "formula_media": _formula_media_serial(c, formula_media, terbuka),
        "formula_media_count": len(
            _formula_media_serial(c, formula_media, False)),
        "formula_harga": formula_harga,
        "formula_kategori": formula_kategori or "reguler",
        "gratis": formula_harga <= 0, "terkunci": not terbuka,
        "sudah_beli": sudah_beli,
        "pembelian_id": pembelian[0] if pembelian else None,
        "penjualan": penjualan,
        "royalti_persen": ROYALTI_KREATOR_PERSEN,
        "url": _url_media(c, oid, url),
        "tersimpan_storage": bool(c.execute(
            "SELECT 1 FROM stored_assets WHERE oid=?", (oid,)).fetchone()),
        "harga": harga, "likes": likes, "komentar": komentar,
        "disukai": disukai, "disimpan": disimpan,
        "mengikuti_kreator": mengikuti, "milik_sendiri": viewer_uid == uid,
    }


_POST_SELECT = (
    "SELECT p.oid,p.uid,p.judul,p.caption,p.status,p.publish_at,p.created,"
    "o.cbkey,o.jenis,o.prompt,o.url,o.harga,p.formula_prompt,"
    "p.formula_guide,p.formula_harga,p.formula_kategori,p.formula_media,"
    "o.rasio,o.durasi,o.resolusi,o.mode_generate "
    "FROM web_posts p "
    "JOIN orders o ON o.oid=p.oid ")


def posting_karya(c, uid, oid, judul="", caption="", publish_at=None,
                  formula_prompt=None, formula_guide="", formula_harga=0,
                  formula_kategori="reguler", formula_media=None):
    migrasi(c)
    oid = str(oid or "")
    ada = c.execute(
        "SELECT prompt FROM orders WHERE oid=? AND uid=? "
        "AND status='succeeded' AND url IS NOT NULL AND url<>''",
        (oid, uid)).fetchone()
    if not ada:
        return 404, {"error": "Karya berhasil tidak ditemukan di aset kamu."}
    judul = " ".join(str(judul or "").split())[:120]
    caption = str(caption or "").strip()[:1000]
    if isinstance(formula_harga, bool):
        return 400, {"error": "Harga formula tidak valid."}
    try:
        formula_harga = int(formula_harga or 0)
    except Exception:
        return 400, {"error": "Harga formula tidak valid."}
    if formula_harga and not FORMULA_HARGA_MIN <= formula_harga <= FORMULA_HARGA_MAKS:
        return 400, {"error": "Harga formula berbayar harus "
                              f"{FORMULA_HARGA_MIN:,}-{FORMULA_HARGA_MAKS:,} kredit.".replace(",", ".")}
    formula_prompt = str(
        ada[0] if formula_prompt is None else formula_prompt or "").strip()[:5000]
    formula_guide = str(formula_guide or "").strip()[:2000]
    formula_kategori = str(formula_kategori or "reguler").strip().lower()
    if formula_kategori not in FORMULA_KATEGORI[1:]:
        formula_kategori = "lainnya"
    if formula_harga and not formula_prompt:
        return 400, {"error": "Prompt formula berbayar wajib diisi."}
    bahan, bahan_error = _formula_media_bersih(c, uid, formula_media)
    if bahan_error:
        return 400, {"error": bahan_error}
    formula_media_json = json.dumps(bahan)
    # Harga/formula tidak boleh diubah setelah ada pembeli agar pembeli
    # tidak kehilangan akses atau kreator mengubah isi yang sudah dibeli.
    lama = c.execute(
        "SELECT formula_harga,formula_prompt,formula_guide,formula_media "
        "FROM web_posts WHERE oid=? AND uid=?", (oid, uid)).fetchone()
    if lama and c.execute(
            "SELECT 1 FROM web_formula_purchases WHERE oid=? AND status='paid'",
            (oid,)).fetchone():
        bahan_lama, _ = _formula_media_bersih(c, uid, lama[3])
        if (int(lama[0] or 0) != formula_harga
                or (lama[1] or "") != formula_prompt
                or (lama[2] or "") != formula_guide
                or (bahan_lama or []) != bahan):
            return 409, {"error": "Formula yang sudah dibeli tidak bisa "
                                  "diubah harga/isinnya. Hubungi admin bila perlu refund."}
    kini = int(time.time())
    try:
        publish_at = int(publish_at) if publish_at else None
    except Exception:
        return 400, {"error": "Waktu posting tidak valid."}
    if publish_at and not (kini < publish_at <= kini + 30 * 86400):
        return 400, {"error": "Jadwal posting harus dalam 30 hari ke depan."}
    status = "scheduled" if publish_at else "published"
    c.execute(
        "INSERT INTO web_posts(oid,uid,judul,caption,status,publish_at,created,updated,"
        "formula_prompt,formula_guide,formula_harga,formula_kategori,formula_media) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(oid) DO UPDATE SET "
        "judul=excluded.judul,caption=excluded.caption,status=excluded.status,"
        "publish_at=excluded.publish_at,updated=excluded.updated,"
        "formula_prompt=excluded.formula_prompt,"
        "formula_guide=excluded.formula_guide,"
        "formula_harga=excluded.formula_harga,"
        "formula_kategori=excluded.formula_kategori,"
        "formula_media=excluded.formula_media "
        "WHERE web_posts.uid=excluded.uid",
        (oid, uid, judul, caption, status, publish_at, kini, kini,
         formula_prompt, formula_guide, formula_harga, formula_kategori,
         formula_media_json))
    c.commit()
    row = c.execute(_POST_SELECT + "WHERE p.oid=?", (oid,)).fetchone()
    return 200, {"ok": True, "post": _serial_post(c, row, uid)}


def batal_posting(c, uid, oid):
    migrasi(c)
    if c.execute("SELECT 1 FROM web_formula_purchases WHERE oid=? "
                 "AND status='paid'", (oid,)).fetchone():
        return 409, {"error": "Karya formula yang sudah dibeli tidak bisa "
                              "dihapus. Admin dapat menyembunyikan dan refund pembeli."}
    cur = c.execute("DELETE FROM web_posts WHERE oid=? AND uid=?", (oid, uid))
    if cur.rowcount:
        c.execute("DELETE FROM web_likes WHERE oid=?", (oid,))
        c.execute("DELETE FROM web_comments WHERE oid=?", (oid,))
    c.commit()
    if not cur.rowcount:
        return 404, {"error": "Posting tidak ditemukan."}
    return 200, {"ok": True, "order_id": oid, "diposting": False}


def daftar_posting_saya(c, uid):
    migrasi(c)
    _promosikan_terjadwal(c)
    rows = c.execute(
        _POST_SELECT + "WHERE p.uid=? ORDER BY COALESCE(p.publish_at,p.created) DESC",
        (uid,)).fetchall()
    return [_serial_post(c, r, uid) for r in rows]


def galeri(c, viewer_uid, q="", jenis="semua", urut="baru",
           creator_uid=None, mengikuti_saja=False, batas=60,
           akses="semua", kategori="semua"):
    migrasi(c)
    _promosikan_terjadwal(c)
    rows = c.execute(
        _POST_SELECT + "WHERE p.status='published' AND o.status='succeeded' "
        "ORDER BY p.created DESC LIMIT 300").fetchall()
    hasil = [_serial_post(c, r, viewer_uid) for r in rows]
    q = str(q or "").strip().lower()
    if q:
        # Cocokkan awal kata, bukan substring di tengah kata:
        # cari "ali" menemukan kreator Ali, bukan kata "kualitas".
        istilah = [t for t in re.split(r"[^0-9a-zà-ÿ]+", q) if t]
        def cocok(x):
            teks = (x["judul"] + " " + x["caption"] + " " + x["kreator"]
                    + " " + x["formula_kategori"] + " " + x["model"]
                    + " " + x["prompt"]).lower()
            kata = re.split(r"[^0-9a-zà-ÿ]+", teks)
            return all(any(k.startswith(t) for k in kata if k)
                       for t in istilah)
        hasil = [x for x in hasil if cocok(x)]
    if jenis in ("video", "gambar", "musik"):
        hasil = [x for x in hasil if x["jenis"] == jenis]
    if creator_uid is not None:
        hasil = [x for x in hasil if x["uid"] == int(creator_uid)]
    if mengikuti_saja:
        hasil = [x for x in hasil if x["mengikuti_kreator"]]
    if akses == "gratis":
        hasil = [x for x in hasil if x["gratis"]]
    elif akses == "berbayar":
        hasil = [x for x in hasil if not x["gratis"]]
    if kategori in FORMULA_KATEGORI[1:]:
        hasil = [x for x in hasil if x["formula_kategori"] == kategori]
    if urut == "populer":
        hasil.sort(key=lambda x: (x["likes"], x["komentar"], x["dibuat"]),
                   reverse=True)
    elif urut == "terlaris":
        hasil.sort(key=lambda x: (x["penjualan"], x["likes"], x["dibuat"]),
                   reverse=True)
    elif urut == "murah":
        hasil.sort(key=lambda x: (x["formula_harga"], -x["dibuat"]))
    elif urut == "mahal":
        hasil.sort(key=lambda x: (x["formula_harga"], x["dibuat"]),
                   reverse=True)
    return hasil[:max(1, min(int(batas or 60), 100))]


def formula_media_boleh_remix(c, uid, formula_oid, media_oid):
    """True bila media adalah bahan formula terbuka untuk viewer.

    Formula harus published dan gratis / milik sendiri / sudah dibeli.
    Media harus tercantum di formula_media atau karya utamanya sendiri.
    Dipakai Remix agar foto referensi kreator bisa diimpor pembeli
    tanpa membuka aset privat lain.
    """
    migrasi(c)
    formula_oid = str(formula_oid or "")
    media_oid = str(media_oid or "")
    row = c.execute(
        "SELECT uid,formula_harga,formula_media FROM web_posts "
        "WHERE oid=? AND status='published'", (formula_oid,)).fetchone()
    if not row or not uid:
        return False
    terbuka = (int(row[1] or 0) <= 0 or viewer_sama(uid, row[0])
               or bool(c.execute(
                   "SELECT 1 FROM web_formula_purchases WHERE oid=? "
                   "AND buyer=? AND status='paid'",
                   (formula_oid, uid)).fetchone()))
    if not terbuka:
        return False
    if media_oid == formula_oid:
        return True
    try:
        daftar = json.loads(row[2] or "[]")
    except Exception:
        daftar = []
    return media_oid in {str(x) for x in daftar if isinstance(x, str)}


def viewer_sama(a, b):
    try:
        return int(a) == int(b)
    except Exception:
        return False


def beli_formula(c, uid, oid, idem=None):
    """Unlock formula berbayar atomik: kredit pembeli -> royalti poin
    kreator 80%, biaya platform 20%. Pembelian ulang tidak memotong lagi."""
    migrasi(c); dompet.migrasi(c)
    oid = str(oid or "")
    idem = str(idem or "")[:80] or None
    c.execute("BEGIN IMMEDIATE")
    try:
        row = c.execute(
            "SELECT uid,formula_harga,status FROM web_posts WHERE oid=?",
            (oid,)).fetchone()
        if not row or row[2] != "published":
            c.execute("ROLLBACK")
            return 404, {"error": "Karya formula publik tidak ditemukan."}
        seller, harga = int(row[0]), int(row[1] or 0)
        if seller == uid:
            c.execute("ROLLBACK")
            return 400, {"error": "Formula milik sendiri sudah terbuka."}
        if harga <= 0:
            c.execute("ROLLBACK")
            return 400, {"error": "Formula ini gratis dan sudah terbuka."}
        lama = c.execute(
            "SELECT id,harga,royalti,biaya_platform,status "
            "FROM web_formula_purchases WHERE oid=? AND buyer=?",
            (oid, uid)).fetchone()
        if lama and lama[4] == "paid":
            c.execute("COMMIT")
            post = c.execute(_POST_SELECT + "WHERE p.oid=?", (oid,)).fetchone()
            return 200, {"ok": True, "duplikat": True,
                         "pembelian_id": lama[0], "harga": lama[1],
                         "royalti": lama[2], "biaya_platform": lama[3],
                         "saldo": dompet.saldo_kredit(c, uid),
                         "post": _serial_post(c, post, uid)}
        royalti = harga * ROYALTI_KREATOR_PERSEN // 100
        biaya = harga - royalti
        c.execute("INSERT OR IGNORE INTO users(id,kredit,poin) VALUES(?,0,0)",
                  (uid,))
        c.execute("INSERT OR IGNORE INTO users(id,kredit,poin) VALUES(?,0,0)",
                  (seller,))
        cur = c.execute(
            "UPDATE users SET kredit=COALESCE(kredit,0)-? "
            "WHERE id=? AND COALESCE(kredit,0)>=?", (harga, uid, harga))
        if cur.rowcount != 1:
            saldo = c.execute("SELECT COALESCE(kredit,0) FROM users WHERE id=?",
                              (uid,)).fetchone()[0]
            c.execute("ROLLBACK")
            return 402, {"error": f"Saldo {saldo:,} kredit; butuh {harga:,} kredit. Top up dulu ya.".replace(",", "."),
                         "saldo": int(saldo), "harga": harga}
        kini = int(time.time())
        if lama:  # pembelian lama refunded: aktifkan kembali baris yang sama
            pid = lama[0]
            c.execute(
                "UPDATE web_formula_purchases SET seller=?,harga=?,royalti=?,"
                "biaya_platform=?,status='paid',idem=?,alasan_refund=NULL,"
                "created=?,refunded=NULL WHERE id=?",
                (seller, harga, royalti, biaya, idem, kini, pid))
            siklus = c.execute(
                "SELECT COUNT(*) FROM trx WHERE ref LIKE ?",
                (f"formula-beli:{pid}:%",)).fetchone()[0] + 1
        else:
            cur = c.execute(
                "INSERT INTO web_formula_purchases(oid,buyer,seller,harga,"
                "royalti,biaya_platform,status,idem,created) "
                "VALUES(?,?,?,?,?,?,'paid',?,?)",
                (oid, uid, seller, harga, royalti, biaya, idem, kini))
            pid = cur.lastrowid; siklus = 1
        c.execute("UPDATE users SET poin=COALESCE(poin,0)+? WHERE id=?",
                  (royalti, seller))
        c.execute("INSERT INTO trx(user,jumlah,ket,ts,ref,saldo_setelah) VALUES(?,?,?,?,?,(SELECT kredit FROM users WHERE id=?))",
                  (uid, -harga, f"Beli formula Galeri Kreator {oid}",
                   kini, f"formula-beli:{pid}:{siklus}", uid))
        c.execute("INSERT INTO poin_trx(user,jumlah,ket,ref,ts,saldo_setelah) "
                  "VALUES(?,?,?,?,?,(SELECT poin FROM users WHERE id=?))",
                  (seller, royalti,
                   f"Royalti formula Galeri Kreator {oid} ({ROYALTI_KREATOR_PERSEN}%)",
                   f"formula-royalti:{pid}:{siklus}", kini, seller))
        c.execute("INSERT OR IGNORE INTO web_saved_assets(uid,oid,created) "
                  "VALUES(?,?,?)", (uid, oid, kini))
        saldo = c.execute("SELECT COALESCE(kredit,0) FROM users WHERE id=?",
                          (uid,)).fetchone()[0]
        post = c.execute(_POST_SELECT + "WHERE p.oid=?", (oid,)).fetchone()
        hasil = {"ok": True, "duplikat": False, "pembelian_id": pid,
                 "harga": harga, "royalti": royalti,
                 "biaya_platform": biaya, "saldo": int(saldo),
                 "post": _serial_post(c, post, uid)}
        c.execute("COMMIT")
        return 200, hasil
    except Exception:
        try: c.execute("ROLLBACK")
        except Exception: pass
        raise


def daftar_pembelian_saya(c, uid):
    migrasi(c)
    rows = c.execute(
        "SELECT p.id,p.oid,p.harga,p.royalti,p.biaya_platform,p.status,"
        "p.created FROM web_formula_purchases p WHERE p.buyer=? "
        "ORDER BY p.created DESC LIMIT 100", (uid,)).fetchall()
    hasil = []
    for pid, oid, harga, royalti, biaya, status, created in rows:
        post = c.execute(_POST_SELECT + "WHERE p.oid=?", (oid,)).fetchone()
        if not post:
            continue
        item = _serial_post(c, post, uid)
        # Pembelian refunded terkunci lagi; post hidden tetap bisa dibuka
        # pembeli paid dari tab Dibeli.
        item.update({"pembelian_id": pid, "harga_beli": harga,
                     "royalti": royalti, "biaya_platform": biaya,
                     "status_pembelian": status, "dibeli_pada": created})
        hasil.append(item)
    return hasil


def daftar_pembelian_admin(c, batas=30):
    migrasi(c)
    return [{"id": r[0], "oid": r[1], "buyer": r[2], "seller": r[3],
             "harga": r[4], "royalti": r[5], "biaya_platform": r[6],
             "status": r[7], "dibuat": r[8], "judul": r[9] or ""}
            for r in c.execute(
                "SELECT p.id,p.oid,p.buyer,p.seller,p.harga,p.royalti,"
                "p.biaya_platform,p.status,p.created,wp.judul "
                "FROM web_formula_purchases p "
                "LEFT JOIN web_posts wp ON wp.oid=p.oid "
                "ORDER BY p.id DESC LIMIT ?", (int(batas),)).fetchall()]


def refund_pembelian(c, pembelian_id, alasan=""):
    """Refund admin tepat sekali: kredit pembeli kembali, royalti poin
    kreator ditarik (boleh minus bila sudah dicairkan)."""
    migrasi(c); dompet.migrasi(c)
    alasan = " ".join(str(alasan or "").split())[:300] or "Refund admin"
    c.execute("BEGIN IMMEDIATE")
    try:
        row = c.execute(
            "SELECT oid,buyer,seller,harga,royalti,status "
            "FROM web_formula_purchases WHERE id=?",
            (pembelian_id,)).fetchone()
        if not row:
            c.execute("ROLLBACK")
            return 404, {"error": "Pembelian formula tidak ditemukan."}
        oid, buyer, seller, harga, royalti, status = row
        if status != "paid":
            c.execute("ROLLBACK")
            return 409, {"error": "Pembelian sudah direfund."}
        kini = int(time.time())
        siklus = c.execute(
            "SELECT COUNT(*) FROM trx WHERE ref LIKE ?",
            (f"formula-refund:{pembelian_id}:%",)).fetchone()[0] + 1
        c.execute("UPDATE web_formula_purchases SET status='refunded',"
                  "alasan_refund=?,refunded=? WHERE id=? AND status='paid'",
                  (alasan, kini, pembelian_id))
        c.execute("INSERT OR IGNORE INTO users(id,kredit,poin) VALUES(?,0,0)",
                  (buyer,))
        c.execute("INSERT OR IGNORE INTO users(id,kredit,poin) VALUES(?,0,0)",
                  (seller,))
        c.execute("UPDATE users SET kredit=COALESCE(kredit,0)+? WHERE id=?",
                  (harga, buyer))
        c.execute("UPDATE users SET poin=COALESCE(poin,0)-? WHERE id=?",
                  (royalti, seller))
        c.execute("INSERT INTO trx(user,jumlah,ket,ts,ref,saldo_setelah) VALUES(?,?,?,?,?,(SELECT kredit FROM users WHERE id=?))",
                  (buyer, harga, f"Refund formula Galeri Kreator {oid}: {alasan}",
                   kini, f"formula-refund:{pembelian_id}:{siklus}", buyer))
        c.execute("INSERT INTO poin_trx(user,jumlah,ket,ref,ts,saldo_setelah) "
                  "VALUES(?,?,?,?,?,(SELECT poin FROM users WHERE id=?))",
                  (seller, -royalti,
                   f"Royalti formula ditarik (refund) {oid}: {alasan}",
                   f"formula-royalti-refund:{pembelian_id}:{siklus}", kini, seller))
        c.execute("COMMIT")
        return 200, {"ok": True, "pembelian_id": pembelian_id,
                     "harga": harga, "royalti": royalti}
    except Exception:
        try: c.execute("ROLLBACK")
        except Exception: pass
        raise


def profil_kreator(c, viewer_uid, uid):
    migrasi(c)
    uid = int(uid)
    prof = _profil_row(c, uid)
    stats = statistik_profil(c, uid)
    return {
        "uid": uid, "nama": _nama_kreator(c, uid),
        "verified": kreator_terverifikasi(c, uid),
        "bio": prof[0] if prof else "",
        "paket": paket_aktif(c, uid)["nama"],
        "avatar_url": ("/media/avatar/" + str(uid)) if prof and prof[4] else None,
        "cover_url": ("/media/cover/" + str(uid)) if prof and prof[5] else None,
        **stats,
        "mengikuti_count": stats["mengikuti"],
        "penjualan": c.execute(
            "SELECT COUNT(*) FROM web_formula_purchases WHERE seller=? "
            "AND status='paid'", (uid,)).fetchone()[0],
        "royalti_poin": c.execute(
            "SELECT COALESCE(SUM(royalti),0) FROM web_formula_purchases "
            "WHERE seller=? AND status='paid'", (uid,)).fetchone()[0],
        "mengikuti": bool(viewer_uid and viewer_uid != uid and c.execute(
            "SELECT 1 FROM web_follows WHERE follower=? AND followee=?",
            (viewer_uid, uid)).fetchone()),
        "karya": galeri(c, viewer_uid, creator_uid=uid),
    }


def toggle_like(c, uid, oid):
    migrasi(c)
    _promosikan_terjadwal(c)
    if not c.execute("SELECT 1 FROM web_posts WHERE oid=? AND status='published'",
                     (oid,)).fetchone():
        return 404, {"error": "Karya publik tidak ditemukan."}
    ada = c.execute("SELECT 1 FROM web_likes WHERE uid=? AND oid=?",
                    (uid, oid)).fetchone()
    if ada:
        c.execute("DELETE FROM web_likes WHERE uid=? AND oid=?", (uid, oid))
    else:
        c.execute("INSERT INTO web_likes(uid,oid,created) VALUES(?,?,?)",
                  (uid, oid, int(time.time())))
    c.commit()
    likes = c.execute("SELECT COUNT(*) FROM web_likes WHERE oid=?",
                      (oid,)).fetchone()[0]
    return 200, {"ok": True, "order_id": oid, "disukai": not bool(ada),
                 "likes": likes}


def toggle_follow(c, uid, followee):
    migrasi(c)
    try:
        followee = int(followee)
    except Exception:
        return 400, {"error": "Kreator tidak valid."}
    if followee == uid:
        return 400, {"error": "Tidak bisa mengikuti akun sendiri."}
    if not c.execute("SELECT 1 FROM users WHERE id=?", (followee,)).fetchone():
        return 404, {"error": "Kreator tidak ditemukan."}
    ada = c.execute(
        "SELECT 1 FROM web_follows WHERE follower=? AND followee=?",
        (uid, followee)).fetchone()
    if ada:
        c.execute("DELETE FROM web_follows WHERE follower=? AND followee=?",
                  (uid, followee))
    else:
        c.execute("INSERT INTO web_follows(follower,followee,created) VALUES(?,?,?)",
                  (uid, followee, int(time.time())))
    c.commit()
    stats = statistik_profil(c, followee)
    return 200, {"ok": True, "uid": followee, **stats,
                 "mengikuti_count": stats["mengikuti"],
                 "mengikuti": not bool(ada)}


def daftar_komentar(c, oid):
    migrasi(c)
    if not c.execute("SELECT 1 FROM web_posts WHERE oid=? AND status='published'",
                     (oid,)).fetchone():
        return []
    rows = c.execute(
        "SELECT id,uid,body,created FROM web_comments WHERE oid=? "
        "AND status='published' ORDER BY created ASC LIMIT 200", (oid,)).fetchall()
    return [{"id": r[0], "uid": r[1], "kreator": _nama_kreator(c, r[1]),
             "kreator_verified": kreator_terverifikasi(c, r[1]),
             "body": r[2], "dibuat": r[3]} for r in rows]


def tambah_komentar(c, uid, oid, body):
    migrasi(c)
    body = " ".join(str(body or "").split())[:500]
    if len(body) < 1:
        return 400, {"error": "Komentar kosong."}
    if not c.execute("SELECT 1 FROM web_posts WHERE oid=? AND status='published'",
                     (oid,)).fetchone():
        return 404, {"error": "Karya publik tidak ditemukan."}
    cur = c.execute(
        "INSERT INTO web_comments(uid,oid,body,status,created) VALUES(?,?,?,'published',?)",
        (uid, oid, body, int(time.time())))
    c.commit()
    return 201, {"ok": True, "komentar": daftar_komentar(c, oid),
                 "id": cur.lastrowid}


def hapus_komentar(c, uid, comment_id, admin=False):
    migrasi(c)
    row = c.execute("SELECT uid,oid FROM web_comments WHERE id=?",
                    (comment_id,)).fetchone()
    if not row:
        return 404, {"error": "Komentar tidak ditemukan."}
    pemilik_post = c.execute("SELECT uid FROM web_posts WHERE oid=?",
                             (row[1],)).fetchone()
    if not admin and uid not in (row[0], pemilik_post[0] if pemilik_post else None):
        return 403, {"error": "Tidak boleh menghapus komentar ini."}
    c.execute("UPDATE web_comments SET status='hidden' WHERE id=?", (comment_id,))
    c.commit()
    return 200, {"ok": True, "id": comment_id}


def laporkan(c, uid, oid="", comment_id=None, alasan=""):
    migrasi(c)
    alasan = " ".join(str(alasan or "").split())[:500]
    if not alasan:
        return 400, {"error": "Alasan laporan wajib diisi."}
    if oid and not c.execute("SELECT 1 FROM web_posts WHERE oid=?", (oid,)).fetchone():
        return 404, {"error": "Karya tidak ditemukan."}
    cur = c.execute(
        "INSERT INTO web_reports(uid,oid,comment_id,alasan,status,created) "
        "VALUES(?,?,?,?, 'menunggu',?)",
        (uid, oid or None, comment_id, alasan, int(time.time())))
    c.commit()
    return 201, {"ok": True, "id": cur.lastrowid,
                 "pesan": "Laporan diterima untuk diperiksa admin."}


def moderasi(c, aksi, oid="", comment_id=None, report_id=None,
             pembelian_id=None, alasan=""):
    migrasi(c)
    if aksi == "hide_post" and oid:
        c.execute("UPDATE web_posts SET status='hidden',updated=? WHERE oid=?",
                  (int(time.time()), oid))
    elif aksi == "publish_post" and oid:
        c.execute("UPDATE web_posts SET status='published',updated=? WHERE oid=?",
                  (int(time.time()), oid))
    elif aksi == "hide_comment" and comment_id:
        c.execute("UPDATE web_comments SET status='hidden' WHERE id=?",
                  (comment_id,))
    elif aksi == "refund_purchase" and pembelian_id:
        return refund_pembelian(c, int(pembelian_id), alasan)
    elif aksi == "hide_post_refund" and oid:
        c.execute("UPDATE web_posts SET status='hidden',updated=? WHERE oid=?",
                  (int(time.time()), oid))
        c.commit()
        refunded = 0
        for (pid,) in c.execute(
                "SELECT id FROM web_formula_purchases WHERE oid=? "
                "AND status='paid'", (oid,)).fetchall():
            kode, _ = refund_pembelian(c, pid, alasan or "Karya disembunyikan admin")
            refunded += 1 if kode == 200 else 0
        if report_id:
            c.execute("UPDATE web_reports SET status='selesai' WHERE id=?",
                      (report_id,))
            c.commit()
        return 200, {"ok": True, "aksi": aksi, "refund": refunded}
    elif aksi == "resolve_report" and report_id:
        c.execute("UPDATE web_reports SET status='selesai' WHERE id=?",
                  (report_id,))
    else:
        return 400, {"error": "Aksi moderasi tidak valid."}
    if report_id:
        c.execute("UPDATE web_reports SET status='selesai' WHERE id=?",
                  (report_id,))
    c.commit()
    return 200, {"ok": True}


# ---------- Developer API keys ----------

def _hash_api_key(kunci):
    return hashlib.sha256(("pinmedia-developer-api-v1:" + kunci).encode()).hexdigest()


def _ip_allowlist_bersih(nilai):
    """Normalisasi allowlist IP/CIDR. Return (list, error|None)."""
    if nilai in (None, ""):
        return [], None
    if isinstance(nilai, str):
        nilai = [x.strip() for x in re.split(r"[,\s]+", nilai) if x.strip()]
    if not isinstance(nilai, list) or len(nilai) > 20:
        return None, "IP allowlist maksimal 20 IP/CIDR."
    hasil = []
    for item in nilai:
        teks = str(item or "").strip()
        try:
            jaringan = ipaddress.ip_network(teks, strict=False)
        except Exception:
            return None, f"IP/CIDR tidak valid: {teks[:64]}"
        normal = str(jaringan)
        if normal not in hasil:
            hasil.append(normal)
    return hasil, None


def _ip_diizinkan(allowlist, ip):
    if not allowlist:
        return True
    try:
        alamat = ipaddress.ip_address(str(ip or ""))
    except Exception:
        return False
    for teks in allowlist:
        try:
            if alamat in ipaddress.ip_network(teks, strict=False):
                return True
        except Exception:
            continue
    return False


def daftar_api_key(c, uid):
    migrasi(c)
    hasil = []
    for r in c.execute(
            "SELECT id,nama,prefix,created,last_used,revoked,ip_allowlist "
            "FROM web_api_keys WHERE uid=? ORDER BY id DESC", (uid,)):
        try:
            allowlist = json.loads(r[6] or "[]")
        except Exception:
            allowlist = []
        hasil.append({"id": r[0], "nama": r[1], "prefix": r[2],
                      "dibuat": r[3], "terakhir_dipakai": r[4],
                      "dicabut": bool(r[5]),
                      "ip_allowlist": allowlist if isinstance(allowlist, list) else []})
    return hasil


def buat_api_key(c, uid, nama="", ip_allowlist=None):
    migrasi(c)
    aktif = c.execute(
        "SELECT COUNT(*) FROM web_api_keys WHERE uid=? AND revoked=0",
        (uid,)).fetchone()[0]
    if aktif >= 5:
        return 409, {"error": "Maksimal 5 API key aktif. Cabut yang tidak dipakai."}
    nama = " ".join(str(nama or "Production").split())[:80] or "Production"
    allowlist, allowlist_error = _ip_allowlist_bersih(ip_allowlist)
    if allowlist_error:
        return 400, {"error": allowlist_error}
    kunci = "pm_live_" + secrets.token_urlsafe(32)
    cur = c.execute(
        "INSERT INTO web_api_keys(uid,nama,key_hash,prefix,created,revoked,"
        "ip_allowlist) VALUES(?,?,?,?,?,0,?)",
        (uid, nama, _hash_api_key(kunci), kunci[:16] + "…",
         int(time.time()), json.dumps(allowlist)))
    c.commit()
    return 201, {"ok": True, "id": cur.lastrowid, "nama": nama,
                 "ip_allowlist": allowlist,
                 "api_key": kunci,
                 "peringatan": "Simpan sekarang. Kunci penuh tidak ditampilkan lagi."}


def cabut_api_key(c, uid, key_id):
    migrasi(c)
    cur = c.execute(
        "UPDATE web_api_keys SET revoked=1 WHERE id=? AND uid=? AND revoked=0",
        (key_id, uid))
    c.commit()
    if not cur.rowcount:
        return 404, {"error": "API key aktif tidak ditemukan."}
    return 200, {"ok": True, "id": key_id, "dicabut": True}


def uid_dari_api_key(c, kunci, ip=None):
    if not kunci or not str(kunci).startswith("pm_live_"):
        return None
    migrasi(c)
    row = c.execute(
        "SELECT id,uid,ip_allowlist FROM web_api_keys "
        "WHERE key_hash=? AND revoked=0",
        (_hash_api_key(str(kunci)),)).fetchone()
    if not row:
        return None
    try:
        allowlist = json.loads(row[2] or "[]")
    except Exception:
        allowlist = []
    if not _ip_diizinkan(allowlist if isinstance(allowlist, list) else [], ip):
        return None
    c.execute("UPDATE web_api_keys SET last_used=? WHERE id=?",
              (int(time.time()), row[0]))
    c.commit()
    return row[1]


# ---------- Invoice manual + paket ----------

def _serial_invoice(inv, admin=False):
    """Serial invoice manual/QRIS untuk UI; QR string mentah tidak
    disebar, gambar QR diambil dari endpoint pemilik/admin."""
    d = pembayaran.serial_invoice(inv, admin=admin)
    if d["metode"] == "manual":
        if d["status"] == "menunggu":
            d["instruksi"] = (
                "Transfer sesuai nominal, lalu kirim bukti pembayaran dan "
                f"kode invoice {d['ref']} ke admin PIN MEDIA. Kredit/paket "
                "aktif setelah admin memverifikasi, bukan otomatis.")
        elif d["status"] == "lunas":
            d["instruksi"] = "Pembayaran manual terverifikasi. Kredit/paket sudah masuk."
        elif d["status"] == "kedaluwarsa":
            d["instruksi"] = "Invoice manual kedaluwarsa. Buat invoice baru sebelum transfer."
        else:
            d["instruksi"] = "Invoice manual ditolak/gagal. Buat invoice baru bila masih perlu."
    if ADMIN_WHATSAPP and d["status"] in ("menunggu", "perlu_cek",
                                          "refund_perlu_cek"):
        teks = urllib.parse.quote(
            f"Halo admin PIN MEDIA, saya mau konfirmasi invoice {d['ref']} "
            f"Rp{d['jumlah_rp']:,}.".replace(",", "."))
        d["whatsapp_admin"] = f"https://wa.me/{ADMIN_WHATSAPP}?text={teks}"
    return d


def invoice_milik(c, ref, uid=None, admin=False):
    migrasi(c)
    pembayaran._perbarui_kedaluwarsa(c, ref)
    inv = pembayaran._baris_invoice(c, ref)
    if not inv or (not admin and inv["user"] != uid):
        return None
    return inv


def simpan_telepon(c, uid, telepon):
    migrasi(c)
    telepon = pembayaran.normalisasi_telepon(telepon)
    if not telepon:
        return ""
    c.execute("INSERT OR IGNORE INTO web_profiles(uid) VALUES(?)", (uid,))
    c.execute("UPDATE web_profiles SET telepon=? WHERE uid=?",
              (telepon, uid))
    c.commit()
    return telepon


def telepon_tersimpan(c, uid):
    migrasi(c)
    row = c.execute("SELECT telepon FROM web_profiles WHERE uid=?",
                    (uid,)).fetchone()
    return pembayaran.normalisasi_telepon(row[0]) if row else ""


def buat_invoice_manual(c, uid, jumlah=0, paket="", idem="", catatan=""):
    migrasi(c)
    paket = str(paket or "").strip().lower()
    if paket:
        if paket not in PAKET:
            return 400, {"error": "Paket tidak tersedia."}
        info = PAKET[paket]
        jumlah_rp, kredit, jenis = info["harga_rp"], info["kredit"], "paket"
    else:
        try:
            jumlah_rp = int(jumlah or 0)
        except Exception:
            jumlah_rp = 0
        if jumlah_rp not in NOMINAL_MANUAL:
            return 400, {"error": "Pilih nominal top up yang tersedia."}
        kredit, jenis, paket = jumlah_rp, "topup", None
    idem = str(idem or "")[:128] or None
    if idem:
        lama = c.execute(
            "SELECT ref FROM invoice_topup WHERE user=? AND idem=?",
            (uid, idem)).fetchone()
        if lama:
            inv = invoice_milik(c, lama[0], uid)
            if (inv["jumlah_rp"] != jumlah_rp
                    or (inv.get("paket") or "") != (paket or "")
                    or (inv.get("metode") or "manual") != "manual"):
                return 409, {"error": "Idempotency key sudah dipakai invoice lain. Muat ulang halaman."}
            return 200, _serial_invoice(inv)
    ref = "PM" + uuid.uuid4().hex[:24].upper()
    kini = int(time.time())
    c.execute(
        "INSERT INTO invoice_topup(ref,user,jumlah_rp,status,dibuat,diperbarui,"
        "jenis,kredit,paket,metode,catatan,kedaluwarsa,idem) "
        "VALUES(?,?,?,'menunggu',?,?,?,?,?,'manual',?,?,?)",
        (ref, uid, jumlah_rp, kini, kini, jenis, kredit, paket,
         str(catatan or "")[:300], kini + 86400, idem))
    c.commit()
    return 201, _serial_invoice(pembayaran._baris_invoice(c, ref))


def daftar_invoice(c, uid=None, batas=30, admin=False):
    migrasi(c)
    pembayaran._perbarui_kedaluwarsa(c)
    if uid is None:
        refs = [r[0] for r in c.execute(
            "SELECT ref FROM invoice_topup ORDER BY dibuat DESC LIMIT ?",
            (batas,))]
    else:
        refs = [r[0] for r in c.execute(
            "SELECT ref FROM invoice_topup WHERE user=? "
            "ORDER BY dibuat DESC LIMIT ?", (uid, batas))]
    return [_serial_invoice(pembayaran._baris_invoice(c, ref), admin=admin)
            for ref in refs]


def putuskan_invoice(c, ref, disetujui):
    """Keputusan admin hanya untuk invoice manual menunggu.

    Invoice QRIS tidak boleh disetujui manual dari tombol biasa; status
    harus dibuktikan gateway lewat webhook/cek transaksi. Aktivasi
    manual memakai jalur atomik yang sama dengan QRIS."""
    migrasi(c)
    ref = str(ref or "")
    inv = invoice_milik(c, ref, admin=True)
    if not inv:
        return 404, {"error": "Invoice tidak ditemukan."}
    if (inv.get("metode") or "manual") != "manual":
        return 409, {"error": "Invoice QRIS tidak bisa diputus manual. "
                              "Gunakan Cek Status Gateway; kredit masuk "
                              "otomatis bila gateway mengonfirmasi lunas.",
                     "invoice": _serial_invoice(inv, admin=True)}
    if inv["status"] != "menunggu":
        return 409, {"error": f"Invoice sudah berstatus {inv['status']}."}
    kini = int(time.time())
    if not disetujui:
        cur = c.execute(
            "UPDATE invoice_topup SET status='ditolak',diperbarui=?,diputus=? "
            "WHERE ref=? AND status='menunggu' AND metode='manual'",
            (kini, kini, ref))
        c.commit()
        if not cur.rowcount:
            return 409, {"error": "Invoice sudah diputus proses lain."}
        return 200, {"ok": True, "ref": ref, "status": "ditolak",
                     "invoice": _serial_invoice(
                         pembayaran._baris_invoice(c, ref), admin=True)}
    ok, kode, serial = pembayaran.aktifkan_invoice(c, ref, sumber="manual")
    if not ok:
        return 409, {"error": f"Invoice tidak bisa diaktifkan ({kode}).",
                     "invoice": serial}
    inv = pembayaran._baris_invoice(c, ref)
    paket_info = None
    if inv.get("paket") in PAKET:
        row = c.execute(
            "SELECT paket_expires,storage_quota FROM web_profiles WHERE uid=?",
            (inv["user"],)).fetchone()
        paket_info = {"nama": PAKET[inv["paket"]]["nama"],
                      "expires": row[0] if row else None,
                      "storage_bytes": row[1] if row else None}
    return 200, {"ok": True, "ref": ref, "status": "lunas",
                 "uid": inv["user"], "kredit": inv["kredit"],
                 "paket": paket_info,
                 "invoice": _serial_invoice(inv, admin=True)}


_BLOKIR_HOST = (
    "youtube.com", "youtu.be", "tiktok.com", "instagram.com",
    "facebook.com", "fb.watch", "x.com", "twitter.com")
_BATAS_MEDIA = {
    "image": 20 * 1024 ** 2,
    "video": 100 * 1024 ** 2,
    "audio": 50 * 1024 ** 2,
}
_MIME_EXT = {
    "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp",
    "image/gif": "gif", "video/mp4": "mp4", "video/webm": "webm",
    "video/quicktime": "mov", "audio/mpeg": "mp3", "audio/wav": "wav",
    "audio/ogg": "ogg", "audio/mp4": "m4a",
}


def _host_publik(host):
    host = (host or "").strip().lower().rstrip(".")
    if not host or host == "localhost" or host.endswith((".local", ".internal")):
        return False
    try:
        infos = socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)
    except Exception:
        return False
    if not infos:
        return False
    for info in infos:
        try:
            ip = ipaddress.ip_address(info[4][0])
        except Exception:
            return False
        if not ip.is_global:
            return False
    return True


def _validasi_url_publik(url, blokir_platform=False):
    url = str(url or "").strip()
    if len(url) > 2048:
        raise ValueError("URL terlalu panjang.")
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        raise ValueError("URL harus HTTPS publik tanpa kredensial.")
    if u.port not in (None, 443):
        raise ValueError("Port URL tidak didukung.")
    host = u.hostname.lower()
    if blokir_platform and any(host == d or host.endswith("." + d)
                               for d in _BLOKIR_HOST):
        if any(host == d or host.endswith("." + d)
               for d in ("youtube.com", "youtu.be")):
            raise ValueError(_PESAN_YOUTUBE_NONAKTIF)
        raise ValueError(
            "Tautan platform itu harus berupa video TikTok atau Reels "
            "publik yang kamu miliki/berhak unduh. YouTube/Shorts "
            "sementara tidak tersedia.")
    if not _host_publik(host):
        raise ValueError("Host media tidak publik atau tidak terjangkau.")
    return url


class _RedirectAman(urllib.request.HTTPRedirectHandler):
    def __init__(self, blokir_platform=False):
        self.blokir_platform = blokir_platform
        self.jumlah = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self.jumlah += 1
        if self.jumlah > 5:
            raise urllib.error.HTTPError(newurl, code, "terlalu banyak redirect", headers, fp)
        _validasi_url_publik(newurl, self.blokir_platform)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _sniff_media(data):
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    if data[:4] == b"\x1aE\xdf\xa3":
        return "video/webm"
    if data[4:8] == b"ftyp":
        brand = data[8:12]
        if brand.startswith(b"qt"):
            return "video/quicktime"
        if brand[:3] in (b"M4A", b"mp4", b"iso", b"avc", b"dash"):
            # M4A adalah audio; brand mp4 lain diperlakukan video.
            return "audio/mp4" if brand.startswith(b"M4A") else "video/mp4"
        return "video/mp4"
    if data[:3] == b"ID3" or data[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return "audio/mpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return "audio/wav"
    if data[:4] == b"OggS":
        return "audio/ogg"
    return None


_UNDUH_SEMAFOR = threading.BoundedSemaphore(3)


def unduh_media_publik(url, blokir_platform=False):
    """Unduh media publik dengan batas ukuran dan sniffing isi.

    Maksimal 3 unduhan bersamaan: tiap unduhan bisa 100 MB di memori,
    tanpa batas ini request paralel bisa menghabiskan RAM server.
    """
    if not _UNDUH_SEMAFOR.acquire(timeout=30):
        raise ValueError("Server unduhan sedang sibuk. Coba lagi sebentar.")
    try:
        return _unduh_media_publik(url, blokir_platform)
    finally:
        _UNDUH_SEMAFOR.release()


def _unduh_media_publik(url, blokir_platform=False):
    url = _validasi_url_publik(url, blokir_platform)
    req = urllib.request.Request(
        url, headers={"User-Agent": "PINMEDIA-AI/1.0",
                      "Accept": "image/*,video/*,audio/*"})
    opener = urllib.request.build_opener(_RedirectAman(blokir_platform))
    with opener.open(req, timeout=45) as resp:
        _validasi_url_publik(resp.geturl(), blokir_platform)
        panjang = resp.headers.get("Content-Length")
        if panjang and int(panjang) > max(_BATAS_MEDIA.values()):
            raise ValueError("File media melewati batas 100 MB.")
        potongan = []
        total = 0
        while True:
            blok = resp.read(1024 * 512)
            if not blok:
                break
            total += len(blok)
            if total > max(_BATAS_MEDIA.values()):
                raise ValueError("File media melewati batas 100 MB.")
            potongan.append(blok)
    data = b"".join(potongan)
    mime = _sniff_media(data[:32])
    if not mime:
        raise ValueError("Isi URL bukan file gambar/video/audio yang didukung.")
    keluarga = mime.split("/", 1)[0]
    if len(data) > _BATAS_MEDIA[keluarga]:
        raise ValueError(f"File {keluarga} melewati batas ukuran.")
    return data, mime


def storage_usage(c, uid):
    migrasi(c)
    row = c.execute(
        "SELECT COALESCE(SUM(size_bytes),0),COUNT(*) FROM stored_assets WHERE uid=?",
        (uid,)).fetchone()
    paket = paket_aktif(c, uid)
    return {"terpakai_bytes": int(row[0] or 0), "jumlah_file": int(row[1] or 0),
            "kuota_bytes": paket["storage_bytes"], "paket": paket["nama"],
            "paket_expires": paket["expires"]}


_SIMPAN_LOCK = threading.Lock()


def _simpan_bytes(c, uid, oid, data, mime, source_url=""):
    # Serial: cek kuota/disk + tulis file harus satu kesatuan agar
    # simpan paralel tidak bersama-sama melewati kuota storage.
    with _SIMPAN_LOCK:
        return _simpan_bytes_terkunci(c, uid, oid, data, mime, source_url)


def _simpan_bytes_terkunci(c, uid, oid, data, mime, source_url=""):
    migrasi(c)
    lama = c.execute(
        "SELECT filename,size_bytes FROM stored_assets WHERE oid=?", (oid,)).fetchone()
    usage = storage_usage(c, uid)
    tambahan = len(data) - (int(lama[1]) if lama else 0)
    if usage["terpakai_bytes"] + tambahan > usage["kuota_bytes"]:
        raise ValueError("Kuota storage paket kamu penuh.")
    os.makedirs(STORAGE_DIR, exist_ok=True)
    bebas = shutil.disk_usage(STORAGE_DIR).free
    if bebas - max(tambahan, 0) < RESERVE_DISK:
        raise ValueError("Storage server sedang penuh.")
    ext = _MIME_EXT[mime]
    filename = hashlib.sha256(str(oid).encode()).hexdigest()[:32] + "." + ext
    tujuan = os.path.join(STORAGE_DIR, filename)
    tmp = tujuan + ".tmp-" + uuid.uuid4().hex
    with open(tmp, "wb") as f:
        f.write(data)
    os.chmod(tmp, 0o600)
    os.replace(tmp, tujuan)
    if lama and lama[0] != filename:
        try:
            os.remove(os.path.join(STORAGE_DIR, os.path.basename(lama[0])))
        except OSError:
            pass
    c.execute(
        "INSERT INTO stored_assets(oid,uid,filename,mime,size_bytes,sha256,source_url,created) "
        "VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(oid) DO UPDATE SET "
        "uid=excluded.uid,filename=excluded.filename,mime=excluded.mime,"
        "size_bytes=excluded.size_bytes,sha256=excluded.sha256,"
        "source_url=excluded.source_url,created=excluded.created",
        (oid, uid, filename, mime, len(data),
         hashlib.sha256(data).hexdigest(), source_url, int(time.time())))
    c.commit()
    return {"oid": oid, "filename": filename, "mime": mime,
            "size_bytes": len(data), "url": "/media/" + urllib.parse.quote(oid, safe="")}


def simpan_salinan_order(c, oid):
    migrasi(c)
    row = c.execute(
        "SELECT uid,url,status FROM orders WHERE oid=?", (oid,)).fetchone()
    if not row or row[2] != "succeeded" or not row[1]:
        return None
    if c.execute("SELECT 1 FROM stored_assets WHERE oid=?", (oid,)).fetchone():
        return {"oid": oid, "url": "/media/" + urllib.parse.quote(oid, safe=""),
                "sudah_ada": True}
    data, mime = unduh_media_publik(row[1])
    return _simpan_bytes(c, row[0], oid, data, mime, row[1])


_SALIN_JALAN = set()
_SALIN_LOCK = threading.Lock()


def jadwalkan_salinan(db_factory, oid):
    with _SALIN_LOCK:
        if oid in _SALIN_JALAN:
            return False
        _SALIN_JALAN.add(oid)

    def kerja():
        try:
            simpan_salinan_order(db_factory(), oid)
        except Exception:
            pass
        finally:
            with _SALIN_LOCK:
                _SALIN_JALAN.discard(oid)

    threading.Thread(target=kerja, daemon=True,
                     name="pinmedia-storage-copy").start()
    return True


def jadwalkan_backfill(db_factory, uid, batas=5):
    c = db_factory()
    migrasi(c)
    rows = c.execute(
        "SELECT o.oid FROM orders o LEFT JOIN stored_assets s ON s.oid=o.oid "
        "WHERE o.uid=? AND o.status='succeeded' AND o.url IS NOT NULL "
        "AND s.oid IS NULL ORDER BY o.rowid DESC LIMIT ?", (uid, batas)).fetchall()
    return sum(1 for r in rows if jadwalkan_salinan(db_factory, r[0]))


def _bahan_formula_boleh_dibuka(c, oid, viewer_uid):
    """True bila oid adalah bahan formula published yang terbuka
    untuk viewer: formula gratis, milik viewer, atau sudah dibeli
    viewer. Bahan berbayar tetap tertutup untuk yang belum unlock,
    walau URL /media/<oid> ditebak."""
    pola = "%" + str(oid).replace("\\", "\\\\").replace("%", "\\%") \
        .replace("_", "\\_") + "%"
    kandidat = c.execute(
        "SELECT oid,uid,formula_harga,formula_media FROM web_posts "
        "WHERE status='published' AND formula_media LIKE ? ESCAPE '\\'",
        (pola,)).fetchall()
    for formula_oid, pemilik, harga, media_json in kandidat:
        try:
            daftar = json.loads(media_json or "[]")
        except Exception:
            continue
        if not isinstance(daftar, list) or \
                str(oid) not in {str(x) for x in daftar
                                  if isinstance(x, str)}:
            continue
        if int(harga or 0) <= 0 or viewer_sama(viewer_uid, pemilik):
            return True
        if viewer_uid and c.execute(
                "SELECT 1 FROM web_formula_purchases WHERE oid=? "
                "AND buyer=? AND status='paid'",
                (formula_oid, viewer_uid)).fetchone():
            return True
    return False


def info_media(c, oid, viewer_uid=None, admin=False):
    migrasi(c)
    row = c.execute(
        "SELECT s.uid,s.filename,s.mime,s.size_bytes FROM stored_assets s "
        "WHERE s.oid=?", (oid,)).fetchone()
    if not row:
        return None
    publik = bool(c.execute(
        "SELECT 1 FROM web_posts WHERE oid=? AND status='published'",
        (oid,)).fetchone())
    if not admin and not publik and viewer_uid != row[0] and \
            not _bahan_formula_boleh_dibuka(c, oid, viewer_uid):
        return None
    path = os.path.join(STORAGE_DIR, os.path.basename(row[1]))
    if not os.path.isfile(path):
        return None
    return {"path": path, "mime": row[2] or "application/octet-stream",
            "size_bytes": int(row[3] or os.path.getsize(path)),
            "filename": os.path.basename(row[1]), "publik": publik}


# --- Downloader platform (TikTok / Reels; YouTube nonaktif sementara) --
# Hanya tautan video publik milik pengguna/berizin. Server tidak memakai
# cookies, akun login, token, atau cara lain untuk melewati konten
# privat, paywall/DRM, pembatasan umur/wilayah, maupun watermark.
# YouTube menolak alamat server ini (termasuk setelah --force-ipv4) dan
# meminta verifikasi login khusus, jadi platform itu ditandai sementara
# tidak tersedia di UI/bot/API dan tidak dicoba sama sekali. Platform
# lain tetap jalan. Hapus entri "youtube" di bawah untuk mengaktifkan
# lagi bila alamat server sudah diterima YouTube.
_PLATFORM_LABEL = {
    "tiktok": "TikTok",
    "youtube": "YouTube",
    "instagram": "Instagram Reels",
    "facebook": "Facebook Reels",
}
_PESAN_YOUTUBE_NONAKTIF = (
    "YouTube/Shorts sementara tidak tersedia di PIN MEDIA karena "
    "YouTube menolak alamat server kami dan meminta verifikasi login "
    "khusus. Kami tidak memakai cookies atau akun login untuk "
    "melewatinya. TikTok, Instagram Reels, Facebook Reels, dan tautan "
    "file media langsung tetap bisa dicoba. Untuk video YouTube "
    "milikmu, unduh dari YouTube Studio lalu unggah file-nya.")
_PLATFORM_NONAKTIF_SEMENTARA = {
    "youtube": _PESAN_YOUTUBE_NONAKTIF,
}


def pesan_platform_nonaktif(platform):
    """Pesan jujur bila platform downloader sedang nonaktif, else None."""
    return _PLATFORM_NONAKTIF_SEMENTARA.get(platform)
_PLATFORM_SEMAFOR = threading.BoundedSemaphore(2)
_BATAS_DURASI_PLATFORM = 20 * 60
_BATAS_PLATFORM_PER_JAM = 10


def deteksi_platform_downloader(url):
    """Kembalikan (platform, label, url_kanonis) atau None.

    None berarti bukan tautan platform yang didukung (mungkin file media
    langsung). Tautan platform dengan bentuk salah/prinsip berbahaya
    ditolak ValueError agar tidak diteruskan mentah ke yt-dlp.
    """
    url = str(url or "").strip()
    if not url or len(url) > 2048 or any(ch.isspace() for ch in url):
        return None
    u = urllib.parse.urlparse(url)
    host = (u.hostname or "").lower().rstrip(".")
    platform_hosts = {
        "tiktok": {"tiktok.com", "www.tiktok.com", "m.tiktok.com",
                   "vt.tiktok.com", "vm.tiktok.com"},
        "youtube": {"youtube.com", "www.youtube.com", "m.youtube.com",
                    "music.youtube.com", "youtu.be", "www.youtu.be"},
        "instagram": {"instagram.com", "www.instagram.com",
                      "m.instagram.com"},
        "facebook": {"facebook.com", "www.facebook.com", "m.facebook.com",
                     "web.facebook.com", "fb.watch", "www.fb.watch"},
    }
    platform = next((k for k, hosts in platform_hosts.items()
                     if host in hosts), None)
    if not platform:
        # Subdomain YouTube lain tetap dijawab status nonaktifnya.
        if any(host == d or host.endswith("." + d)
               for d in ("youtube.com", "youtu.be")):
            raise ValueError(_PESAN_YOUTUBE_NONAKTIF)
        # Subdomain platform lain tidak dipercaya sebagai tautan video.
        if any(host == d or host.endswith("." + d)
               for d in ("tiktok.com", "instagram.com",
                         "facebook.com", "fb.watch")):
            raise ValueError("Tautan platform tidak didukung.")
        return None
    if u.scheme != "https" or u.username or u.password or u.port not in (None, 443):
        raise ValueError("Tautan harus HTTPS publik tanpa kredensial.")
    pesan_nonaktif = pesan_platform_nonaktif(platform)
    if pesan_nonaktif:
        # Ditolak sebelum bentuk tautan/yt-dlp: tidak ada percobaan
        # unduh, cookies, atau login untuk platform nonaktif.
        raise ValueError(pesan_nonaktif)
    path = urllib.parse.unquote(u.path or "/")
    q = urllib.parse.parse_qs(u.query)
    kanonis = None
    if platform == "tiktok":
        m = re.fullmatch(r"/(@[A-Za-z0-9._-]{1,64})/video/(\d{5,30})/?", path)
        if m:
            kanonis = f"https://www.tiktok.com/{m.group(1)}/video/{m.group(2)}"
        else:
            m = re.fullmatch(r"/(?:t/)?([A-Za-z0-9_-]{5,40})/?", path)
            if host in ("vt.tiktok.com", "vm.tiktok.com") and m:
                kanonis = f"https://{host}/{m.group(1)}/"
            elif host in ("tiktok.com", "www.tiktok.com", "m.tiktok.com"):
                m = re.fullmatch(r"/t/([A-Za-z0-9_-]{5,40})/?", path)
                if m:
                    kanonis = f"https://www.tiktok.com/t/{m.group(1)}/"
    elif platform == "youtube":
        vid = None
        if host.endswith("youtu.be"):
            m = re.fullmatch(r"/([A-Za-z0-9_-]{6,20})/?", path)
            vid = m.group(1) if m else None
        elif path.rstrip("/") == "/watch":
            vid = (q.get("v") or [None])[0]
            if vid and not re.fullmatch(r"[A-Za-z0-9_-]{6,20}", vid):
                vid = None
        else:
            m = re.fullmatch(r"/(?:shorts|embed)/([A-Za-z0-9_-]{6,20})/?", path)
            vid = m.group(1) if m else None
        if vid:
            kanonis = f"https://www.youtube.com/watch?v={vid}"
    elif platform == "instagram":
        m = re.fullmatch(r"/reels?/([A-Za-z0-9_-]{5,40})/?", path)
        if m:
            kanonis = f"https://www.instagram.com/reel/{m.group(1)}/"
    elif platform == "facebook":
        if host.endswith("fb.watch"):
            m = re.fullmatch(r"/([A-Za-z0-9_-]{5,60})/?", path)
            if m:
                kanonis = f"https://fb.watch/{m.group(1)}/"
        else:
            m = re.fullmatch(r"/reel/(\d{5,30})/?", path)
            if m:
                kanonis = f"https://www.facebook.com/reel/{m.group(1)}/"
            else:
                m = re.fullmatch(r"/share/[rv]/([A-Za-z0-9_-]{5,60})/?", path)
                if m:
                    kanonis = ("https://www.facebook.com/share/r/"
                               f"{m.group(1)}/")
    if not kanonis:
        raise ValueError(
            "Tautan harus video TikTok, Instagram Reels, atau Facebook "
            "Reels publik. YouTube/Shorts sementara tidak tersedia. "
            "Playlist, profil, live, dan halaman lain tidak didukung.")
    return platform, _PLATFORM_LABEL[platform], kanonis


def _pesan_gagal_platform(teks):
    rendah = str(teks or "").lower()
    if "not a bot" in rendah or "confirm you" in rendah:
        return _PESAN_YOUTUBE_NONAKTIF
    if any(x in rendah for x in (
            "private", "login required", "sign in", "cookies",
            "age-restricted", "age restricted", "confirm your age",
            "members-only", "premium", "drm", "not available in your country",
            "geo", "blocked in your country")):
        return ("Video tidak bisa diunduh tanpa login/izin khusus. "
                "PIN MEDIA tidak melewati konten privat, DRM, paywall, "
                "atau pembatasan platform.")
    if "video unavailable" in rendah or "not found" in rendah or "404" in rendah:
        return "Video tidak ditemukan atau sudah tidak publik."
    if "429" in rendah or "too many requests" in rendah:
        return "Platform sedang membatasi unduhan. Coba lagi nanti."
    return ("Gagal mengunduh dari platform. Pastikan tautan publik, "
            "benar, dan video milikmu/berizin.")


_DOWNLOADER_RESOLVER_VERSION = "2026-12-18.2"
_DOWNLOADER_STATUS_CACHE = {"waktu": 0, "data": None}
_DOWNLOADER_STATUS_LOCK = threading.Lock()


class DownloaderTidakTersedia(ValueError):
    """Error aman untuk user; kode membantu admin membedakan penyebab."""

    def __init__(self, kode):
        self.kode = kode
        super().__init__(
            "Downloader platform belum tersedia di server "
            f"(kode {kode}). Admin dapat melihat diagnostik Downloader "
            "di Admin > Ringkasan.")


def _nilai_env_ytdlp():
    nilai = str(os.environ.get("YT_DLP_BIN") or "").strip().strip("\ufeff")
    if len(nilai) >= 2 and nilai[0] == nilai[-1] and nilai[0] in "\"'":
        nilai = nilai[1:-1].strip()
    return nilai


def _biner_dapat_dijalankan(path):
    return bool(path and os.path.isfile(path) and os.access(path, os.X_OK))


def _kandidat_env_ytdlp():
    """Kembalikan (terkonfigurasi, valid, kandidat|None).

    Nilai env yang salah tidak lagi memblokir Downloader: pemanggil
    tetap mencoba PATH/modul. Bentuk ``python -m yt_dlp`` yang eksplisit
    juga diterima, tetapi tidak pernah dijalankan lewat shell.
    """
    nilai = _nilai_env_ytdlp()
    if not nilai:
        return False, False, None
    bagian = nilai.split()
    if len(bagian) == 3 and bagian[1:] == ["-m", "yt_dlp"]:
        python = shutil.which(bagian[0]) or bagian[0]
        if _biner_dapat_dijalankan(python):
            return True, True, ("env-modul", [python, "-m", "yt_dlp"], {})
        return True, False, None
    if len(bagian) != 1:
        return True, False, None
    biner = shutil.which(nilai)
    if biner:
        return True, True, ("env", [biner], {})
    if _biner_dapat_dijalankan(nilai):
        return True, True, ("env", [nilai], {})
    return True, False, None


def _python_untuk_ytdlp():
    if sys.executable and _biner_dapat_dijalankan(sys.executable):
        return sys.executable
    return shutil.which("python3") or shutil.which("python")


def _modul_ytdlp_importable():
    try:
        return importlib.util.find_spec("yt_dlp") is not None
    except (ImportError, AttributeError, ValueError):
        return False


def _akar_paket_ytdlp():
    """Cari paket yt_dlp di lokasi site-packages yang terbatas.

    Ini menangani startup yang memasang requirements memakai Python
    minor berbeda dari proses web. Hanya folder paket baku di prefix,
    user-site, virtualenv aplikasi, dan sys.path yang diperiksa; tidak
    ada pemindaian filesystem umum dan tidak ada kode yang diunduh.
    """
    pola = []
    for prefix in (sys.prefix, sys.base_prefix):
        if prefix:
            pola.append(os.path.join(prefix, "lib", "python*",
                                     "site-packages"))
    user_base = getattr(site, "USER_BASE", "") or ""
    if user_base:
        pola.append(os.path.join(user_base, "lib", "python*",
                                 "site-packages"))
    pola.extend([
        os.path.join(os.path.expanduser("~"), ".local", "lib", "python*",
                     "site-packages"),
        os.path.join(FOLDER, ".venv", "lib", "python*", "site-packages"),
        os.path.join(FOLDER, "venv", "lib", "python*", "site-packages"),
    ])
    akar = []
    try:
        akar.extend(site.getsitepackages())
    except Exception:
        pass
    try:
        akar.append(site.getusersitepackages())
    except Exception:
        pass
    akar.extend(x for x in sys.path if x and os.path.isabs(x))
    for item in pola:
        akar.extend(glob.glob(item))

    versi_ini = f"python{sys.version_info.major}.{sys.version_info.minor}"
    hasil, terlihat = [], set()
    for root in akar:
        try:
            root = os.path.abspath(root)
        except Exception:
            continue
        if root in terlihat:
            continue
        terlihat.add(root)
        paket = os.path.join(root, "yt_dlp")
        if (os.path.isfile(os.path.join(paket, "__main__.py")) or
                os.path.isfile(os.path.join(paket, "__init__.py"))):
            hasil.append(root)
    hasil.sort(key=lambda x: (versi_ini not in x, x), reverse=False)
    # Versi Python proses ini didahulukan; sisanya urutan stabil.
    hasil.sort(key=lambda x: versi_ini not in x)
    return hasil[:4]


def _info_kandidat_ytdlp():
    env_terkonfigurasi, env_valid, kandidat_env = _kandidat_env_ytdlp()
    kandidat, terlihat = [], set()

    def tambah(label, perintah, env_tambahan=None):
        if not perintah:
            return
        env_tambahan = dict(env_tambahan or {})
        kunci = (tuple(perintah), env_tambahan.get("PYTHONPATH", ""))
        if kunci in terlihat:
            return
        terlihat.add(kunci)
        kandidat.append((label, list(perintah), env_tambahan))

    if kandidat_env:
        tambah(*kandidat_env)
    biner_path = shutil.which("yt-dlp")
    if biner_path:
        tambah("path", [biner_path])

    folder_script = []
    try:
        folder_script.append(sysconfig.get_path("scripts"))
    except Exception:
        pass
    if sys.executable:
        folder_script.append(os.path.dirname(os.path.abspath(sys.executable)))
    user_base = getattr(site, "USER_BASE", "") or ""
    if user_base:
        folder_script.append(os.path.join(user_base, "bin"))
    folder_script.extend([
        os.path.join(os.path.expanduser("~"), ".local", "bin"),
        os.path.join(FOLDER, ".venv", "bin"),
        os.path.join(FOLDER, "venv", "bin"),
        "/usr/local/bin", "/usr/bin",
    ])
    for folder in folder_script:
        if folder:
            biner = os.path.join(folder, "yt-dlp")
            if _biner_dapat_dijalankan(biner):
                tambah("script", [biner])

    python = _python_untuk_ytdlp()
    modul_importable = _modul_ytdlp_importable()
    if python and modul_importable:
        tambah("modul", [python, "-m", "yt_dlp"])
    akar_paket = _akar_paket_ytdlp()
    if python:
        for root in akar_paket:
            env_tambahan = {"PYTHONPATH": root}
            if os.environ.get("PYTHONPATH"):
                env_tambahan["PYTHONPATH"] += os.pathsep + os.environ["PYTHONPATH"]
            tambah("paket", [python, "-m", "yt_dlp"], env_tambahan)

    return {
        "kandidat": kandidat[:10],
        "env_terkonfigurasi": env_terkonfigurasi,
        "env_valid": env_valid,
        "path_ada": bool(biner_path),
        "script_ada": any(x[0] == "script" for x in kandidat),
        "modul_importable": modul_importable,
        "paket_ditemukan": bool(akar_paket),
        "python_ada": bool(python),
    }


def _kode_downloader(info, percobaan_gagal):
    if percobaan_gagal:
        return "DL-GAGAL-JALAN"
    if info["env_terkonfigurasi"] and not info["env_valid"]:
        return "DL-ENV-TIDAK-VALID"
    return "DL-TIDAK-DITEMUKAN"


def _perintah_ytdlp():
    """Kandidat pertama untuk kompatibilitas; jalur utama mencoba semua."""
    info = _info_kandidat_ytdlp()
    if info["kandidat"]:
        return info["kandidat"][0][1]
    raise DownloaderTidakTersedia(_kode_downloader(info, []))


def status_downloader_admin(paksa=False):
    """Diagnostik aman khusus Admin; tanpa path/env value/secret.

    Probe ``--version`` membuktikan kandidat benar-benar bisa start,
    bukan sekadar file/modul terlihat. Hasil di-cache 60 detik agar
    membuka Admin tidak menjalankan subprocess berulang-ulang.
    """
    kini = time.time()
    with _DOWNLOADER_STATUS_LOCK:
        cache = _DOWNLOADER_STATUS_CACHE
        if (not paksa and cache["data"] is not None and
                kini - cache["waktu"] < 60):
            return dict(cache["data"])

    info = _info_kandidat_ytdlp()
    metode = None
    versi = None
    gagal = []
    for label, perintah, env_tambahan in info["kandidat"]:
        env = dict(os.environ)
        env.update(env_tambahan)
        try:
            run = subprocess.run(
                [*perintah, "--no-config", "--no-update", "--version"],
                capture_output=True, text=True, timeout=4, env=env)
        except (OSError, subprocess.TimeoutExpired):
            gagal.append(label)
            continue
        keluaran = " ".join(str(run.stdout or "").split())
        if run.returncode == 0 and keluaran:
            metode = label
            versi = re.sub(r"[^A-Za-z0-9._+-]", "", keluaran.split()[0])[:32]
            break
        gagal.append(label)

    siap = metode is not None
    kode = "OK" if siap else _kode_downloader(info, gagal)
    peringatan = ""
    if info["env_terkonfigurasi"] and not info["env_valid"]:
        peringatan = ("YT_DLP_BIN terisi tetapi tidak valid; "
                      "fallback lain dipakai." if siap else
                      "YT_DLP_BIN terisi tetapi tidak valid.")
    elif not siap and info["paket_ditemukan"]:
        peringatan = ("Paket yt_dlp ditemukan, tetapi belum bisa "
                      "dijalankan oleh Python proses web.")
    elif not siap:
        peringatan = ("yt-dlp tidak ditemukan sebagai executable, modul, "
                      "atau paket site-packages.")
    try:
        fitur_mtime = int(os.path.getmtime(__file__))
    except OSError:
        fitur_mtime = None
    data = {
        "siap": siap,
        "kode": kode,
        "metode": metode,
        "versi": versi,
        "resolver_version": _DOWNLOADER_RESOLVER_VERSION,
        "fitur_mtime": fitur_mtime,
        "python": ".".join(str(x) for x in sys.version_info[:3]),
        "python_ada": info["python_ada"],
        "env_terkonfigurasi": info["env_terkonfigurasi"],
        "env_valid": info["env_valid"],
        "path_ada": info["path_ada"],
        "script_ada": info["script_ada"],
        "modul_importable": info["modul_importable"],
        "paket_ditemukan": info["paket_ditemukan"],
        "ffmpeg_ada": bool(shutil.which("ffmpeg")),
        "js_runtime": (_argumen_runtime_js()[1].split(":", 1)[0]
                       if _argumen_runtime_js() else None),
        "kandidat_gagal": gagal,
        "peringatan": peringatan,
        "platform_aktif": [p for p in _PLATFORM_LABEL
                           if p not in _PLATFORM_NONAKTIF_SEMENTARA],
        "platform_nonaktif": sorted(_PLATFORM_NONAKTIF_SEMENTARA),
    }
    with _DOWNLOADER_STATUS_LOCK:
        _DOWNLOADER_STATUS_CACHE.update({"waktu": kini, "data": dict(data)})
    return data


def _argumen_runtime_js():
    """Aktifkan runtime JS lokal bila ada; YouTube modern memerlukannya."""
    for nama, biner in (("deno", "deno"), ("node", "node"),
                        ("quickjs", "qjs"), ("quickjs", "quickjs"),
                        ("bun", "bun")):
        path = shutil.which(biner)
        if path:
            return ["--js-runtimes", f"{nama}:{path}"]
    return []


def _kegagalan_start_ytdlp(run):
    teks = f"{run.stderr or ''}\n{run.stdout or ''}".lower()
    return (
        run.returncode in (126, 127) or
        "no module named yt_dlp" in teks or
        "exec format error" in teks or
        "cannot execute" in teks or
        "permission denied" in teks or
        "interpreter" in teks and "not found" in teks)


def _jalankan_ytdlp(argumen, timeout):
    info = _info_kandidat_ytdlp()
    gagal = []
    for label, perintah, env_tambahan in info["kandidat"]:
        env = dict(os.environ)
        env.update(env_tambahan)
        try:
            run = subprocess.run(
                [*perintah, "--no-config", "--no-playlist", "--no-warnings",
                 "--no-update", "--force-ipv4", *_argumen_runtime_js(),
                 "--socket-timeout", "30", "--retries", "2",
                 "--fragment-retries", "2", *argumen],
                capture_output=True, text=True, timeout=timeout, env=env)
        except subprocess.TimeoutExpired:
            raise ValueError("Unduhan melewati batas waktu. Coba lagi nanti.")
        except OSError:
            gagal.append(label)
            continue
        if _kegagalan_start_ytdlp(run):
            gagal.append(label)
            continue
        return run
    raise DownloaderTidakTersedia(_kode_downloader(info, gagal))

def unduh_platform_data(url, batas_bytes=None):
    """Unduh satu video platform publik; kembalikan data/mime/metadata."""
    terdeteksi = deteksi_platform_downloader(url)
    if not terdeteksi:
        raise ValueError("Tautan platform tidak didukung.")
    platform, label, kanonis = terdeteksi
    batas = min(int(batas_bytes or _BATAS_MEDIA["video"]),
                _BATAS_MEDIA["video"])
    if not _PLATFORM_SEMAFOR.acquire(timeout=10):
        raise ValueError("Downloader sedang sibuk. Coba lagi sebentar.")
    try:
        meta_run = _jalankan_ytdlp(
            ["--dump-single-json", "--skip-download", "--", kanonis], 90)
        if meta_run.returncode != 0:
            raise ValueError(_pesan_gagal_platform(
                meta_run.stderr or meta_run.stdout))
        try:
            meta = json.loads(meta_run.stdout or "{}")
        except Exception:
            raise ValueError("Metadata video tidak valid.")
        if meta.get("entries"):
            raise ValueError("Playlist tidak didukung; kirim satu video.")
        if meta.get("is_live") or meta.get("live_status") in (
                "is_live", "is_upcoming"):
            raise ValueError("Live/upcoming tidak didukung.")
        if str(meta.get("availability") or "").lower() in (
                "private", "premium_only", "subscriber_only", "needs_auth"):
            raise ValueError(
                "Video privat/berbayar tidak didukung dan tidak dilewati.")
        durasi = meta.get("duration")
        try:
            durasi = float(durasi) if durasi is not None else None
        except Exception:
            durasi = None
        if durasi and durasi > _BATAS_DURASI_PLATFORM:
            raise ValueError("Durasi maksimal downloader 20 menit.")
        webpage = meta.get("webpage_url") or meta.get("original_url")
        if webpage:
            try:
                tujuan = deteksi_platform_downloader(webpage)
            except ValueError:
                tujuan = None
            if not tujuan or tujuan[0] != platform:
                raise ValueError("Tautan mengarah ke platform lain.")
            kanonis = tujuan[2]
        judul_meta = " ".join(str(meta.get("title") or "").split())[:160]
        with tempfile.TemporaryDirectory(prefix="pinmedia-dl-") as folder:
            pola = os.path.join(folder, "video.%(ext)s")
            if shutil.which("ffmpeg"):
                format_args = [
                    "-f",
                    "bv*[height<=1080]+ba/"
                    "best[height<=1080][ext=mp4]/best[height<=1080]/best",
                    "--merge-output-format", "mp4",
                ]
            else:
                format_args = [
                    "-f",
                    "best[height<=1080][ext=mp4]/"
                    "best[height<=1080]/best",
                ]
            run = _jalankan_ytdlp(
                [*format_args,
                 "--max-filesize", str(batas),
                 "--restrict-filenames", "-o", pola, "--", kanonis], 300)
            if run.returncode != 0:
                raise ValueError(_pesan_gagal_platform(
                    run.stderr or run.stdout))
            berkas = [os.path.join(folder, f) for f in os.listdir(folder)
                      if os.path.isfile(os.path.join(folder, f))]
            if len(berkas) != 1:
                raise ValueError("Hasil unduhan platform tidak valid.")
            if os.path.getsize(berkas[0]) > batas:
                raise ValueError(
                    f"File melewati batas {batas // (1024 * 1024)} MB.")
            with open(berkas[0], "rb") as fh:
                data = fh.read(batas + 1)
        if len(data) > batas:
            raise ValueError(f"File melewati batas {batas // (1024 * 1024)} MB.")
        mime = _sniff_media(data[:32])
        if not mime or not mime.startswith("video/"):
            raise ValueError("Hasil unduhan bukan file video yang didukung.")
        return data, mime, {
            "platform": platform, "label": label, "url": kanonis,
            "judul": judul_meta, "durasi": durasi,
        }
    finally:
        _PLATFORM_SEMAFOR.release()



def unduh_ke_aset(c, uid, url, judul="", hak=False, batas_bytes=None):
    migrasi(c)
    if not hak:
        return 400, {"error": "Centang pernyataan bahwa ini konten milikmu "
                              "atau kamu punya izin/hak mengunduhnya."}
    platform_info = None
    try:
        terdeteksi = deteksi_platform_downloader(url)
    except Exception as e:
        return 400, {"error": katalog.teks_tampil(e)}
    try:
        if terdeteksi:
            kini = int(time.time())
            try:
                jumlah = c.execute(
                    "SELECT COUNT(*) FROM orders WHERE uid=? AND "
                    "source LIKE 'downloader:%' AND dibuat>?",
                    (uid, kini - 3600)).fetchone()[0]
            except Exception:
                jumlah = 0
            if jumlah >= _BATAS_PLATFORM_PER_JAM:
                return 429, {"error": "Batas downloader platform "
                                      "10 video per jam tercapai."}
            data, mime, platform_info = unduh_platform_data(
                terdeteksi[2], batas_bytes=batas_bytes)
            url_sumber = platform_info["url"]
        else:
            data, mime = unduh_media_publik(url, blokir_platform=True)
            if batas_bytes and len(data) > int(batas_bytes):
                raise ValueError(
                    f"File melewati batas {int(batas_bytes)//(1024*1024)} MB.")
            url_sumber = str(url or "").strip()
    except Exception as e:
        return 400, {"error": katalog.teks_tampil(e) or "Media gagal diunduh."}
    jenis = {"image": "gambar", "video": "video", "audio": "musik"}[
        mime.split("/", 1)[0]]
    oid = "dl-" + uuid.uuid4().hex[:20]
    judul = " ".join(str(judul or "").split())[:160]
    if not judul and platform_info:
        judul = platform_info.get("judul") or ""
    if not judul:
        judul = (f"Video {platform_info['label']}" if platform_info
                 else "Media unduhan")
    kini = int(time.time())
    cbkey = ("downloader_" + platform_info["platform"]
             if platform_info else "downloader")
    sumber = ("downloader:" + platform_info["platform"]
              if platform_info else "downloader")
    try:
        tersimpan = _simpan_bytes(c, uid, oid, data, mime, url_sumber)
        c.execute(
            "INSERT INTO orders(oid,uid,chat,cbkey,harga,status,prompt,source,"
            "idem,jenis,dibuat,diperbarui,url) VALUES(?,?,?,?,0,'succeeded',?,"
            "?,?,?,?,?,?)",
            (oid, uid, uid, cbkey, judul, sumber,
             "downloader:" + oid, jenis, kini, kini, url_sumber))
        c.commit()
    except Exception as e:
        c.execute("DELETE FROM stored_assets WHERE oid=?", (oid,))
        c.commit()
        return 400, {"error": katalog.teks_tampil(e) or "Media gagal disimpan."}
    hasil = {"ok": True, "order_id": oid, "jenis": jenis,
             "judul": judul, **tersimpan}
    if platform_info:
        hasil.update({"platform": platform_info["platform"],
                      "platform_label": platform_info["label"],
                      "durasi": platform_info.get("durasi"),
                      "sumber_url": url_sumber})
    return 201, hasil


def simpan_avatar_cover(c, uid, jenis, data, mime):
    migrasi(c)
    if jenis not in ("avatar", "cover"):
        return 400, {"error": "Jenis gambar profil tidak valid."}
    if not mime.startswith("image/") or mime not in _MIME_EXT:
        return 400, {"error": "File harus gambar JPG/PNG/WEBP/GIF."}
    if len(data) > 5 * 1024 ** 2:
        return 413, {"error": "Gambar profil maksimal 5 MB."}
    os.makedirs(STORAGE_DIR, exist_ok=True)
    filename = f"{jenis}-{hashlib.sha256(str(uid).encode()).hexdigest()[:24]}.{_MIME_EXT[mime]}"
    tujuan = os.path.join(STORAGE_DIR, filename)
    tmp = tujuan + ".tmp-" + uuid.uuid4().hex
    with open(tmp, "wb") as f:
        f.write(data)
    os.chmod(tmp, 0o600)
    os.replace(tmp, tujuan)
    kolom = "avatar_path" if jenis == "avatar" else "cover_path"
    c.execute(
        f"INSERT INTO web_profiles(uid,{kolom},updated) VALUES(?,?,?) "
        f"ON CONFLICT(uid) DO UPDATE SET {kolom}=excluded.{kolom},"
        "updated=excluded.updated", (uid, filename, int(time.time())))
    c.commit()
    return 200, {"ok": True, "url": f"/media/{jenis}/{uid}"}


def info_avatar_cover(c, uid, jenis):
    migrasi(c)
    kolom = "avatar_path" if jenis == "avatar" else "cover_path"
    row = c.execute(f"SELECT {kolom} FROM web_profiles WHERE uid=?",
                    (uid,)).fetchone()
    if not row or not row[0]:
        return None
    path = os.path.join(STORAGE_DIR, os.path.basename(row[0]))
    if not os.path.isfile(path):
        return None
    ext = path.rsplit(".", 1)[-1].lower()
    mime = {v: k for k, v in _MIME_EXT.items()}.get(ext, "image/jpeg")
    return {"path": path, "mime": mime, "size_bytes": os.path.getsize(path),
            "filename": os.path.basename(path), "publik": True}


# ---------- Studio Karakter: karakter tersimpan ----------
#
# Karakter adalah identitas yang bisa dipakai ulang: foto referensi
# disimpan di storage PIN MEDIA (kuota paket) dan prompt identitasnya
# disimpan di DB. Hasil sheet/variasi adalah order generate biasa yang
# ditautkan ke karakter, jadi riwayat, refund, storage, posting,
# dan aset tetap memakai jalur yang sama dengan Studio Kreasi.

_KARAKTER_BATAS = 50


def _teks_karakter(nilai, maks):
    return " ".join(str(nilai or "").split())[:maks]


def prompt_identitas_karakter(data):
    """Prompt identitas stabil dari isian karakter (tanpa nama supplier)."""
    data = data or {}
    prompt = _teks_karakter(data.get("prompt"), 2000)
    if prompt:
        return prompt
    bagian = []
    nama = _teks_karakter(data.get("nama"), 80)
    peran = _teks_karakter(data.get("peran"), 160)
    ciri = _teks_karakter(data.get("ciri"), 600)
    gaya = _teks_karakter(data.get("gaya"), 240)
    outfit = _teks_karakter(data.get("outfit"), 300)
    latar = _teks_karakter(data.get("latar"), 300)
    if nama:
        bagian.append("Karakter bernama " + nama)
    if peran:
        bagian.append("peran: " + peran)
    if ciri:
        bagian.append("ciri identitas yang wajib konsisten: " + ciri)
    if gaya:
        bagian.append("gaya visual: " + gaya)
    if outfit:
        bagian.append("outfit khas: " + outfit)
    if latar:
        bagian.append("latar khas: " + latar)
    bagian.append(
        "wajah, bentuk wajah, warna kulit, rambut/hijab, dan ciri khas "
        "harus tetap sama di setiap hasil")
    return ", ".join(bagian)


def _data_karakter_bersih(data, lama=None):
    lama = lama or {}
    hasil = {}
    batas = {"nama": 80, "peran": 160, "ciri": 600, "gaya": 240,
             "outfit": 300, "latar": 300, "prompt": 2000}
    for kunci, maks in batas.items():
        nilai = data.get(kunci) if isinstance(data, dict) and kunci in data \
            else lama.get(kunci)
        hasil[kunci] = _teks_karakter(nilai, maks)
    if len(hasil["nama"]) < 2:
        hasil["nama"] = _teks_karakter(lama.get("nama"), 80) or "Karakter Baru"
    if not hasil["prompt"]:
        hasil["prompt"] = prompt_identitas_karakter(hasil)
    return hasil


def _serial_karakter(c, row):
    (cid, uid, nama, peran, ciri, gaya, outfit, latar, prompt,
     reference_oid, reference_media_id, cover_oid, created, updated) = row
    aset = []
    for r in c.execute(
            "SELECT a.oid,a.aksi,a.label,a.created,o.cbkey,o.harga,o.status,"
            "o.url,o.jenis,o.prompt,EXISTS(SELECT 1 FROM stored_assets st "
            "WHERE st.oid=o.oid) FROM web_character_assets a "
            "LEFT JOIN orders o ON o.oid=a.oid WHERE a.character_id=? "
            "ORDER BY a.created DESC LIMIT 60", (cid,)).fetchall():
        aset.append({
            "order_id": r[0], "aksi": r[1] or "generate",
            "label": r[2] or "Hasil karakter", "dibuat": r[3],
            "model_key": r[4], "harga": r[5], "status": r[6] or "dibuat",
            "url": ("/media/" + r[0] if r[10] else r[7])
                   if r[6] == "succeeded" else None,
            "jenis": r[8] or "gambar", "prompt": r[9] or "",
            "tersimpan_storage": bool(r[10]),
        })
    cover_url = None
    if cover_oid:
        ada_storage = c.execute(
            "SELECT 1 FROM stored_assets WHERE oid=?", (cover_oid,)).fetchone()
        if ada_storage:
            cover_url = "/media/" + urllib.parse.quote(cover_oid, safe="")
        else:
            row_order = c.execute(
                "SELECT url,status FROM orders WHERE oid=? AND uid=?",
                (cover_oid, uid)).fetchone()
            if row_order and row_order[1] == "succeeded":
                cover_url = row_order[0]
    reference_url = ("/media/" + urllib.parse.quote(reference_oid, safe="")
                     if reference_oid else None)
    return {
        "id": cid, "nama": nama, "peran": peran or "", "ciri": ciri or "",
        "gaya": gaya or "", "outfit": outfit or "", "latar": latar or "",
        "prompt": prompt or "", "reference_url": reference_url,
        "punya_foto": bool(reference_oid or reference_media_id),
        "cover_url": cover_url or reference_url,
        "cover_order_id": cover_oid, "aset": aset,
        "jumlah_aset": len(aset), "dibuat": created, "diperbarui": updated,
    }


_KARAKTER_SELECT = (
    "SELECT id,uid,nama,peran,ciri,gaya,outfit,latar,prompt,reference_oid,"
    "reference_media_id,cover_oid,created,updated FROM web_characters ")


def daftar_karakter(c, uid):
    migrasi(c)
    rows = c.execute(
        _KARAKTER_SELECT + "WHERE uid=? ORDER BY updated DESC LIMIT ?",
        (uid, _KARAKTER_BATAS)).fetchall()
    return [_serial_karakter(c, r) for r in rows]


def ambil_karakter(c, uid, character_id):
    migrasi(c)
    row = c.execute(
        _KARAKTER_SELECT + "WHERE id=? AND uid=?",
        (str(character_id or ""), uid)).fetchone()
    return _serial_karakter(c, row) if row else None


def _baris_karakter(c, uid, character_id):
    migrasi(c)
    return c.execute(
        _KARAKTER_SELECT + "WHERE id=? AND uid=?",
        (str(character_id or ""), uid)).fetchone()


def buat_karakter(c, uid, data, reference_oid=None, reference_media_id=None):
    migrasi(c)
    jumlah = c.execute(
        "SELECT COUNT(*) FROM web_characters WHERE uid=?", (uid,)).fetchone()[0]
    if jumlah >= _KARAKTER_BATAS:
        return 400, {"error": f"Maksimal {_KARAKTER_BATAS} karakter tersimpan. "
                              "Hapus karakter lama dulu."}
    bersih = _data_karakter_bersih(data or {})
    cid = "kar-" + uuid.uuid4().hex[:20]
    kini = int(time.time())
    c.execute(
        "INSERT INTO web_characters(id,uid,nama,peran,ciri,gaya,outfit,latar,"
        "prompt,reference_oid,reference_media_id,cover_oid,created,updated) "
        "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (cid, uid, bersih["nama"], bersih["peran"], bersih["ciri"],
         bersih["gaya"], bersih["outfit"], bersih["latar"], bersih["prompt"],
         reference_oid, reference_media_id, None, kini, kini))
    c.commit()
    return 201, {"ok": True, "karakter": ambil_karakter(c, uid, cid)}


def ubah_karakter(c, uid, character_id, data):
    row = _baris_karakter(c, uid, character_id)
    if not row:
        return 404, {"error": "Karakter tidak ditemukan."}
    lama = {"nama": row[2], "peran": row[3], "ciri": row[4],
            "gaya": row[5], "outfit": row[6], "latar": row[7],
            "prompt": row[8]}
    bersih = _data_karakter_bersih(data or {}, lama)
    c.execute(
        "UPDATE web_characters SET nama=?,peran=?,ciri=?,gaya=?,outfit=?,"
        "latar=?,prompt=?,updated=? WHERE id=? AND uid=?",
        (bersih["nama"], bersih["peran"], bersih["ciri"], bersih["gaya"],
         bersih["outfit"], bersih["latar"], bersih["prompt"],
         int(time.time()), row[0], uid))
    c.commit()
    return 200, {"ok": True, "karakter": ambil_karakter(c, uid, row[0])}


def hapus_karakter(c, uid, character_id):
    row = _baris_karakter(c, uid, character_id)
    if not row:
        return 404, {"error": "Karakter tidak ditemukan."}
    # Order/aset generate tidak dihapus; hanya tautan karakter dilepas.
    c.execute("DELETE FROM web_character_assets WHERE character_id=?", (row[0],))
    c.execute("DELETE FROM web_characters WHERE id=? AND uid=?", (row[0], uid))
    c.commit()
    return 200, {"ok": True, "id": row[0]}


def set_cover_karakter(c, uid, character_id, oid):
    row = _baris_karakter(c, uid, character_id)
    if not row:
        return 404, {"error": "Karakter tidak ditemukan."}
    ada = c.execute(
        "SELECT 1 FROM orders WHERE oid=? AND uid=? AND status='succeeded' "
        "AND (jenis='gambar' OR jenis IS NULL)", (str(oid or ""), uid)).fetchone()
    if not ada:
        return 404, {"error": "Hasil gambar berhasil tidak ditemukan."}
    c.execute(
        "UPDATE web_characters SET cover_oid=?,updated=? WHERE id=? AND uid=?",
        (str(oid), int(time.time()), row[0], uid))
    c.commit()
    return 200, {"ok": True, "karakter": ambil_karakter(c, uid, row[0])}


def tautkan_aset_karakter(c, uid, character_id, order_ids, aksi, label):
    row = _baris_karakter(c, uid, character_id)
    if not row:
        return False
    kini = int(time.time())
    for oid in order_ids or []:
        c.execute(
            "INSERT OR IGNORE INTO web_character_assets"
            "(character_id,oid,aksi,label,created) VALUES(?,?,?,?,?)",
            (row[0], str(oid), _teks_karakter(aksi, 40),
             _teks_karakter(label, 120), kini))
    c.execute("UPDATE web_characters SET updated=? WHERE id=?", (kini, row[0]))
    c.commit()
    return True


def simpan_foto_referensi_karakter(c, uid, data, mime):
    """Simpan foto karakter ke storage PIN MEDIA (kuota paket berlaku)."""
    if mime not in ("image/jpeg", "image/png", "image/webp"):
        raise ValueError("Foto karakter harus JPG, PNG, atau WEBP.")
    if not data or len(data) > _BATAS_MEDIA["image"]:
        raise ValueError("Foto karakter maksimal 20 MB.")
    oid = "karref-" + uuid.uuid4().hex[:20]
    _simpan_bytes(c, uid, oid, data, mime, "upload-karakter")
    return oid


def bytes_referensi_karakter(c, uid, character_id):
    """Bytes foto terbaik karakter untuk diunggah ulang sebagai acuan.

    Cover hasil generate didahulukan, lalu foto referensi awal. Return
    (data, nama_file, mime) atau None bila belum ada foto lokal.
    """
    row = _baris_karakter(c, uid, character_id)
    if not row:
        return None
    for oid in (row[11], row[9]):
        if not oid:
            continue
        info = info_media(c, oid, uid)
        if not info:
            continue
        try:
            with open(info["path"], "rb") as f:
                data = f.read()
        except OSError:
            continue
        if data:
            return data, "karakter-" + row[0] + "." + _MIME_EXT.get(
                info["mime"], "jpg"), info["mime"]
    return None


def media_id_referensi_karakter(c, uid, character_id):
    row = _baris_karakter(c, uid, character_id)
    return row[10] if row else None


def simpan_media_id_karakter(c, uid, character_id, media_id):
    if not media_id:
        return
    c.execute(
        "UPDATE web_characters SET reference_media_id=?,updated=? "
        "WHERE id=? AND uid=?",
        (str(media_id)[:200], int(time.time()), str(character_id), uid))
    c.commit()


def set_foto_karakter(c, uid, character_id, reference_oid, reference_media_id=None):
    row = _baris_karakter(c, uid, character_id)
    if not row:
        return 404, {"error": "Karakter tidak ditemukan."}
    c.execute(
        "UPDATE web_characters SET reference_oid=?,reference_media_id=?,"
        "updated=? WHERE id=? AND uid=?",
        (reference_oid, reference_media_id, int(time.time()), row[0], uid))
    c.commit()
    return 200, {"ok": True, "karakter": ambil_karakter(c, uid, row[0])}


# ---------- Developer webhook ----------
WEBHOOK_EVENTS = ("order.succeeded", "order.failed")
WEBHOOK_RETRY_DETIK = (10, 60, 300, 1800, 7200, 21600, 43200)


def _webhook_events_bersih(nilai):
    if nilai in (None, ""):
        return list(WEBHOOK_EVENTS), None
    if isinstance(nilai, str):
        nilai = [x.strip() for x in nilai.split(",") if x.strip()]
    if not isinstance(nilai, list) or not nilai:
        return None, "events webhook tidak valid."
    hasil = []
    for event in nilai:
        event = str(event or "").strip()
        if event not in WEBHOOK_EVENTS:
            return None, f"Event webhook tidak didukung: {event[:64]}"
        if event not in hasil:
            hasil.append(event)
    return hasil, None


def daftar_webhook(c, uid):
    migrasi(c)
    hasil = []
    for r in c.execute(
            "SELECT id,url,events,aktif,created,last_status,last_error,"
            "last_sent FROM web_webhooks WHERE uid=? ORDER BY id DESC",
            (uid,)):
        try:
            events = json.loads(r[2] or "[]")
        except Exception:
            events = []
        hasil.append({
            "id": r[0], "url": r[1],
            "events": events if isinstance(events, list) else [],
            "aktif": bool(r[3]), "dibuat": r[4],
            "status_terakhir": r[5], "error_terakhir": r[6],
            "terakhir_dikirim": r[7]})
    return hasil


def buat_webhook(c, uid, url, events=None):
    """Buat webhook HTTPS publik. Secret hanya tampil sekali."""
    migrasi(c)
    try:
        url = _validasi_url_publik(url)
    except ValueError as e:
        return 400, {"error": katalog.teks_tampil(e)}
    events, error = _webhook_events_bersih(events)
    if error:
        return 400, {"error": error}
    aktif = c.execute(
        "SELECT COUNT(*) FROM web_webhooks WHERE uid=? AND aktif=1",
        (uid,)).fetchone()[0]
    if aktif >= 5:
        return 409, {"error": "Maksimal 5 webhook aktif."}
    secret = "whsec_" + secrets.token_urlsafe(32)
    cur = c.execute(
        "INSERT INTO web_webhooks(uid,url,secret,events,aktif,created) "
        "VALUES(?,?,?,?,1,?)",
        (uid, url, secret, json.dumps(events), int(time.time())))
    c.commit()
    return 201, {"ok": True, "id": cur.lastrowid, "url": url,
                 "events": events, "secret": secret,
                 "peringatan": "Simpan secret sekarang; tidak ditampilkan lagi. "
                               "Verifikasi header X-Pinmedia-Signature."}


def cabut_webhook(c, uid, webhook_id):
    migrasi(c)
    cur = c.execute(
        "UPDATE web_webhooks SET aktif=0 WHERE id=? AND uid=? AND aktif=1",
        (webhook_id, uid))
    c.commit()
    if not cur.rowcount:
        return 404, {"error": "Webhook aktif tidak ditemukan."}
    return 200, {"ok": True, "id": webhook_id, "aktif": False}


def antre_webhook_order(c, uid, hasil):
    """Antrekan delivery terminal tepat sekali per webhook/event/order."""
    migrasi(c)
    status = str((hasil or {}).get("status") or "")
    event = {"succeeded": "order.succeeded",
             "failed": "order.failed"}.get(status)
    oid = str((hasil or {}).get("order_id") or "")
    if not event or not oid:
        return []
    kini = int(time.time())
    delivery_ids = []
    for webhook_id, events_json in c.execute(
            "SELECT id,events FROM web_webhooks WHERE uid=? AND aktif=1",
            (uid,)).fetchall():
        try:
            events = json.loads(events_json or "[]")
        except Exception:
            events = []
        if event not in events:
            continue
        delivery_id = "whd_" + uuid.uuid4().hex
        payload = {
            "id": delivery_id, "event": event, "created": kini,
            "data": {
                "order_id": oid, "status": status,
                "model_key": hasil.get("model_key"),
                "jenis": hasil.get("jenis"),
                "harga": hasil.get("harga"),
                "url": hasil.get("url") if status == "succeeded" else None,
            }}
        cur = c.execute(
            "INSERT OR IGNORE INTO web_webhook_deliveries"
            "(id,webhook_id,uid,event,oid,payload,status,attempts,"
            "next_attempt,created,updated) "
            "VALUES(?,?,?,?,?,?,'pending',0,?,?,?)",
            (delivery_id, webhook_id, uid, event, oid,
             json.dumps(payload), kini, kini, kini))
        if cur.rowcount:
            delivery_ids.append(delivery_id)
    c.commit()
    return delivery_ids


def antre_webhook_test(c, uid, webhook_id):
    migrasi(c)
    row = c.execute(
        "SELECT id FROM web_webhooks WHERE id=? AND uid=? AND aktif=1",
        (webhook_id, uid)).fetchone()
    if not row:
        return 404, {"error": "Webhook aktif tidak ditemukan."}
    kini = int(time.time())
    delivery_id = "whd_" + uuid.uuid4().hex
    payload = {"id": delivery_id, "event": "webhook.test",
               "created": kini, "data": {"ok": True}}
    c.execute(
        "INSERT INTO web_webhook_deliveries"
        "(id,webhook_id,uid,event,oid,payload,status,attempts,"
        "next_attempt,created,updated) "
        "VALUES(?,?,?,'webhook.test',?,?,'pending',0,?,?,?)",
        (delivery_id, webhook_id, uid, "test-" + delivery_id,
         json.dumps(payload), kini, kini, kini))
    c.commit()
    return 202, {"ok": True, "delivery_id": delivery_id}


class _RedirectTolak(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(
            newurl, code, "redirect webhook tidak diikuti", headers, fp)


def kirim_webhook_delivery(c, delivery_id, opener=None):
    """Kirim satu delivery yang jatuh tempo; retry terjadwal di DB."""
    migrasi(c)
    kini = int(time.time())
    c.execute("BEGIN IMMEDIATE")
    try:
        row = c.execute(
            "SELECT d.webhook_id,d.event,d.payload,d.attempts,w.url,w.secret "
            "FROM web_webhook_deliveries d "
            "JOIN web_webhooks w ON w.id=d.webhook_id "
            "WHERE d.id=? AND d.status='pending' AND d.next_attempt<=? "
            "AND w.aktif=1", (delivery_id, kini)).fetchone()
        if not row:
            c.execute("COMMIT")
            return False
        webhook_id, event, payload, attempts, url, secret = row
        attempts = int(attempts or 0) + 1
        c.execute(
            "UPDATE web_webhook_deliveries SET status='sending',"
            "attempts=?,updated=? WHERE id=?",
            (attempts, kini, delivery_id))
        c.execute("COMMIT")
    except Exception:
        try:
            c.execute("ROLLBACK")
        except Exception:
            pass
        raise
    body = str(payload or "{}").encode()
    timestamp = str(int(time.time()))
    tanda = hmac.new(
        str(secret).encode(), timestamp.encode() + b"." + body,
        hashlib.sha256).hexdigest()
    req = urllib.request.Request(
        url, data=body, method="POST", headers={
            "Content-Type": "application/json",
            "User-Agent": "PIN-MEDIA-Webhook/1.0",
            "X-Pinmedia-Event": event,
            "X-Pinmedia-Delivery": delivery_id,
            "X-Pinmedia-Timestamp": timestamp,
            "X-Pinmedia-Signature": "sha256=" + tanda,
        })
    status_http, error = None, ""
    try:
        _validasi_url_publik(url)
        pembuka = opener or urllib.request.build_opener(_RedirectTolak())
        with pembuka.open(req, timeout=10) as resp:
            status_http = int(resp.status)
            resp.read(4096)
        if not 200 <= status_http < 300:
            error = f"HTTP {status_http}"
    except urllib.error.HTTPError as e:
        status_http, error = int(e.code), f"HTTP {e.code}"
    except Exception as e:
        error = type(e).__name__ + ": " + str(e)[:200]
    kini = int(time.time())
    if status_http and 200 <= status_http < 300 and not error:
        c.execute(
            "UPDATE web_webhook_deliveries SET status='delivered',"
            "last_status=?,last_error=NULL,updated=? WHERE id=?",
            (status_http, kini, delivery_id))
    elif attempts > len(WEBHOOK_RETRY_DETIK):
        c.execute(
            "UPDATE web_webhook_deliveries SET status='failed',"
            "last_status=?,last_error=?,updated=? WHERE id=?",
            (status_http, error[:300], kini, delivery_id))
    else:
        jeda = WEBHOOK_RETRY_DETIK[attempts - 1]
        c.execute(
            "UPDATE web_webhook_deliveries SET status='pending',"
            "next_attempt=?,last_status=?,last_error=?,updated=? WHERE id=?",
            (kini + jeda, status_http, error[:300], kini, delivery_id))
    c.execute(
        "UPDATE web_webhooks SET last_status=?,last_error=?,last_sent=? "
        "WHERE id=?",
        (status_http, error[:300] or None, kini, webhook_id))
    c.commit()
    return True


def webhook_delivery_jatuh_tempo(c, batas=20):
    migrasi(c)
    # Delivery yang macet di sending >5 menit (proses mati) diantre ulang.
    kini = int(time.time())
    c.execute(
        "UPDATE web_webhook_deliveries SET status='pending',next_attempt=? "
        "WHERE status='sending' AND updated<?", (kini, kini - 300))
    c.commit()
    return [r[0] for r in c.execute(
        "SELECT id FROM web_webhook_deliveries WHERE status='pending' "
        "AND next_attempt<=? ORDER BY next_attempt LIMIT ?",
        (kini, max(1, min(int(batas or 20), 100))))]


# ---------- Upload link sekali pakai ----------
UPLOAD_LINK_KIND = ("image", "video", "audio")


def _hash_upload_token(token):
    return hashlib.sha256(
        ("pinmedia-upload-link-v1:" + str(token)).encode()).hexdigest()


def buat_upload_link(c, uid, kind="image", expires_minutes=15):
    migrasi(c)
    kind = str(kind or "image").strip().lower()
    if kind not in UPLOAD_LINK_KIND:
        return 400, {"error": "kind upload harus image, video, atau audio."}
    try:
        menit = int(expires_minutes or 15)
    except Exception:
        return 400, {"error": "expires_minutes tidak valid."}
    if not 5 <= menit <= 60:
        return 400, {"error": "Upload link berlaku 5-60 menit."}
    aktif = c.execute(
        "SELECT COUNT(*) FROM web_upload_links WHERE uid=? "
        "AND status='pending' AND expires>?", (uid, int(time.time()))
        ).fetchone()[0]
    if aktif >= 10:
        return 409, {"error": "Maksimal 10 upload link aktif."}
    token = secrets.token_urlsafe(32)
    kini = int(time.time())
    c.execute(
        "INSERT INTO web_upload_links(token_hash,uid,kind,status,created,"
        "expires) VALUES(?,?,?,'pending',?,?)",
        (_hash_upload_token(token), uid, kind, kini, kini + menit * 60))
    c.commit()
    return 201, {"ok": True, "kind": kind,
                 "url": "https://pinmedia.biz.id/upload/" + token,
                 "upload_url": "https://pinmedia.biz.id/api/v1/upload/" + token,
                 "expires": kini + menit * 60,
                 "peringatan": "Link sekali pakai; jangan bagikan ke publik."}


def info_upload_link(c, token):
    migrasi(c)
    row = c.execute(
        "SELECT uid,kind,status,expires,media_id FROM web_upload_links "
        "WHERE token_hash=?", (_hash_upload_token(token),)).fetchone()
    if not row:
        return None
    return {"uid": row[0], "kind": row[1], "status": row[2],
            "expires": row[3], "media_id": row[4],
            "kedaluwarsa": int(row[3] or 0) <= int(time.time())}


def klaim_upload_link(c, token):
    """Klaim atomik sebelum upload supplier; return info atau None."""
    migrasi(c)
    kini = int(time.time())
    cur = c.execute(
        "UPDATE web_upload_links SET status='processing' "
        "WHERE token_hash=? AND status='pending' AND expires>?",
        (_hash_upload_token(token), kini))
    c.commit()
    if cur.rowcount != 1:
        return None
    return info_upload_link(c, token)


def selesai_upload_link(c, token, media_id, filename=""):
    migrasi(c)
    cur = c.execute(
        "UPDATE web_upload_links SET status='used',media_id=?,filename=?,"
        "used=? WHERE token_hash=? AND status='processing'",
        (str(media_id)[:200], str(filename or "")[:120],
         int(time.time()), _hash_upload_token(token)))
    c.commit()
    return cur.rowcount == 1


def lepas_upload_link(c, token):
    migrasi(c)
    c.execute(
        "UPDATE web_upload_links SET status='pending' "
        "WHERE token_hash=? AND status='processing' AND expires>?",
        (_hash_upload_token(token), int(time.time())))
    c.commit()
