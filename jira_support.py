#!/usr/bin/env python3
"""Tiket support PIN MEDIA + sinkronisasi Jira Cloud opsional.

Tiket lokal di SQLite adalah sumber utama. Jira hanya antrean kerja
internal tambahan dan NONAKTIF secara bawaan: tidak ada data yang
dikirim keluar sampai pemilik mengisi kredensial sendiri di .env
server dan menyalakan JIRA_ENABLED=1. Token tidak pernah dikembalikan
ke browser, dicatat di database, atau ditulis ke log oleh modul ini.
"""
import base64
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request


KATEGORI = {
    "bug": "Bug / error web",
    "generate": "Generate / hasil AI",
    "pembayaran": "Top up / pembayaran",
    "akun": "Akun / login",
    "poin": "Poin / pencairan",
    "lainnya": "Lainnya",
}
STATUS_TIKET = ("baru", "diproses", "selesai", "ditutup")
STATUS_JIRA = ("nonaktif", "menunggu", "mengirim", "terkirim", "gagal")


def migrasi(c):
    c.execute("""CREATE TABLE IF NOT EXISTS support_tickets(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER NOT NULL,
        kategori TEXT NOT NULL,
        judul TEXT NOT NULL,
        pesan TEXT NOT NULL,
        halaman TEXT,
        referensi TEXT,
        status TEXT NOT NULL DEFAULT 'baru',
        jira_key TEXT,
        jira_url TEXT,
        jira_status TEXT NOT NULL DEFAULT 'nonaktif',
        jira_error TEXT,
        jira_attempts INTEGER NOT NULL DEFAULT 0,
        jira_updated INTEGER,
        idempotency_key TEXT,
        created INTEGER NOT NULL,
        updated INTEGER NOT NULL,
        resolved_at INTEGER,
        admin_uid INTEGER)""")
    c.execute("CREATE INDEX IF NOT EXISTS idx_support_tickets_uid "
              "ON support_tickets(uid, created DESC)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_support_tickets_status "
              "ON support_tickets(status, created DESC)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_support_tickets_jira "
              "ON support_tickets(jira_status, jira_updated)")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_support_tickets_idem "
              "ON support_tickets(uid, idempotency_key) "
              "WHERE idempotency_key IS NOT NULL AND idempotency_key<>''")
    return c


def _env(env, nama, bawaan=""):
    sumber = os.environ if env is None else env
    return str(sumber.get(nama, bawaan) or "").strip()


def _bool_env(env, nama, bawaan=False):
    nilai = _env(env, nama, "1" if bawaan else "0").lower()
    return nilai in ("1", "true", "yes", "ya", "on")


def konfigurasi(env=None):
    """Baca konfigurasi Jira. Nilai token hanya untuk pemakaian server."""
    base_url = _env(env, "JIRA_BASE_URL").rstrip("/")
    cloud_id = _env(env, "JIRA_CLOUD_ID").lower()
    email = _env(env, "JIRA_EMAIL").lower()
    token = "".join(_env(env, "JIRA_API_TOKEN").split())
    project = _env(env, "JIRA_PROJECT_KEY").upper()
    issue_bug = _env(env, "JIRA_ISSUE_TYPE_BUG", "Bug") or "Bug"
    issue_support = (_env(env, "JIRA_ISSUE_TYPE_SUPPORT", "Task")
                     or "Task")
    labels = []
    for label in _env(env, "JIRA_LABELS", "pinmedia-support").split(","):
        label = re.sub(r"[^A-Za-z0-9_-]+", "-", label.strip()).strip("-")
        if label and label not in labels:
            labels.append(label[:50])
        if len(labels) >= 10:
            break
    if "pinmedia-support" not in labels:
        labels.insert(0, "pinmedia-support")

    masalah = []
    parsed = urllib.parse.urlparse(base_url)
    host = (parsed.hostname or "").lower()
    try:
        port = parsed.port
    except ValueError:
        port = -1
    if (parsed.scheme != "https" or not host.endswith(".atlassian.net")
            or parsed.username or parsed.password or port
            or parsed.path not in ("", "/") or parsed.query
            or parsed.fragment):
        masalah.append("base_url")
    if cloud_id and not re.fullmatch(
            r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}",
            cloud_id):
        masalah.append("cloud_id")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        masalah.append("email")
    if len(token) < 10:
        masalah.append("token")
    if not re.fullmatch(r"[A-Z][A-Z0-9_]{1,9}", project):
        masalah.append("project_key")
    for nama_tipe in (issue_bug, issue_support):
        if (len(nama_tipe) > 50
                or any(ord(ch) < 32 for ch in nama_tipe)):
            masalah.append("issue_type")
            break

    lengkap = not masalah
    diizinkan = _bool_env(env, "JIRA_ENABLED", False)
    return {
        "aktif": bool(lengkap and diizinkan),
        "lengkap": lengkap,
        "diizinkan": diizinkan,
        "masalah": masalah,
        "base_url": base_url if "base_url" not in masalah else "",
        "cloud_id": cloud_id if "cloud_id" not in masalah else "",
        "api_base_url": (
            f"https://api.atlassian.com/ex/jira/{cloud_id}"
            if cloud_id and "cloud_id" not in masalah
            else (base_url if "base_url" not in masalah else "")),
        "email": email,
        "token": token,
        "project_key": project if "project_key" not in masalah else "",
        "issue_type_bug": issue_bug,
        "issue_type_support": issue_support,
        "labels": labels[:10],
        "include_email": _bool_env(env, "JIRA_INCLUDE_EMAIL", False),
    }


def aktif(env=None):
    return konfigurasi(env)["aktif"]


def status_admin(env=None):
    """Status aman untuk konsol admin: tanpa email/token Jira."""
    cfg = konfigurasi(env)
    return {
        "aktif": cfg["aktif"],
        "kredensial_lengkap": cfg["lengkap"],
        "diizinkan": cfg["diizinkan"],
        "base_url": cfg["base_url"],
        "api_mode": "scoped" if cfg["cloud_id"] else "classic",
        "project_key": cfg["project_key"],
        "issue_type_bug": cfg["issue_type_bug"],
        "issue_type_support": cfg["issue_type_support"],
        "include_email": cfg["include_email"],
        "masalah": cfg["masalah"],
    }


def status_publik(env=None):
    return {"tiket_support_aktif": True, "jira_aktif": aktif(env)}


_POLA_REDAKSI = (
    (re.compile(r"(?i)\b(authorization\s*:\s*bearer|bearer)\s+"
                r"[A-Za-z0-9._~+/=-]{8,}"),
     r"\1 [DISEMBUNYIKAN]"),
    (re.compile(r"(?i)\b(password|passwd|kata sandi|api[_ -]?key|"
                r"access[_ -]?token|secret|token|otp|kode otp|pin)"
                r"(\s*(?:adalah|is|:|=)\s*)[^\s,;]+"),
     r"\1\2[DISEMBUNYIKAN]"),
    (re.compile(r"\b(?:sk-[A-Za-z0-9_-]{16,}|re_[A-Za-z0-9_-]{16,}|"
                r"gh[pousr]_[A-Za-z0-9_]{16,}|"
                r"xox[baprs]-[A-Za-z0-9-]{10,}|"
                r"AKIA[A-Z0-9]{16}|ATATT[A-Za-z0-9._~+/=-]{16,})\b"),
     "[DISEMBUNYIKAN]"),
)


def redaksi(teks):
    hasil = str(teks or "")
    for pola, pengganti in _POLA_REDAKSI:
        hasil = pola.sub(pengganti, hasil)
    return hasil


def _teks_bersih(nilai, batas):
    teks = str(nilai or "").replace("\x00", " ").strip()
    teks = re.sub(r"[ \t]+", " ", teks)
    teks = re.sub(r"\n{3,}", "\n\n", teks)
    return redaksi(teks)[:batas].strip()


def _halaman_bersih(nilai):
    halaman = str(nilai or "").strip()[:160]
    # Hanya konteks halaman internal; query/fragment dibuang agar token
    # atau data pribadi di URL tidak ikut tersimpan/terkirim ke Jira.
    halaman = halaman.split("?", 1)[0].split("#", 1)[0].strip()
    if halaman.startswith("https://pinmedia.biz.id"):
        halaman = halaman[len("https://pinmedia.biz.id"):] or "/"
    if not re.fullmatch(r"/[A-Za-z0-9/_-]*", halaman or ""):
        return ""
    return halaman[:120]


def _referensi_bersih(nilai):
    referensi = str(nilai or "").strip()
    if not referensi:
        return ""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{2,79}", referensi):
        return None
    return referensi


def _serial(row, admin=False):
    if not row:
        return None
    data = {
        "id": int(row[0]),
        "kategori": row[2],
        "kategori_label": KATEGORI.get(row[2], row[2]),
        "judul": row[3],
        "pesan": row[4],
        "halaman": row[5] or "",
        "referensi": row[6] or "",
        "status": row[7],
        "jira_key": row[8] or "",
        "jira_status": row[10],
        "created": row[15],
        "updated": row[16],
        "resolved_at": row[17],
    }
    if admin:
        data.update({
            "uid": int(row[1]),
            "jira_url": row[9] or "",
            "jira_error": row[11] or "",
            "jira_attempts": int(row[12] or 0),
            "jira_updated": row[13],
            "admin_uid": row[18],
            "email": row[19] if len(row) > 19 else None,
            "nama": row[20] if len(row) > 20 else None,
        })
    return data


_KOLOM = ("t.id,t.uid,t.kategori,t.judul,t.pesan,t.halaman,t.referensi,"
          "t.status,t.jira_key,t.jira_url,t.jira_status,t.jira_error,"
          "t.jira_attempts,t.jira_updated,t.idempotency_key,t.created,"
          "t.updated,t.resolved_at,t.admin_uid")


def _ambil(c, ticket_id, admin=False):
    migrasi(c)
    tambahan = ""
    if admin:
        tambahan = (",(SELECT a.email FROM web_accounts a WHERE a.uid=t.uid "
                    "ORDER BY a.id LIMIT 1),"
                    "(SELECT a.nama FROM web_accounts a WHERE a.uid=t.uid "
                    "AND a.nama IS NOT NULL AND trim(a.nama)<>'' "
                    "ORDER BY a.id LIMIT 1)")
    return c.execute(
        f"SELECT {_KOLOM}{tambahan} FROM support_tickets t WHERE t.id=?",
        (int(ticket_id),)).fetchone()


def buat_tiket(c, uid, data, kini=None, env=None):
    """Simpan tiket lokal. Return (kode_http, dict)."""
    migrasi(c)
    data = data if isinstance(data, dict) else {}
    try:
        uid = int(uid)
    except Exception:
        return 401, {"error": "Belum login."}
    if not uid:
        return 401, {"error": "Belum login."}
    kategori = str(data.get("kategori") or "").strip().lower()
    judul = _teks_bersih(data.get("judul"), 120)
    pesan = _teks_bersih(data.get("pesan"), 4000)
    halaman = _halaman_bersih(data.get("halaman"))
    referensi = _referensi_bersih(data.get("referensi"))
    idem = str(data.get("idempotency_key") or "").strip()
    if kategori not in KATEGORI:
        return 400, {"error": "Kategori tiket tidak dikenal."}
    if len(judul) < 5:
        return 400, {"error": "Judul tiket minimal 5 karakter."}
    if len(pesan) < 10:
        return 400, {"error": "Ceritakan kendalanya minimal 10 karakter."}
    if referensi is None:
        return 400, {"error": "ID order/invoice tidak valid."}
    if idem and not re.fullmatch(r"[A-Za-z0-9._:-]{8,80}", idem):
        return 400, {"error": "Idempotency key tiket tidak valid."}
    kini = int(time.time()) if kini is None else int(kini)
    jira_status = "menunggu" if aktif(env) else "nonaktif"

    c.execute("BEGIN IMMEDIATE")
    try:
        if idem:
            lama = c.execute(
                "SELECT id FROM support_tickets "
                "WHERE uid=? AND idempotency_key=?",
                (uid, idem)).fetchone()
            if lama:
                tiket = _serial(_ambil(c, lama[0]))
                c.execute("COMMIT")
                return 200, {"ok": True, "duplikat": True,
                             "tiket": tiket,
                             "pesan": "Tiket yang sama sudah tercatat."}
        cur = c.execute(
            "INSERT INTO support_tickets(uid,kategori,judul,pesan,halaman,"
            "referensi,status,jira_status,idempotency_key,created,updated) "
            "VALUES(?,?,?,?,?,?, 'baru',?,?,?,?)",
            (uid, kategori, judul, pesan, halaman, referensi,
             jira_status, idem or None, kini, kini))
        ticket_id = int(cur.lastrowid)
        tiket = _serial(_ambil(c, ticket_id))
        c.execute("COMMIT")
    except Exception:
        try:
            c.execute("ROLLBACK")
        except Exception:
            pass
        raise
    return 201, {
        "ok": True,
        "duplikat": False,
        "tiket": tiket,
        "pesan": ("Tiket support tercatat. Admin memeriksa dari antrean "
                  "PIN MEDIA; untuk hal mendesak tetap bisa WhatsApp."),
    }


def daftar_tiket_user(c, uid, batas=30):
    migrasi(c)
    rows = c.execute(
        f"SELECT {_KOLOM} FROM support_tickets t WHERE t.uid=? "
        "ORDER BY t.id DESC LIMIT ?",
        (int(uid), max(1, min(int(batas or 30), 100)))).fetchall()
    return [_serial(row) for row in rows]


def daftar_tiket_admin(c, batas=50):
    migrasi(c)
    rows = c.execute(
        f"SELECT {_KOLOM},"
        "(SELECT a.email FROM web_accounts a WHERE a.uid=t.uid "
        "ORDER BY a.id LIMIT 1),"
        "(SELECT a.nama FROM web_accounts a WHERE a.uid=t.uid "
        "AND a.nama IS NOT NULL AND trim(a.nama)<>'' ORDER BY a.id LIMIT 1) "
        "FROM support_tickets t "
        "ORDER BY CASE t.status WHEN 'baru' THEN 0 WHEN 'diproses' THEN 1 "
        "ELSE 2 END, t.id DESC LIMIT ?",
        (max(1, min(int(batas or 50), 100)),)).fetchall()
    return [_serial(row, admin=True) for row in rows]


def ringkasan(c):
    migrasi(c)
    per_status = {status: 0 for status in STATUS_TIKET}
    for status, jumlah in c.execute(
            "SELECT status,COUNT(*) FROM support_tickets GROUP BY status"):
        if status in per_status:
            per_status[status] = int(jumlah or 0)
    per_jira = {status: 0 for status in STATUS_JIRA}
    for status, jumlah in c.execute(
            "SELECT jira_status,COUNT(*) FROM support_tickets "
            "GROUP BY jira_status"):
        if status in per_jira:
            per_jira[status] = int(jumlah or 0)
    return {"per_status": per_status, "per_jira": per_jira,
            "baru": per_status["baru"],
            "terbuka": per_status["baru"] + per_status["diproses"]}


def putuskan_tiket_admin(c, ticket_id, status, admin_uid, kini=None):
    migrasi(c)
    status = str(status or "").strip().lower()
    if status not in STATUS_TIKET:
        return 400, {"error": "Status tiket tidak dikenal."}
    kini = int(time.time()) if kini is None else int(kini)
    resolved_at = kini if status in ("selesai", "ditutup") else None
    c.execute("BEGIN IMMEDIATE")
    try:
        cur = c.execute(
            "UPDATE support_tickets SET status=?,updated=?,resolved_at=?,"
            "admin_uid=? WHERE id=?",
            (status, kini, resolved_at, int(admin_uid), int(ticket_id)))
        if cur.rowcount != 1:
            c.execute("ROLLBACK")
            return 404, {"error": "Tiket tidak ditemukan."}
        tiket = _serial(_ambil(c, ticket_id, admin=True), admin=True)
        c.execute("COMMIT")
    except Exception:
        try:
            c.execute("ROLLBACK")
        except Exception:
            pass
        raise
    return 200, {"ok": True, "tiket": tiket}


def _adf(paragraf):
    isi = []
    for teks in paragraf:
        teks = str(teks or "").strip()
        if not teks:
            continue
        isi.append({
            "type": "paragraph",
            "content": [{"type": "text", "text": teks[:8000]}],
        })
    if not isi:
        isi = [{"type": "paragraph",
                "content": [{"type": "text", "text": "-"}]}]
    return {"type": "doc", "version": 1, "content": isi}


def payload_issue(tiket, cfg, email=None):
    kategori = tiket.get("kategori") or "lainnya"
    label_kategori = KATEGORI.get(kategori, kategori)
    summary = "[PIN MEDIA][%s] %s" % (
        label_kategori, tiket.get("judul") or "Tiket support")
    baris = [
        "Tiket support PIN MEDIA #%s" % tiket.get("id"),
        "Kategori: %s" % label_kategori,
        "UID pengguna: %s" % tiket.get("uid"),
    ]
    if cfg.get("include_email") and email:
        baris.append("Email akun: %s" % email)
    if tiket.get("halaman"):
        baris.append("Halaman: %s" % tiket["halaman"])
    if tiket.get("referensi"):
        baris.append("Referensi order/invoice: %s" % tiket["referensi"])
    baris.extend([
        "Pesan pengguna:",
        tiket.get("pesan") or "-",
        ("Catatan: tiket lokal PIN MEDIA adalah sumber utama. "
         "Jangan meminta password, OTP, PIN, atau API key pengguna."),
    ])
    labels = list(cfg.get("labels") or ["pinmedia-support"])
    label_kategori_jira = "pinmedia-" + re.sub(
        r"[^a-z0-9_-]+", "-", kategori.lower()).strip("-")
    if label_kategori_jira not in labels:
        labels.append(label_kategori_jira)
    return {
        "fields": {
            "project": {"key": cfg["project_key"]},
            "summary": summary[:255],
            "issuetype": {
                "name": (cfg["issue_type_bug"] if kategori == "bug"
                         else cfg["issue_type_support"]),
            },
            "labels": labels[:10],
            "description": _adf(baris),
        }
    }


class _TanpaRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise urllib.error.HTTPError(
            args[0].full_url if args else "", 302,
            "redirect ditolak", {}, None)


def buat_issue_jira(tiket, email=None, cfg=None, opener=None, timeout=12):
    """Buat satu issue Jira. Error sengaja hanya berupa kode aman."""
    cfg = konfigurasi() if cfg is None else cfg
    if not cfg.get("aktif"):
        raise ValueError("jira_nonaktif")
    body = json.dumps(payload_issue(tiket, cfg, email=email)).encode()
    auth = base64.b64encode(
        ("%s:%s" % (cfg["email"], cfg["token"])).encode()).decode()
    req = urllib.request.Request(
        cfg["api_base_url"] + "/rest/api/3/issue",
        data=body,
        method="POST",
        headers={
            "Accept": "application/json",
            "Content-Type": "application/json",
            "Authorization": "Basic " + auth,
            "User-Agent": "PIN-MEDIA-AI/1.0",
        },
    )
    pembuka = opener or urllib.request.build_opener(_TanpaRedirect())
    try:
        with pembuka.open(req, timeout=timeout) as resp:
            status = int(getattr(resp, "status", 200) or 200)
            mentah = resp.read(65537)
    except urllib.error.HTTPError as exc:
        raise RuntimeError("jira_http_%s" % int(exc.code or 0)) from None
    except Exception:
        raise RuntimeError("jira_tidak_terhubung") from None
    if status not in (200, 201) or len(mentah) > 65536:
        raise RuntimeError("jira_respons_tidak_valid")
    try:
        hasil = json.loads(mentah.decode("utf-8"))
    except Exception:
        raise RuntimeError("jira_respons_tidak_valid") from None
    key = str((hasil or {}).get("key") or "").strip().upper()
    if not re.fullmatch(
            re.escape(cfg["project_key"]) + r"-[1-9][0-9]*", key):
        raise RuntimeError("jira_respons_tidak_valid")
    return {"key": key,
            "url": cfg["base_url"] + "/browse/" + key}


def _klaim_sinkron(c, ticket_id, kini):
    c.execute("BEGIN IMMEDIATE")
    try:
        row = c.execute(
            "SELECT jira_key,jira_status,jira_updated "
            "FROM support_tickets WHERE id=?", (int(ticket_id),)).fetchone()
        if not row:
            c.execute("ROLLBACK")
            return False, "tidak_ditemukan"
        if row[0]:
            c.execute("COMMIT")
            return False, "sudah_terkirim"
        status, diperbarui = row[1], int(row[2] or 0)
        boleh = status in ("menunggu", "gagal", "nonaktif") or (
            status == "mengirim" and kini - diperbarui >= 600)
        if not boleh:
            c.execute("ROLLBACK")
            return False, "sedang_dikirim"
        cur = c.execute(
            "UPDATE support_tickets SET jira_status='mengirim',"
            "jira_error=NULL,jira_attempts=jira_attempts+1,jira_updated=?,"
            "updated=? WHERE id=? AND (jira_key IS NULL OR jira_key='')",
            (kini, kini, int(ticket_id)))
        if cur.rowcount != 1:
            c.execute("ROLLBACK")
            return False, "sudah_terkirim"
        c.execute("COMMIT")
        return True, "diklaim"
    except Exception:
        try:
            c.execute("ROLLBACK")
        except Exception:
            pass
        raise


def sinkronkan_tiket(c, ticket_id, env=None, opener=None, kini=None):
    """Sinkronkan satu tiket ke Jira tepat sekali per klaim atomik."""
    migrasi(c)
    cfg = konfigurasi(env)
    if not cfg["aktif"]:
        return {"ok": False, "status": "nonaktif",
                "error": "jira_nonaktif"}
    kini = int(time.time()) if kini is None else int(kini)
    boleh, alasan = _klaim_sinkron(c, ticket_id, kini)
    if not boleh:
        row = _ambil(c, ticket_id, admin=True)
        return {"ok": alasan == "sudah_terkirim", "status": alasan,
                "tiket": _serial(row, admin=True) if row else None}
    row = _ambil(c, ticket_id, admin=True)
    tiket = _serial(row, admin=True)
    email = tiket.get("email") if cfg["include_email"] else None
    try:
        hasil = buat_issue_jira(tiket, email=email, cfg=cfg,
                                opener=opener)
    except Exception as exc:
        kode = str(exc)[:80] or "jira_gagal"
        if not re.fullmatch(r"jira_[a-z0-9_]+", kode):
            kode = "jira_gagal"
        c.execute(
            "UPDATE support_tickets SET jira_status='gagal',jira_error=?,"
            "jira_updated=?,updated=? WHERE id=? AND jira_status='mengirim'",
            (kode, kini, kini, int(ticket_id)))
        c.commit()
        return {"ok": False, "status": "gagal", "error": kode,
                "tiket": _serial(_ambil(c, ticket_id, admin=True),
                                  admin=True)}
    c.execute(
        "UPDATE support_tickets SET jira_key=?,jira_url=?,"
        "jira_status='terkirim',jira_error=NULL,jira_updated=?,updated=? "
        "WHERE id=? AND jira_status='mengirim'",
        (hasil["key"], hasil["url"], kini, kini, int(ticket_id)))
    c.commit()
    return {"ok": True, "status": "terkirim", "jira_key": hasil["key"],
            "jira_url": hasil["url"],
            "tiket": _serial(_ambil(c, ticket_id, admin=True), admin=True)}
