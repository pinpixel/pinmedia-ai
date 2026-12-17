#!/usr/bin/env python3
"""Fitur studio PIN MEDIA: galeri sosial, Developer API, invoice manual,
paket, dan salinan storage hasil generate.

Semua data memakai SQLite yang sama dengan web/bot. Kunci API hanya
disimpan sebagai hash. Salinan media disimpan di folder storage server
dengan kuota per pengguna dan validasi URL publik anti-SSRF.
"""
import hashlib
import json
import ipaddress
import os
import secrets
import shutil
import socket
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

import dompet
import pembayaran

FOLDER = os.path.dirname(os.path.abspath(__file__))
STORAGE_DIR = os.environ.get(
    "PINMEDIA_STORAGE_DIR", os.path.join(FOLDER, "storage"))
ADMIN_WHATSAPP = "".join(
    ch for ch in os.environ.get("ADMIN_WHATSAPP", "6285640300109")
    if ch.isdigit())
RESERVE_DISK = int(os.environ.get("PINMEDIA_STORAGE_RESERVE_MB", "512")) * 1024 * 1024

PAKET = {
    "standar": {"nama": "Standar", "harga_rp": 75000, "kredit": 75750,
                "hari": 30, "storage_bytes": 5 * 1024 ** 3},
    "pro": {"nama": "Pro", "harga_rp": 299000, "kredit": 308000,
            "hari": 30, "storage_bytes": 20 * 1024 ** 3},
    "ultra": {"nama": "Ultra", "harga_rp": 500000, "kredit": 530000,
              "hari": 30, "storage_bytes": 50 * 1024 ** 3},
}
STORAGE_BASIC = 1024 ** 3
NOMINAL_MANUAL = (5000, 10000, 20000, 50000, 100000, 200000, 500000)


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
                      ("avatar_path", "TEXT"), ("cover_path", "TEXT")):
        _tambah_kolom(c, "web_profiles", kol, tipe)
    c.execute("""CREATE TABLE IF NOT EXISTS web_posts(
        oid TEXT PRIMARY KEY, uid INTEGER NOT NULL, judul TEXT,
        caption TEXT, status TEXT DEFAULT 'published',
        publish_at INTEGER, created INTEGER, updated INTEGER)""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_web_posts_status "
              "ON web_posts(status,publish_at,created)")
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
     prompt, url, harga) = row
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
        "avatar_url": ("/media/avatar/" + str(uid)) if prof and prof[4] else None,
        "judul": judul or "Karya PIN MEDIA", "caption": caption or "",
        "status": status, "publish_at": publish_at, "dibuat": created,
        "model_key": cbkey, "jenis": jenis or "video",
        "prompt": prompt or "", "url": _url_media(c, oid, url),
        "tersimpan_storage": bool(c.execute(
            "SELECT 1 FROM stored_assets WHERE oid=?", (oid,)).fetchone()),
        "harga": harga, "likes": likes, "komentar": komentar,
        "disukai": disukai, "disimpan": disimpan,
        "mengikuti_kreator": mengikuti, "milik_sendiri": viewer_uid == uid,
    }


_POST_SELECT = (
    "SELECT p.oid,p.uid,p.judul,p.caption,p.status,p.publish_at,p.created,"
    "o.cbkey,o.jenis,o.prompt,o.url,o.harga FROM web_posts p "
    "JOIN orders o ON o.oid=p.oid ")


def posting_karya(c, uid, oid, judul="", caption="", publish_at=None):
    migrasi(c)
    oid = str(oid or "")
    ada = c.execute(
        "SELECT 1 FROM orders WHERE oid=? AND uid=? AND status='succeeded' "
        "AND url IS NOT NULL AND url<>''", (oid, uid)).fetchone()
    if not ada:
        return 404, {"error": "Karya berhasil tidak ditemukan di aset kamu."}
    judul = " ".join(str(judul or "").split())[:120]
    caption = str(caption or "").strip()[:1000]
    kini = int(time.time())
    try:
        publish_at = int(publish_at) if publish_at else None
    except Exception:
        return 400, {"error": "Waktu posting tidak valid."}
    if publish_at and not (kini < publish_at <= kini + 30 * 86400):
        return 400, {"error": "Jadwal posting harus dalam 30 hari ke depan."}
    status = "scheduled" if publish_at else "published"
    c.execute(
        "INSERT INTO web_posts(oid,uid,judul,caption,status,publish_at,created,updated) "
        "VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(oid) DO UPDATE SET "
        "judul=excluded.judul,caption=excluded.caption,status=excluded.status,"
        "publish_at=excluded.publish_at,updated=excluded.updated "
        "WHERE web_posts.uid=excluded.uid",
        (oid, uid, judul, caption, status, publish_at, kini, kini))
    c.commit()
    row = c.execute(_POST_SELECT + "WHERE p.oid=?", (oid,)).fetchone()
    return 200, {"ok": True, "post": _serial_post(c, row, uid)}


def batal_posting(c, uid, oid):
    migrasi(c)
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
           creator_uid=None, mengikuti_saja=False, batas=60):
    migrasi(c)
    _promosikan_terjadwal(c)
    rows = c.execute(
        _POST_SELECT + "WHERE p.status='published' AND o.status='succeeded' "
        "ORDER BY p.created DESC LIMIT 300").fetchall()
    hasil = [_serial_post(c, r, viewer_uid) for r in rows]
    q = str(q or "").strip().lower()
    if q:
        hasil = [x for x in hasil if q in (
            x["judul"] + " " + x["caption"] + " " + x["kreator"] + " " +
            x["prompt"]).lower()]
    if jenis in ("video", "gambar", "musik"):
        hasil = [x for x in hasil if x["jenis"] == jenis]
    if creator_uid is not None:
        hasil = [x for x in hasil if x["uid"] == int(creator_uid)]
    if mengikuti_saja:
        hasil = [x for x in hasil if x["mengikuti_kreator"]]
    if urut == "populer":
        hasil.sort(key=lambda x: (x["likes"], x["komentar"], x["dibuat"]),
                   reverse=True)
    return hasil[:max(1, min(int(batas or 60), 100))]


def profil_kreator(c, viewer_uid, uid):
    migrasi(c)
    uid = int(uid)
    prof = _profil_row(c, uid)
    stats = statistik_profil(c, uid)
    return {
        "uid": uid, "nama": _nama_kreator(c, uid),
        "bio": prof[0] if prof else "",
        "paket": paket_aktif(c, uid)["nama"],
        "avatar_url": ("/media/avatar/" + str(uid)) if prof and prof[4] else None,
        "cover_url": ("/media/cover/" + str(uid)) if prof and prof[5] else None,
        **stats,
        "mengikuti_count": stats["mengikuti"],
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


def moderasi(c, aksi, oid="", comment_id=None, report_id=None):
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


def daftar_api_key(c, uid):
    migrasi(c)
    return [{"id": r[0], "nama": r[1], "prefix": r[2], "dibuat": r[3],
             "terakhir_dipakai": r[4], "dicabut": bool(r[5])}
            for r in c.execute(
                "SELECT id,nama,prefix,created,last_used,revoked "
                "FROM web_api_keys WHERE uid=? ORDER BY id DESC", (uid,))]


def buat_api_key(c, uid, nama=""):
    migrasi(c)
    aktif = c.execute(
        "SELECT COUNT(*) FROM web_api_keys WHERE uid=? AND revoked=0",
        (uid,)).fetchone()[0]
    if aktif >= 5:
        return 409, {"error": "Maksimal 5 API key aktif. Cabut yang tidak dipakai."}
    nama = " ".join(str(nama or "Production").split())[:80] or "Production"
    kunci = "pm_live_" + secrets.token_urlsafe(32)
    cur = c.execute(
        "INSERT INTO web_api_keys(uid,nama,key_hash,prefix,created,revoked) "
        "VALUES(?,?,?,?,?,0)",
        (uid, nama, _hash_api_key(kunci), kunci[:16] + "…", int(time.time())))
    c.commit()
    return 201, {"ok": True, "id": cur.lastrowid, "nama": nama,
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


def uid_dari_api_key(c, kunci):
    if not kunci or not str(kunci).startswith("pm_live_"):
        return None
    migrasi(c)
    row = c.execute(
        "SELECT id,uid FROM web_api_keys WHERE key_hash=? AND revoked=0",
        (_hash_api_key(str(kunci)),)).fetchone()
    if not row:
        return None
    c.execute("UPDATE web_api_keys SET last_used=? WHERE id=?",
              (int(time.time()), row[0]))
    c.commit()
    return row[1]


# ---------- Invoice manual + paket ----------

def _serial_invoice(row):
    keys = ("ref", "user", "jumlah_rp", "status", "dibuat", "diperbarui",
            "jenis", "kredit", "paket", "metode", "catatan", "kedaluwarsa")
    d = dict(zip(keys, row))
    if d["status"] == "menunggu" and d["kedaluwarsa"] and d["kedaluwarsa"] < int(time.time()):
        d["status"] = "kedaluwarsa"
    d["instruksi"] = (
        "Transfer sesuai nominal, lalu kirim bukti pembayaran dan kode "
        f"invoice {d['ref']} ke admin PIN MEDIA. Kredit/paket aktif "
        "setelah admin memverifikasi, bukan otomatis.")
    if ADMIN_WHATSAPP:
        teks = urllib.parse.quote(
            f"Halo admin PIN MEDIA, saya mau konfirmasi invoice {d['ref']} "
            f"Rp{d['jumlah_rp']:,}. Berikut bukti pembayarannya.".replace(",", "."))
        d["whatsapp_admin"] = f"https://wa.me/{ADMIN_WHATSAPP}?text={teks}"
    return d


_INVOICE_SELECT = (
    "SELECT ref,user,jumlah_rp,status,dibuat,diperbarui,jenis,kredit,paket,"
    "metode,catatan,kedaluwarsa FROM invoice_topup ")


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
    idem = str(idem or "")[:80] or None
    if idem:
        lama = c.execute(_INVOICE_SELECT + "WHERE user=? AND idem=?",
                         (uid, idem)).fetchone()
        if lama:
            return 200, _serial_invoice(lama)
    ref = "PM" + uuid.uuid4().hex[:20].upper()
    kini = int(time.time())
    c.execute(
        "INSERT INTO invoice_topup(ref,user,jumlah_rp,status,dibuat,diperbarui,"
        "jenis,kredit,paket,metode,catatan,kedaluwarsa,idem) "
        "VALUES(?,?,?,'menunggu',?,?,?,?,?,'manual',?,?,?)",
        (ref, uid, jumlah_rp, kini, kini, jenis, kredit, paket,
         str(catatan or "")[:300], kini + 86400, idem))
    c.commit()
    row = c.execute(_INVOICE_SELECT + "WHERE ref=?", (ref,)).fetchone()
    return 201, _serial_invoice(row)


def daftar_invoice(c, uid=None, batas=30):
    migrasi(c)
    if uid is None:
        rows = c.execute(_INVOICE_SELECT + "ORDER BY dibuat DESC LIMIT ?",
                         (batas,)).fetchall()
    else:
        rows = c.execute(
            _INVOICE_SELECT + "WHERE user=? ORDER BY dibuat DESC LIMIT ?",
            (uid, batas)).fetchall()
    return [_serial_invoice(r) for r in rows]


def putuskan_invoice(c, ref, disetujui):
    """Setujui/tolak invoice manual tepat sekali dalam satu transaksi."""
    migrasi(c)
    ref = str(ref or "")
    c.execute("BEGIN IMMEDIATE")
    try:
        row = c.execute(_INVOICE_SELECT + "WHERE ref=?", (ref,)).fetchone()
        if not row:
            c.execute("ROLLBACK")
            return 404, {"error": "Invoice tidak ditemukan."}
        inv = _serial_invoice(row)
        if inv["status"] != "menunggu":
            c.execute("ROLLBACK")
            return 409, {"error": f"Invoice sudah berstatus {inv['status']}."}
        kini = int(time.time())
        if not disetujui:
            c.execute(
                "UPDATE invoice_topup SET status='ditolak',diperbarui=?,diputus=? "
                "WHERE ref=? AND status='menunggu'", (kini, kini, ref))
            c.execute("COMMIT")
            return 200, {"ok": True, "ref": ref, "status": "ditolak"}
        uid = inv["user"]
        jumlah_rp = int(inv["jumlah_rp"])
        kredit = int(inv["kredit"] or jumlah_rp)
        c.execute(
            "UPDATE invoice_topup SET status='lunas',diperbarui=?,diputus=? "
            "WHERE ref=? AND status='menunggu'", (kini, kini, ref))
        dompet._pastikan_user(c, uid)
        pengajak = c.execute("SELECT pengajak FROM users WHERE id=?",
                             (uid,)).fetchone()[0]
        if pengajak == uid:
            pengajak = None
        poin_ref = jumlah_rp * dompet.POIN_REFERRAL_PERSEN // 100 if pengajak else 0
        c.execute("UPDATE users SET kredit=kredit+? WHERE id=?", (kredit, uid))
        dompet._ledger_kredit(
            c, uid, kredit,
            f"{'paket ' + inv['paket'] if inv['paket'] else 'top up manual'} {ref}",
            f"manual-invoice:{ref}")
        if pengajak and poin_ref:
            dompet._pastikan_user(c, pengajak)
            c.execute("UPDATE users SET poin=poin+?,komisi=komisi+? WHERE id=?",
                      (poin_ref, poin_ref, pengajak))
            dompet._ledger_poin(
                c, pengajak, poin_ref,
                f"poin referral 10% top up rujukan Rp{jumlah_rp:,}".replace(",", "."),
                f"referral:manual:{ref}")
        c.execute(
            "INSERT OR IGNORE INTO topup(user,jumlah_rp,status,ref,pengajak,"
            "poin_referral,ts) VALUES(?,?,'paid',?,?,?,?)",
            (uid, jumlah_rp, "manual:" + ref, pengajak, poin_ref, kini))
        paket_info = None
        if inv["paket"] in PAKET:
            p = PAKET[inv["paket"]]
            lama = c.execute(
                "SELECT paket_expires FROM web_profiles WHERE uid=?",
                (uid,)).fetchone()
            mulai = max(kini, int(lama[0] or 0)) if lama else kini
            expires = mulai + p["hari"] * 86400
            c.execute(
                "INSERT INTO web_profiles(uid,bio,paket,paket_expires,storage_quota,updated) "
                "VALUES(?,NULL,?,?,?,?) ON CONFLICT(uid) DO UPDATE SET "
                "paket=excluded.paket,paket_expires=excluded.paket_expires,"
                "storage_quota=excluded.storage_quota,updated=excluded.updated",
                (uid, p["nama"], expires, p["storage_bytes"], kini))
            paket_info = {"nama": p["nama"], "expires": expires,
                          "storage_bytes": p["storage_bytes"]}
        c.execute("COMMIT")
        return 200, {"ok": True, "ref": ref, "status": "lunas",
                     "uid": uid, "kredit": kredit, "paket": paket_info}
    except Exception:
        try:
            c.execute("ROLLBACK")
        except Exception:
            pass
        raise


# ---------- Storage salinan hasil ----------

_MIME_EXT = {
    "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp",
    "image/gif": "gif", "video/mp4": "mp4", "video/webm": "webm",
    "video/quicktime": "mov", "audio/mpeg": "mp3", "audio/wav": "wav",
    "audio/x-wav": "wav", "audio/mp4": "m4a", "audio/ogg": "ogg",
}
_BATAS_MEDIA = {"image": 20 * 1024 ** 2, "video": 100 * 1024 ** 2,
                "audio": 30 * 1024 ** 2}
_BLOKIR_HOST = ("youtube.com", "youtu.be", "tiktok.com", "instagram.com",
                "facebook.com", "fb.watch", "x.com", "twitter.com")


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
        raise ValueError(
            "Downloader hanya untuk tautan file media langsung yang kamu "
            "miliki/berhak unduh. Platform tersebut tidak didukung.")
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
    if not admin and not publik and viewer_uid != row[0]:
        return None
    path = os.path.join(STORAGE_DIR, os.path.basename(row[1]))
    if not os.path.isfile(path):
        return None
    return {"path": path, "mime": row[2] or "application/octet-stream",
            "size_bytes": int(row[3] or os.path.getsize(path)),
            "filename": os.path.basename(row[1]), "publik": publik}


def unduh_ke_aset(c, uid, url, judul="", hak=False):
    migrasi(c)
    if not hak:
        return 400, {"error": "Centang pernyataan bahwa kamu pemilik/berhak mengunduh file ini."}
    try:
        data, mime = unduh_media_publik(url, blokir_platform=True)
    except Exception as e:
        return 400, {"error": str(e) or "Media gagal diunduh."}
    jenis = {"image": "gambar", "video": "video", "audio": "musik"}[
        mime.split("/", 1)[0]]
    oid = "dl-" + uuid.uuid4().hex[:20]
    judul = " ".join(str(judul or "Media unduhan").split())[:160]
    kini = int(time.time())
    try:
        tersimpan = _simpan_bytes(c, uid, oid, data, mime, url)
        c.execute(
            "INSERT INTO orders(oid,uid,chat,cbkey,harga,status,prompt,source,"
            "idem,jenis,dibuat,diperbarui,url) VALUES(?,?,?,?,0,'succeeded',?,"
            "'downloader',?,?,?,?,?)",
            (oid, uid, uid, "downloader", judul, "downloader:" + oid,
             jenis, kini, kini, url))
        c.commit()
    except Exception as e:
        c.execute("DELETE FROM stored_assets WHERE oid=?", (oid,))
        c.commit()
        return 400, {"error": str(e) or "Media gagal disimpan."}
    return 201, {"ok": True, "order_id": oid, "jenis": jenis,
                 "judul": judul, **tersimpan}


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
# ditautkan ke karakter, jadi riwayat, refund, poin, storage, posting,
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
