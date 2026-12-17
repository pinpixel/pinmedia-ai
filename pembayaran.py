#!/usr/bin/env python3
"""QRIS otomatis PIN MEDIA AI: iPaymu utama, Duitku cadangan, manual fallback.

NONAKTIF secara bawaan. QRIS hanya jalan bila QRIS_AKTIF=1 dan
kredensial provider lengkap di environment / .env server (tidak pernah
di kode/repo/chat):

iPaymu (utama, fee QRIS terendah untuk nominal PIN MEDIA saat riset
17 Des 2026: 0,5% s.d. Rp100 ribu, 0,7% di atasnya, settlement H+2):
- QRIS_PROVIDER=ipaymu
- IPAYMU_VA
- IPAYMU_API_KEY
Opsional: IPAYMU_SANDBOX=1, IPAYMU_NOTIFY_URL, IPAYMU_FEE_DIRECTION
(hanya isi bila sandbox/support iPaymu mengonfirmasi nilainya).

Duitku (cadangan, QRIS 0,7%):
- QRIS_PROVIDER=duitku
- DUITKU_MERCHANT_CODE
- DUITKU_API_KEY
Opsional: DUITKU_SANDBOX=1, DUITKU_PAYMENT_METHOD (SP/NQ/SQ),
DUITKU_CALLBACK_URL.

QRIS_PROVIDER=auto memilih iPaymu bila kredensialnya lengkap, selain
itu Duitku. Opsional umum: QRIS_EXPIRY_MINUTES (bawaan 60),
QRIS_RETURN_URL.

Keamanan:
- Invoice dicatat dulu (status menunggu, nominal/kredit/paket terkunci,
  idempotency key per user) sebelum gateway dihubungi; klik dobel atau
  retry API tidak membuat transaksi gateway kedua.
- Webhook diverifikasi tanda tangannya, merchant, reference, channel
  QRIS, mode sandbox/produksi, dan nominal persis. Status sukses tetap
  dikonfirmasi server-to-server ke endpoint cek transaksi gateway
  sebelum kredit masuk; return URL browser tidak pernah dipercaya.
- Aktivasi invoice (status lunas + kredit/bonus + paket/storage +
  poin referral 10%) berjalan dalam satu transaksi SQLite dan tepat
  sekali per ref, jadi callback ganda tidak menggandakan kredit dan
  proses yang mati di tengah tidak meninggalkan invoice lunas tanpa
  kredit.
- Pembayaran sukses yang terkonfirmasi gateway setelah expiry lokal
  tetap diaktifkan (uang sudah diterima gateway), bukan hilang diam.
- Refund gateway tidak menarik kredit/paket otomatis; invoice ditandai
  refund_perlu_cek untuk keputusan admin (aturan paket bertumpuk harus
  diputuskan manusia).
- Invoice manual tetap tersedia sebagai fallback dan memakai jalur
  aktivasi yang sama.
"""
import hashlib
import hmac
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone

import dompet

# Sumber tunggal definisi paket; fitur.PAKET menunjuk ke sini.
PAKET = {
    "standar": {"nama": "Standar", "harga": 75000, "harga_rp": 75000, "kredit": 75750,
                "hari": 30, "storage_bytes": 5 * 1024 ** 3},
    "pro": {"nama": "Pro", "harga": 299000, "harga_rp": 299000, "kredit": 308000,
            "hari": 30, "storage_bytes": 20 * 1024 ** 3},
    "ultra": {"nama": "Ultra", "harga": 500000, "harga_rp": 500000, "kredit": 530000,
              "hari": 30, "storage_bytes": 50 * 1024 ** 3},
}

NOMINAL_MIN = 5000            # minimum produk (manual)
NOMINAL_MAKS = 1000000
NOMINAL_PILIHAN = (5000, 10000, 20000, 50000, 100000, 200000, 500000)
# Minimum QRIS kedua gateway Rp10.000; Rp5.000 tetap manual.
NOMINAL_MIN_QRIS = 10000
NOMINAL_PILIHAN_QRIS = tuple(n for n in NOMINAL_PILIHAN
                             if n >= NOMINAL_MIN_QRIS)
KODE_QRIS_DUITKU = ("SP", "NQ", "SQ")
STATUS_AKTIF_INVOICE = ("menunggu", "perlu_cek", "kedaluwarsa")
JEDA_CEK_DETIK = 10


class GatewayError(Exception):
    """Kegagalan gateway. ambigu=True berarti transaksi mungkin sudah
    terbuat di gateway (timeout/jawaban rusak): invoice ditandai
    perlu_cek dan tidak boleh dibuat ulang dengan idem yang sama."""

    def __init__(self, pesan, ambigu=False):
        super().__init__(pesan)
        self.pesan = pesan
        self.ambigu = ambigu


def _env(nama, bawaan=""):
    return os.environ.get(nama, bawaan).strip()


def _rp(n):
    return "Rp" + f"{int(n):,}".replace(",", ".")


def expiry_menit():
    try:
        menit = int(_env("QRIS_EXPIRY_MINUTES", "60"))
    except ValueError:
        menit = 60
    return max(5, min(1440, menit))


def _kredensial(provider):
    if provider == "ipaymu":
        return bool(_env("IPAYMU_VA")), bool(_env("IPAYMU_API_KEY"))
    if provider == "duitku":
        return (bool(_env("DUITKU_MERCHANT_CODE")),
                bool(_env("DUITKU_API_KEY")))
    return (False, False)


def provider():
    """Provider terpilih: ipaymu/duitku, atau '' bila konfigurasi salah."""
    pilihan = _env("QRIS_PROVIDER", "auto").lower()
    if pilihan in ("ipaymu", "duitku"):
        return pilihan
    if pilihan in ("", "auto"):
        if all(_kredensial("ipaymu")):
            return "ipaymu"
        if all(_kredensial("duitku")):
            return "duitku"
        return "ipaymu"  # bawaan yang disiapkan; tetap nonaktif tanpa key
    return ""


def sandbox(provider_nama=None):
    p = provider_nama or provider()
    if p == "ipaymu":
        return _env("IPAYMU_SANDBOX") == "1"
    if p == "duitku":
        return _env("DUITKU_SANDBOX") == "1"
    return False


def aktif():
    """True hanya bila diaktifkan eksplisit DAN kredensial lengkap."""
    p = provider()
    return _env("QRIS_AKTIF") == "1" and bool(p) and all(_kredensial(p))


def callback_url(provider_nama=None):
    p = provider_nama or provider()
    if p == "ipaymu":
        return (_env("IPAYMU_NOTIFY_URL") or _env("QRIS_CALLBACK_URL")
                or "https://pinmedia.biz.id/webhook/ipaymu")
    if p == "duitku":
        return (_env("DUITKU_CALLBACK_URL") or _env("QRIS_CALLBACK_URL")
                or "https://pinmedia.biz.id/webhook/duitku")
    return _env("QRIS_CALLBACK_URL")


def fee_perkiraan(provider_nama, jumlah_rp):
    """Perkiraan fee merchant (bukan dibebankan ke pembeli)."""
    jumlah_rp = int(jumlah_rp or 0)
    if provider_nama == "ipaymu":
        persen = 0.5 if jumlah_rp <= 100000 else 0.7
    elif provider_nama == "duitku":
        persen = 0.7
    else:
        return 0
    return int(round(jumlah_rp * persen / 100.0))


def status_publik():
    p = provider()
    return {
        "aktif": aktif(),
        "provider": p or None,
        "mode": "sandbox" if sandbox(p) else "production",
        "nominal": list(NOMINAL_PILIHAN_QRIS),
        "nominal_min": NOMINAL_MIN_QRIS,
        "nominal_maks": NOMINAL_MAKS,
        "expiry_menit": expiry_menit(),
        "perlu_telepon": p == "ipaymu",
        "perlu_email": True,
        "fee_teks": ("QRIS iPaymu 0,5% s.d. Rp100 ribu, 0,7% di atasnya "
                     "(settlement H+2)" if p == "ipaymu" else
                     "QRIS Duitku 0,7%"),
    }


def status_admin(c):
    """Status gateway untuk admin: tanpa nilai kredensial apa pun."""
    migrasi(c)
    p = provider()
    va_ada, key_ada = _kredensial(p)
    ringkas = {}
    for status, metode, gateway, jml, total, fee in c.execute(
            """SELECT status, COALESCE(metode,'manual'),
                      COALESCE(gateway,''), COUNT(*),
                      COALESCE(SUM(jumlah_rp),0), COALESCE(SUM(fee_rp),0)
               FROM invoice_topup GROUP BY status, metode, gateway"""):
        kunci = f"{metode}:{gateway or '-'}:{status}"
        ringkas[kunci] = {"jumlah": jml, "total_rp": total, "fee_rp": fee}
    perlu_cek = c.execute(
        """SELECT COUNT(*) FROM invoice_topup
           WHERE status IN ('perlu_cek','refund_perlu_cek')""").fetchone()[0]
    menunggu_qris = c.execute(
        """SELECT COUNT(*), COALESCE(SUM(jumlah_rp),0) FROM invoice_topup
           WHERE metode='qris' AND status='menunggu'""").fetchone()
    lunas_qris = c.execute(
        """SELECT COUNT(*), COALESCE(SUM(jumlah_rp),0),
                  COALESCE(SUM(fee_rp),0) FROM invoice_topup
           WHERE metode='qris' AND status='lunas'""").fetchone()
    hasil = status_publik()
    hasil.update({
        "qris_aktif_env": _env("QRIS_AKTIF") == "1",
        "kredensial": {
            "ipaymu": {"va_terisi": bool(_env("IPAYMU_VA")),
                       "api_key_terisi": bool(_env("IPAYMU_API_KEY")),
                       "sandbox": _env("IPAYMU_SANDBOX") == "1"},
            "duitku": {"merchant_code_terisi":
                       bool(_env("DUITKU_MERCHANT_CODE")),
                       "api_key_terisi": bool(_env("DUITKU_API_KEY")),
                       "sandbox": _env("DUITKU_SANDBOX") == "1"},
        },
        "provider_kredensial_lengkap": bool(va_ada and key_ada),
        "callback_url": callback_url(p),
        "menunggu_qris": {"jumlah": menunggu_qris[0],
                          "total_rp": menunggu_qris[1]},
        "lunas_qris": {"jumlah": lunas_qris[0], "total_rp": lunas_qris[1],
                       "fee_rp": lunas_qris[2]},
        "perlu_cek": perlu_cek,
        "ringkasan": ringkas,
    })
    return hasil


# ---------- validasi data pembeli ----------

def normalisasi_telepon(telepon):
    """Nomor HP Indonesia -> 08xxxxxxxxxx, atau '' bila tidak valid."""
    angka = re.sub(r"\D", "", str(telepon or ""))
    if angka.startswith("62"):
        angka = "0" + angka[2:]
    if re.fullmatch(r"08\d{8,13}", angka):
        return angka
    return ""


def email_valid(email):
    email = str(email or "").strip()
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}", email)) \
        and len(email) <= 254


def _mask_telepon(telepon):
    telepon = normalisasi_telepon(telepon)
    if not telepon:
        return ""
    return telepon[:4] + "****" + telepon[-3:]


# ---------- skema ----------

_KOLOM_INVOICE = (
    ("jenis", "TEXT DEFAULT 'topup'"),
    ("kredit", "INTEGER"),
    ("paket", "TEXT"),
    ("metode", "TEXT DEFAULT 'manual'"),
    ("catatan", "TEXT"),
    ("kedaluwarsa", "INTEGER"),
    ("diputus", "INTEGER"),
    ("idem", "TEXT"),
    ("gateway", "TEXT"),
    ("gateway_ref", "TEXT"),
    ("gateway_status", "TEXT"),
    ("gateway_signature_version", "TEXT"),
    ("qr_string", "TEXT"),
    ("fee_rp", "INTEGER"),
    ("paid_at", "INTEGER"),
    ("last_callback_at", "INTEGER"),
    ("last_check_at", "INTEGER"),
    ("last_error", "TEXT"),
    ("buyer_name", "TEXT"),
    ("buyer_email", "TEXT"),
    ("buyer_phone", "TEXT"),
)


def _tambah_kolom(c, tabel, kolom, tipe):
    ada = {r[1] for r in c.execute(f"PRAGMA table_info({tabel})")}
    if kolom not in ada:
        c.execute(f"ALTER TABLE {tabel} ADD COLUMN {kolom} {tipe}")


def migrasi(c):
    dompet.migrasi(c)
    c.execute("""CREATE TABLE IF NOT EXISTS invoice_topup(
        ref TEXT PRIMARY KEY, user INTEGER, jumlah_rp INTEGER,
        status TEXT DEFAULT 'menunggu', payment_url TEXT,
        reference TEXT, dibuat INTEGER, diperbarui INTEGER)""")
    for kolom, tipe in _KOLOM_INVOICE:
        _tambah_kolom(c, "invoice_topup", kolom, tipe)
    c.execute("""UPDATE invoice_topup SET kredit=jumlah_rp
                 WHERE kredit IS NULL""")
    c.execute("""UPDATE invoice_topup SET metode='qris'
                 WHERE (metode IS NULL OR metode='manual')
                   AND (gateway IS NOT NULL AND gateway<>'')""")
    c.execute("""CREATE UNIQUE INDEX IF NOT EXISTS idx_invoice_idem
                 ON invoice_topup(user, idem) WHERE idem IS NOT NULL""")
    c.execute("""CREATE INDEX IF NOT EXISTS idx_invoice_user
                 ON invoice_topup(user, dibuat DESC)""")
    c.execute("""CREATE INDEX IF NOT EXISTS idx_invoice_gateway_ref
                 ON invoice_topup(gateway, gateway_ref)""")
    # Profil web untuk aktivasi paket/storage (fitur.py juga membuat).
    c.execute("""CREATE TABLE IF NOT EXISTS web_profiles(
        uid INTEGER PRIMARY KEY, nama TEXT, bio TEXT, avatar TEXT,
        cover TEXT, paket TEXT DEFAULT 'Basic', paket_expires INTEGER,
        storage_quota INTEGER, dibuat INTEGER, diperbarui INTEGER)""")
    for kolom, tipe in (("nama", "TEXT"), ("bio", "TEXT"),
                        ("avatar", "TEXT"), ("cover", "TEXT"),
                        ("paket", "TEXT DEFAULT 'Basic'"),
                        ("paket_expires", "INTEGER"),
                        ("storage_quota", "INTEGER"),
                        ("telepon", "TEXT"),
                        ("dibuat", "INTEGER"),
                        ("diperbarui", "INTEGER"),
                        ("updated", "INTEGER")):
        _tambah_kolom(c, "web_profiles", kolom, tipe)


def _baris_invoice(c, ref):
    cur = c.execute("SELECT * FROM invoice_topup WHERE ref=?", (ref,))
    row = cur.fetchone()
    if not row:
        return None
    return {d[0]: row[i] for i, d in enumerate(cur.description)}


def _perbarui_kedaluwarsa(c, ref=None):
    kini = int(time.time())
    if ref:
        c.execute("""UPDATE invoice_topup SET status='kedaluwarsa',
                     diperbarui=? WHERE ref=? AND status='menunggu'
                     AND kedaluwarsa IS NOT NULL AND kedaluwarsa<?""",
                  (kini, ref, kini))
    else:
        c.execute("""UPDATE invoice_topup SET status='kedaluwarsa',
                     diperbarui=? WHERE status='menunggu'
                     AND kedaluwarsa IS NOT NULL AND kedaluwarsa<?""",
                  (kini, kini))


def serial_invoice(inv, admin=False):
    """Bentuk invoice untuk UI user/admin. QR string mentah tidak
    disebar ke daftar; UI mengambil gambar QR dari endpoint pemilik."""
    if not inv:
        return None
    metode = inv.get("metode") or "manual"
    status = inv.get("status") or "menunggu"
    gateway = inv.get("gateway") or ""
    hasil = {
        "ref": inv.get("ref"),
        "jenis": inv.get("jenis") or "topup",
        "jumlah_rp": inv.get("jumlah_rp"),
        "kredit": inv.get("kredit") or inv.get("jumlah_rp"),
        "paket": inv.get("paket"),
        "metode": metode,
        "gateway": gateway or None,
        "gateway_ref": inv.get("gateway_ref") or inv.get("reference"),
        "gateway_status": inv.get("gateway_status"),
        "status": status,
        "dibuat": inv.get("dibuat"),
        "kedaluwarsa": inv.get("kedaluwarsa"),
        "paid_at": inv.get("paid_at") or inv.get("diputus"),
        "fee_rp": inv.get("fee_rp"),
        "fee_perkiraan": (fee_perkiraan(gateway, inv.get("jumlah_rp"))
                          if metode == "qris" else 0),
        "payment_url": inv.get("payment_url")
        if status in STATUS_AKTIF_INVOICE else None,
        "qr_url": (f"/api/web/invoices/{inv.get('ref')}/qr.svg"
                   if inv.get("qr_string")
                   and status in STATUS_AKTIF_INVOICE else None),
        "buyer_phone_masked": _mask_telepon(inv.get("buyer_phone")),
        "last_error": inv.get("last_error"),
    }
    if admin:
        hasil["user"] = inv.get("user")
        hasil["buyer_email"] = inv.get("buyer_email")
        hasil["last_callback_at"] = inv.get("last_callback_at")
        hasil["last_check_at"] = inv.get("last_check_at")
    if metode == "qris":
        if status == "lunas":
            hasil["instruksi"] = ("Pembayaran QRIS terkonfirmasi. Kredit/"
                                  "paket sudah masuk otomatis.")
        elif status == "kedaluwarsa":
            hasil["instruksi"] = ("Invoice QRIS kedaluwarsa. Buat invoice "
                                  "baru; jangan bayar QR lama.")
        elif status in ("gagal", "ditolak"):
            hasil["instruksi"] = ("Invoice QRIS gagal/dibatalkan. Buat "
                                  "invoice baru atau pakai invoice manual.")
        elif status == "perlu_cek":
            hasil["instruksi"] = ("Status pembayaran sedang dicek ke "
                                  "gateway. Jangan bayar ulang; kredit "
                                  "masuk otomatis bila gateway "
                                  "mengonfirmasi pembayaran.")
        elif status == "refund_perlu_cek":
            hasil["instruksi"] = ("Gateway melaporkan refund. Admin "
                                  "sedang memeriksa invoice ini.")
        else:
            hasil["instruksi"] = ("Scan QRIS dengan e-wallet/m-banking "
                                  "lain. Bila dari HP yang sama, screenshot "
                                  "QR lalu bayar dari galeri aplikasi "
                                  "pembayaran. Kredit masuk otomatis "
                                  "setelah gateway mengonfirmasi.")
    return hasil


# ---------- aktivasi tepat sekali ----------

def _aktifkan_paket_tx(c, uid, paket_id):
    info = PAKET.get(paket_id or "")
    if not info:
        return
    kini = int(time.time())
    c.execute("INSERT OR IGNORE INTO web_profiles(uid) VALUES(?)", (uid,))
    row = c.execute("""SELECT paket, paket_expires, storage_quota
                       FROM web_profiles WHERE uid=?""", (uid,)).fetchone()
    paket_lama, expires_lama, quota_lama = row if row else (None, None, None)
    dasar = max(kini, expires_lama or 0)
    expires_baru = dasar + info["hari"] * 86400
    # Jangan menurunkan quota/nama paket yang masih aktif lebih tinggi
    # hanya karena user membeli paket lebih kecil untuk perpanjangan.
    if (expires_lama or 0) > kini and (quota_lama or 0) > info["storage_bytes"]:
        nama_paket, quota = paket_lama, quota_lama
    else:
        nama_paket, quota = info["nama"], info["storage_bytes"]
    c.execute("""UPDATE web_profiles SET paket=?, paket_expires=?,
                 storage_quota=?, diperbarui=?, updated=? WHERE uid=?""",
              (nama_paket, expires_baru, quota, kini, kini, uid))


def aktifkan_invoice(c, ref, fee_rp=None, gateway_ref=None, paid_at=None,
                     sumber="gateway"):
    """Aktifkan invoice lunas tepat sekali dalam satu transaksi.

    sumber='gateway' boleh mengaktifkan menunggu/kedaluwarsa/perlu_cek/
    gagal yang kemudian terkonfirmasi gateway dibayar. sumber='manual'
    hanya invoice manual menunggu (keputusan admin).
    Return (ok, kode, invoice_serial)."""
    migrasi(c)
    _perbarui_kedaluwarsa(c, ref)
    kini = int(time.time())
    c.execute("BEGIN IMMEDIATE")
    try:
        inv = _baris_invoice(c, ref)
        if not inv:
            c.execute("ROLLBACK")
            return False, "tidak_ditemukan", None
        metode = inv.get("metode") or "manual"
        topup_ref = f"{'qris' if metode == 'qris' else 'manual'}:{ref}"
        sudah_topup = c.execute("SELECT 1 FROM topup WHERE ref=?",
                                (topup_ref,)).fetchone()
        if inv["status"] == "lunas" and sudah_topup:
            c.execute("COMMIT")
            return True, "sudah_lunas", serial_invoice(inv)
        if sumber == "manual":
            if metode != "manual" or inv["status"] != "menunggu":
                c.execute("ROLLBACK")
                return False, "bukan_manual_menunggu", serial_invoice(inv)
        elif inv["status"] not in STATUS_AKTIF_INVOICE + ("gagal", "lunas"):
            c.execute("ROLLBACK")
            return False, "status_tidak_bisa", serial_invoice(inv)
        jumlah = inv.get("jumlah_rp")
        kredit = inv.get("kredit") or jumlah
        if (not isinstance(jumlah, int) or jumlah <= 0
                or not isinstance(kredit, int) or kredit <= 0):
            c.execute("ROLLBACK")
            return False, "nominal_rusak", serial_invoice(inv)
        waktu_bayar = int(paid_at or kini)
        c.execute("""UPDATE invoice_topup SET status='lunas',
                     gateway_status='paid', paid_at=?, diputus=?,
                     fee_rp=COALESCE(?, fee_rp),
                     gateway_ref=COALESCE(?, gateway_ref),
                     reference=COALESCE(?, reference),
                     last_error=NULL, diperbarui=? WHERE ref=?""",
                  (waktu_bayar, waktu_bayar, fee_rp, gateway_ref,
                   gateway_ref, kini, ref))
        if not sudah_topup:
            ket = (f"paket {PAKET[inv['paket']]['nama']} "
                   f"{'QRIS' if metode == 'qris' else 'manual'}"
                   if inv.get("paket") in PAKET else
                   f"topup {'QRIS' if metode == 'qris' else 'manual'}")
            dompet._catat_topup_kredit_tx(
                c, inv["user"], jumlah, kredit, topup_ref, ket)
            if inv.get("paket") in PAKET:
                _aktifkan_paket_tx(c, inv["user"], inv["paket"])
        inv = _baris_invoice(c, ref)
        c.execute("COMMIT")
        return True, "lunas", serial_invoice(inv)
    except Exception:
        c.execute("ROLLBACK")
        raise


def _tandai_gateway(c, ref, status_gateway, fee_rp=None, gateway_ref=None,
                    error=None):
    """Catat status gateway non-lunas tanpa menyentuh kredit."""
    migrasi(c)
    kini = int(time.time())
    inv = _baris_invoice(c, ref)
    if not inv or inv["status"] == "lunas":
        if inv and status_gateway == "refund":
            c.execute("""UPDATE invoice_topup SET status='refund_perlu_cek',
                         gateway_status='refund', last_callback_at=?,
                         last_error=?, diperbarui=? WHERE ref=?""",
                      (kini, error, kini, ref))
            return _baris_invoice(c, ref)
        return inv
    status_baru = inv["status"]
    kedaluwarsa = inv.get("kedaluwarsa")
    if status_gateway == "pending":
        if inv["status"] in ("kedaluwarsa", "gagal", "perlu_cek"):
            status_baru = "menunggu"
            kedaluwarsa = max(kedaluwarsa or 0, kini + 300)
    elif status_gateway == "expired":
        if inv["status"] in ("menunggu", "perlu_cek"):
            status_baru = "kedaluwarsa"
    elif status_gateway == "failed":
        if inv["status"] in ("menunggu", "perlu_cek"):
            status_baru = "gagal"
    elif status_gateway == "refund":
        status_baru = "refund_perlu_cek"
    elif status_gateway == "unknown":
        if inv["status"] in ("menunggu", "kedaluwarsa", "gagal"):
            status_baru = "perlu_cek"
    c.execute("""UPDATE invoice_topup SET status=?, gateway_status=?,
                 kedaluwarsa=?, fee_rp=COALESCE(?, fee_rp),
                 gateway_ref=COALESCE(?, gateway_ref),
                 reference=COALESCE(?, reference),
                 last_callback_at=?, last_error=?, diperbarui=?
                 WHERE ref=?""",
              (status_baru, status_gateway, kedaluwarsa, fee_rp,
               gateway_ref, gateway_ref, kini, error, kini, ref))
    return _baris_invoice(c, ref)


# ---------- HTTP gateway ----------

def _post_json(url, payload, headers=None):
    """POST JSON; return (http_status, dict). Dipisah agar uji bisa
    menggantinya tanpa jaringan. Timeout/jawaban rusak = ambigu."""
    data = payload if isinstance(payload, (bytes, bytearray)) \
        else json.dumps(payload, separators=(",", ":")).encode()
    req = urllib.request.Request(
        url, data=bytes(data), method="POST",
        headers={"Content-Type": "application/json",
                 "Accept": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            status = resp.status
            mentah = resp.read(1024 * 1024)
    except urllib.error.HTTPError as e:
        status = e.code
        mentah = e.read(1024 * 1024)
    except Exception as e:
        raise GatewayError(f"gateway tidak terjangkau: {type(e).__name__}",
                           ambigu=True)
    try:
        hasil = json.loads(mentah.decode("utf-8"))
    except Exception:
        raise GatewayError("jawaban gateway tidak terbaca", ambigu=True)
    if not isinstance(hasil, dict):
        raise GatewayError("jawaban gateway tidak valid", ambigu=True)
    return status, hasil


def _angka_int(nilai):
    """Angka gateway -> int persis, atau None bila pecahan/rusak."""
    if isinstance(nilai, bool) or nilai is None:
        return None
    if isinstance(nilai, int):
        return nilai
    try:
        angka = float(str(nilai).replace(",", ""))
    except (ValueError, OverflowError):
        return None
    return int(angka) if angka == int(angka) else None


def _ambil(data, *nama):
    for kunci in nama:
        if isinstance(data, dict) and data.get(kunci) not in (None, ""):
            return data.get(kunci)
    return None


def _parse_waktu(nilai):
    if nilai in (None, ""):
        return None
    angka = _angka_int(nilai)
    if angka and angka > 1000000000:
        return angka
    teks = str(nilai).strip()
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S",
                "%Y-%m-%d %H:%M", "%d-%m-%Y %H:%M:%S"):
        try:
            return int(datetime.strptime(teks[:19], fmt)
                       .replace(tzinfo=timezone.utc).timestamp())
        except ValueError:
            continue
    return None


# ---------- iPaymu ----------

def _ipaymu_base():
    return ("https://sandbox.ipaymu.com/api/v2" if sandbox("ipaymu")
            else "https://my.ipaymu.com/api/v2")


def _ipaymu_headers(body_bytes):
    va = _env("IPAYMU_VA")
    api_key = _env("IPAYMU_API_KEY")
    body_hash = hashlib.sha256(body_bytes).hexdigest()
    string_to_sign = f"POST:{va}:{body_hash}:{api_key}"
    signature = hmac.new(api_key.encode(), string_to_sign.encode(),
                         hashlib.sha256).hexdigest()
    return {"va": va, "signature": signature,
            "timestamp": datetime.now().strftime("%Y%m%d%H%M%S")}


def _ipaymu_post(path, payload):
    body = json.dumps(payload, separators=(",", ":")).encode()
    return _post_json(_ipaymu_base() + path, body, _ipaymu_headers(body))


def _ipaymu_buat(inv, nama, email, telepon):
    jam = max(1, (expiry_menit() + 59) // 60)
    payload = {
        "name": (nama or "Pengguna PIN MEDIA")[:100],
        "phone": telepon,
        "email": email,
        "amount": inv["jumlah_rp"],
        "notifyUrl": callback_url("ipaymu"),
        "expired": jam,
        "comments": (f"PIN MEDIA AI {inv['ref']} "
                     f"{inv.get('paket') or 'topup'}"),
        "referenceId": inv["ref"],
        "paymentMethod": "qris",
        "paymentChannel": "qris",
    }
    fee_direction = _env("IPAYMU_FEE_DIRECTION")
    if fee_direction:
        payload["feeDirection"] = fee_direction
    status, hasil = _ipaymu_post("/payment/direct", payload)
    data = hasil.get("Data") or hasil.get("data") or {}
    sukses = (status == 200 and isinstance(data, dict) and data
              and str(hasil.get("Status", hasil.get("status", 200)))
              in ("200", "success", "Success")
              and hasil.get("Success", hasil.get("success", True)) is not False)
    if not sukses:
        pesan = str(_ambil(hasil, "Message", "message", "Error", "error")
                    or f"HTTP {status}")[:200]
        raise GatewayError(f"iPaymu menolak invoice: {pesan}",
                           ambigu=status >= 500)
    ref_gateway = str(_ambil(data, "TransactionId", "transactionId",
                             "trx_id", "TrxId") or "")
    reference = str(_ambil(data, "ReferenceId", "referenceId",
                           "reference_id") or "")
    if reference and reference != inv["ref"]:
        raise GatewayError("reference iPaymu tidak cocok", ambigu=True)
    via = str(_ambil(data, "Via", "via", "Channel", "channel") or "").lower()
    if via and "qris" not in via:
        raise GatewayError("channel iPaymu bukan QRIS", ambigu=True)
    total = _angka_int(_ambil(data, "Total", "total", "Amount", "amount"))
    if total is not None and total != inv["jumlah_rp"]:
        # Fee tidak boleh dibebankan ke pembeli di atas nominal invoice.
        raise GatewayError(
            f"total iPaymu {_rp(total)} tidak sama nominal "
            f"{_rp(inv['jumlah_rp'])}; QR tidak ditampilkan", ambigu=True)
    qr = str(_ambil(data, "QrString", "qrString", "QRString", "QrCode",
                    "qr_code", "PaymentNo", "paymentNo", "payment_no")
             or "")
    payment_url = str(_ambil(data, "Url", "url", "PaymentUrl",
                             "paymentUrl", "payment_url") or "")
    qr_string = ""
    if qr.startswith("http://") or qr.startswith("https://"):
        payment_url = payment_url or qr
    elif qr.startswith("000201") or len(qr) >= 50:
        qr_string = qr
    if not ref_gateway or not (qr_string or payment_url):
        raise GatewayError("respons iPaymu tidak memuat QR/payment URL",
                           ambigu=True)
    return {
        "gateway_ref": ref_gateway,
        "qr_string": qr_string or None,
        "payment_url": payment_url or None,
        "fee_rp": _angka_int(_ambil(data, "Fee", "fee")),
        "kedaluwarsa": _parse_waktu(_ambil(data, "Expired", "expired",
                                           "expired_at")),
    }


def _ipaymu_status_dari(data):
    kode = _ambil(data, "status_code", "StatusCode", "Status", "status")
    teks = str(_ambil(data, "status", "StatusDesc", "status_desc",
                      "TransactionStatus", "transaction_status")
               or "").lower()
    if str(kode) == "1" or teks in ("berhasil", "success", "paid",
                                    "settled", "sukses"):
        return "paid"
    if str(kode) == "-2" or "expired" in teks or "kedaluwarsa" in teks:
        return "expired"
    if str(kode) == "0" or teks in ("pending", "menunggu"):
        return "pending"
    if "refund" in teks:
        return "refund"
    if teks in ("gagal", "failed", "cancel", "canceled", "cancelled"):
        return "failed"
    return "unknown"


def _ipaymu_cek(inv):
    ref_gateway = inv.get("gateway_ref") or inv.get("reference")
    if not ref_gateway:
        raise GatewayError("TransactionId iPaymu belum tersimpan",
                           ambigu=True)
    trx = int(ref_gateway) if str(ref_gateway).isdigit() else ref_gateway
    status, hasil = _ipaymu_post("/transaction", {"transactionId": trx})
    data = hasil.get("Data") or hasil.get("data") or hasil
    if status != 200 or not isinstance(data, dict) or not data:
        raise GatewayError(f"cek transaksi iPaymu gagal HTTP {status}",
                           ambigu=True)
    reference = str(_ambil(data, "ReferenceId", "referenceId",
                           "reference_id") or "")
    if reference and reference != inv["ref"]:
        raise GatewayError("reference cek iPaymu tidak cocok", ambigu=True)
    via = str(_ambil(data, "Via", "via", "Channel", "channel") or "").lower()
    if via and "qris" not in via:
        raise GatewayError("channel cek iPaymu bukan QRIS", ambigu=True)
    jumlah = _angka_int(_ambil(data, "SubTotal", "sub_total", "Amount",
                               "amount"))
    total = _angka_int(_ambil(data, "Total", "total"))
    if jumlah is None:
        jumlah = total
    return {
        "status": _ipaymu_status_dari(data),
        "jumlah_rp": jumlah,
        "total_rp": total,
        "fee_rp": _angka_int(_ambil(data, "Fee", "fee")),
        "gateway_ref": str(_ambil(data, "TransactionId", "transactionId",
                                  "trx_id") or ref_gateway),
        "paid_at": _parse_waktu(_ambil(data, "PaidAt", "paid_at",
                                       "paid_off")),
    }


def _ipaymu_callback_signature(params, dari_form=False):
    data = dict(params)
    data.pop("signature", None)
    if dari_form and "additional_info" not in data:
        data["additional_info"] = []
    for kunci in ("trx_id", "status_code", "transaction_status_code",
                  "paid_off"):
        if kunci in data:
            angka = _angka_int(data[kunci])
            if angka is not None:
                data[kunci] = angka
    if "is_escrow" in data and isinstance(data["is_escrow"], str):
        data["is_escrow"] = data["is_escrow"].lower() in ("1", "true", "yes")
    if isinstance(data.get("additional_info"), str):
        try:
            terparse = json.loads(data["additional_info"])
            data["additional_info"] = terparse if isinstance(terparse, list) \
                else [terparse]
        except ValueError:
            data["additional_info"] = [data["additional_info"]]
    mentah = json.dumps(data, sort_keys=True, separators=(",", ":"),
                        ensure_ascii=True).replace("/", "\\/")
    return hmac.new(_env("IPAYMU_VA").encode(), mentah.encode(),
                    hashlib.sha256).hexdigest()


# ---------- Duitku ----------

def _duitku_base():
    return ("https://sandbox.duitku.com/webapi/api/merchant"
            if sandbox("duitku")
            else "https://passport.duitku.com/webapi/api/merchant")


def _duitku_tanda(pesan):
    return hmac.new(_env("DUITKU_API_KEY").encode(), pesan.encode(),
                    hashlib.sha256).hexdigest()


def _duitku_metode():
    metode = _env("DUITKU_PAYMENT_METHOD", "SP").upper()
    return metode if metode in KODE_QRIS_DUITKU else "SP"


def _duitku_buat(inv, nama, email, telepon):
    merchant = _env("DUITKU_MERCHANT_CODE")
    metode = _duitku_metode()
    payload = {
        "merchantCode": merchant,
        "paymentAmount": inv["jumlah_rp"],
        "paymentMethod": metode,
        "merchantOrderId": inv["ref"],
        "productDetails": (f"PIN MEDIA AI "
                           f"{inv.get('paket') or 'top up kredit'}"),
        "email": email,
        "customerVaName": (nama or "Pengguna PIN MEDIA")[:20],
        "callbackUrl": callback_url("duitku"),
        "returnUrl": _env("QRIS_RETURN_URL", "https://pinmedia.biz.id/"),
        "expiryPeriod": expiry_menit(),
        "signatureVersion": "2",
        "signature": _duitku_tanda(
            f"{merchant}{inv['ref']}{inv['jumlah_rp']}{email}{metode}"),
    }
    if telepon:
        payload["phoneNumber"] = telepon
    status, hasil = _post_json(_duitku_base() + "/v2/inquiry", payload)
    if str(hasil.get("statusCode")) != "00":
        pesan = str(_ambil(hasil, "statusMessage", "message")
                    or f"HTTP {status}")[:200]
        raise GatewayError(f"Duitku menolak invoice: {pesan}",
                           ambigu=status >= 500)
    jumlah = _angka_int(_ambil(hasil, "amount", "paymentAmount"))
    if jumlah is not None and jumlah != inv["jumlah_rp"]:
        raise GatewayError("nominal Duitku tidak cocok", ambigu=True)
    payment_url = str(_ambil(hasil, "paymentUrl", "payment_url") or "")
    qr_string = str(_ambil(hasil, "qrString", "qr_string") or "")
    if not (payment_url or qr_string):
        raise GatewayError("respons Duitku tidak memuat QR/payment URL",
                           ambigu=True)
    return {
        "gateway_ref": str(_ambil(hasil, "reference") or "") or None,
        "qr_string": qr_string or None,
        "payment_url": payment_url or None,
        "fee_rp": _angka_int(_ambil(hasil, "fee")),
        "kedaluwarsa": None,
        "signature_version": "2",
    }


def _duitku_cek(inv):
    merchant = _env("DUITKU_MERCHANT_CODE")
    payload = {
        "merchantCode": merchant,
        "merchantOrderId": inv["ref"],
        "signature": _duitku_tanda(f"{merchant}{inv['ref']}"),
    }
    status, hasil = _post_json(_duitku_base() + "/transactionStatus",
                               payload)
    if status != 200 or not hasil:
        raise GatewayError(f"cek transaksi Duitku gagal HTTP {status}",
                           ambigu=True)
    if str(_ambil(hasil, "merchantOrderId") or inv["ref"]) != inv["ref"]:
        raise GatewayError("reference cek Duitku tidak cocok", ambigu=True)
    kode = str(_ambil(hasil, "statusCode") or "")
    pesan = str(_ambil(hasil, "statusMessage") or "").lower()
    if kode == "00":
        status_gateway = "paid"
    elif kode == "01":
        status_gateway = "pending"
    elif kode == "02":
        status_gateway = "expired" if "expir" in pesan else "failed"
    else:
        status_gateway = "unknown"
    return {
        "status": status_gateway,
        "jumlah_rp": _angka_int(_ambil(hasil, "amount")),
        "total_rp": _angka_int(_ambil(hasil, "amount")),
        "fee_rp": _angka_int(_ambil(hasil, "fee")),
        "gateway_ref": str(_ambil(hasil, "reference")
                           or inv.get("gateway_ref") or "") or None,
        "paid_at": None,
    }


# ---------- buat invoice QRIS ----------

def buat_invoice(c, uid, jumlah_rp=0, email="", nama="", telepon="",
                 paket="", idem="", catatan=""):
    """Buat invoice QRIS top up/paket. Return dict serial + status.

    status: menunggu | segera_hadir | gagal | perlu_cek | kedaluwarsa |
    lunas (bila idem lama sudah lunas). kode_http untuk route web."""
    migrasi(c)
    paket = str(paket or "").lower()
    if paket:
        if paket not in PAKET:
            return {"status": "gagal", "kode_http": 400,
                    "error": "Paket tidak dikenal."}
        jumlah_rp = PAKET[paket]["harga"]
        kredit = PAKET[paket]["kredit"]
        jenis = "paket"
    else:
        jumlah_rp = _angka_int(jumlah_rp)
        kredit = jumlah_rp
        jenis = "topup"
        if jumlah_rp not in NOMINAL_PILIHAN_QRIS:
            return {"status": "gagal", "kode_http": 400,
                    "error": ("Nominal QRIS: " + ", ".join(
                        _rp(n) for n in NOMINAL_PILIHAN_QRIS)
                        + ". Nominal Rp5.000 memakai invoice manual.")}
    if not aktif():
        return {"status": "segera_hadir", "kode_http": 503,
                "error": ("QRIS otomatis belum aktif. Pakai invoice "
                          "manual; kredit aktif setelah admin "
                          "memverifikasi.")}
    p = provider()
    email = str(email or "").strip().lower()
    telepon = normalisasi_telepon(telepon)
    if not email_valid(email):
        return {"status": "gagal", "kode_http": 400,
                "error": "Email pembeli wajib valid untuk invoice QRIS."}
    if p == "ipaymu" and not telepon:
        return {"status": "gagal", "kode_http": 400,
                "error": ("Nomor HP pembeli wajib untuk QRIS iPaymu "
                          "(format 08xxxxxxxxxx). Nomor dikirim ke "
                          "gateway untuk transaksi ini.")}
    idem = str(idem or "").strip()[:128] or None
    if idem:
        lama = c.execute(
            "SELECT ref FROM invoice_topup WHERE user=? AND idem=?",
            (uid, idem)).fetchone()
        if lama:
            _perbarui_kedaluwarsa(c, lama[0])
            inv = _baris_invoice(c, lama[0])
            if (inv["jumlah_rp"] != jumlah_rp
                    or (inv.get("paket") or "") != paket
                    or (inv.get("metode") or "manual") != "qris"):
                return {"status": "gagal", "kode_http": 409,
                        "error": ("Idempotency key sudah dipakai invoice "
                                  "lain. Muat ulang halaman.")}
            hasil = serial_invoice(inv)
            hasil["kode_http"] = 200
            if inv["status"] == "menunggu" and not (
                    inv.get("qr_string") or inv.get("payment_url")):
                hasil["error"] = ("Invoice sedang dibuat/dicek ke gateway. "
                                  "Jangan buat transaksi kedua.")
            return hasil
    ref = "PM" + uuid.uuid4().hex[:24].upper()
    kini = int(time.time())
    # iPaymu Direct expiry dalam jam; samakan expiry lokal dengan jam
    # yang benar-benar dikirim ke gateway.
    menit = expiry_menit()
    if p == "ipaymu":
        menit = max(1, (menit + 59) // 60) * 60
    kedaluwarsa = kini + menit * 60
    try:
        c.execute("""INSERT INTO invoice_topup(
            ref,user,jumlah_rp,kredit,jenis,paket,metode,catatan,status,
            gateway,gateway_status,kedaluwarsa,idem,buyer_name,buyer_email,
            buyer_phone,dibuat,diperbarui)
            VALUES(?,?,?,?,?,?,'qris',?,'menunggu',?,'pending',?,?,?,?,?,?,?)""",
                  (ref, uid, jumlah_rp, kredit, jenis, paket or None,
                   catatan or None, p, kedaluwarsa, idem,
                   (nama or "")[:100] or None, email, telepon or None,
                   kini, kini))
    except Exception:
        # Balapan idem yang sama: kembalikan invoice pemenang.
        if idem:
            lama = c.execute(
                "SELECT ref FROM invoice_topup WHERE user=? AND idem=?",
                (uid, idem)).fetchone()
            if lama:
                hasil = serial_invoice(_baris_invoice(c, lama[0]))
                hasil["kode_http"] = 200
                return hasil
        raise
    inv = _baris_invoice(c, ref)
    try:
        if p == "ipaymu":
            dibuat = _ipaymu_buat(inv, nama, email, telepon)
        else:
            dibuat = _duitku_buat(inv, nama, email, telepon)
    except GatewayError as e:
        status_baru = "perlu_cek" if e.ambigu else "gagal"
        c.execute("""UPDATE invoice_topup SET status=?,
                     gateway_status=?, last_error=?, diperbarui=?
                     WHERE ref=? AND status='menunggu'""",
                  (status_baru, "unknown" if e.ambigu else "failed",
                   e.pesan[:300], int(time.time()), ref))
        hasil = serial_invoice(_baris_invoice(c, ref))
        hasil.update({"kode_http": 502 if e.ambigu else 400,
                      "error": (e.pesan + ". Invoice manual tetap bisa "
                                "dipakai.")})
        return hasil
    expiry_gateway = dibuat.get("kedaluwarsa")
    if expiry_gateway and expiry_gateway > kini:
        kedaluwarsa = min(kedaluwarsa, expiry_gateway) \
            if p == "duitku" else expiry_gateway
    c.execute("""UPDATE invoice_topup SET gateway_ref=?, reference=?,
                 qr_string=?, payment_url=?, fee_rp=?,
                 gateway_signature_version=?, kedaluwarsa=?,
                 last_error=NULL, diperbarui=? WHERE ref=?""",
              (dibuat.get("gateway_ref"), dibuat.get("gateway_ref"),
               dibuat.get("qr_string"), dibuat.get("payment_url"),
               dibuat.get("fee_rp"), dibuat.get("signature_version"),
               kedaluwarsa, int(time.time()), ref))
    hasil = serial_invoice(_baris_invoice(c, ref))
    hasil["kode_http"] = 200
    return hasil


# ---------- cek status / rekonsiliasi ----------

def cek_status_invoice(c, ref, paksa=False):
    """Cek invoice QRIS ke gateway dan aktifkan bila terbukti lunas.

    Return dict serial + {cek: ...}. Polling dibatasi per invoice."""
    migrasi(c)
    _perbarui_kedaluwarsa(c, ref)
    inv = _baris_invoice(c, ref)
    if not inv:
        return {"status": "tidak_ditemukan", "kode_http": 404,
                "error": "Invoice tidak ditemukan."}
    hasil = serial_invoice(inv)
    hasil["kode_http"] = 200
    if (inv.get("metode") or "manual") != "qris" \
            or inv["status"] in ("lunas", "refund_perlu_cek"):
        hasil["cek"] = {"dilewati": True}
        return hasil
    p = inv.get("gateway") or provider()
    if not all(_kredensial(p)):
        hasil["cek"] = {"dilewati": True,
                        "alasan": "kredensial gateway belum lengkap"}
        return hasil
    kini = int(time.time())
    if not paksa and inv.get("last_check_at") \
            and kini - inv["last_check_at"] < JEDA_CEK_DETIK:
        hasil["cek"] = {"dilewati": True, "alasan": "baru saja dicek"}
        return hasil
    c.execute("UPDATE invoice_topup SET last_check_at=? WHERE ref=?",
              (kini, ref))
    try:
        cek = _ipaymu_cek(inv) if p == "ipaymu" else _duitku_cek(inv)
    except GatewayError as e:
        inv = _tandai_gateway(c, ref, "unknown", error=e.pesan[:300])
        hasil = serial_invoice(inv)
        hasil.update({"kode_http": 502, "cek": {"error": e.pesan}})
        return hasil
    if cek.get("jumlah_rp") is not None \
            and cek["jumlah_rp"] != inv["jumlah_rp"] \
            and cek.get("total_rp") != inv["jumlah_rp"]:
        inv = _tandai_gateway(
            c, ref, "unknown", fee_rp=cek.get("fee_rp"),
            gateway_ref=cek.get("gateway_ref"),
            error="nominal cek gateway tidak sama dengan invoice")
        hasil = serial_invoice(inv)
        hasil.update({"kode_http": 409,
                      "cek": {"status": "nominal_tidak_cocok"}})
        return hasil
    if cek["status"] == "paid":
        ok, kode, serial = aktifkan_invoice(
            c, ref, fee_rp=cek.get("fee_rp"),
            gateway_ref=cek.get("gateway_ref"),
            paid_at=cek.get("paid_at"), sumber="gateway")
        hasil = serial or serial_invoice(_baris_invoice(c, ref))
        hasil.update({"kode_http": 200 if ok else 409,
                      "cek": {"status": "paid", "kode": kode}})
        return hasil
    inv = _tandai_gateway(c, ref, cek["status"], fee_rp=cek.get("fee_rp"),
                          gateway_ref=cek.get("gateway_ref"))
    hasil = serial_invoice(inv)
    hasil.update({"kode_http": 200, "cek": {"status": cek["status"]}})
    return hasil


# ---------- webhook ----------

def _callback_ipaymu(c, params, headers, dari_form):
    if not all(_kredensial("ipaymu")):
        return 503, "QRIS iPaymu belum aktif"
    tanda = str((headers or {}).get("x-signature")
                or params.get("signature") or "").lower()
    harapan = _ipaymu_callback_signature(params, dari_form=dari_form)
    if not tanda or not hmac.compare_digest(tanda, harapan):
        return 400, "signature tidak valid"
    ref = str(params.get("reference_id") or params.get("referenceId")
              or "")
    inv = _baris_invoice(c, ref)
    if not inv or (inv.get("gateway") or "") != "ipaymu":
        return 404, "invoice tidak ditemukan"
    merchant = str(params.get("merchant") or "")
    if merchant and merchant != _env("IPAYMU_VA"):
        return 400, "merchant tidak cocok"
    via = str(params.get("via") or params.get("channel") or "").lower()
    if via and "qris" not in via:
        return 400, "channel bukan QRIS"
    if "is_sandbox" in params:
        flag = params["is_sandbox"]
        flag_bool = flag if isinstance(flag, bool) else \
            str(flag).lower() in ("1", "true", "yes")
        if flag_bool != sandbox("ipaymu"):
            return 400, "mode sandbox tidak cocok"
    trx = str(params.get("trx_id") or params.get("transactionId") or "")
    if inv.get("gateway_ref") and trx \
            and str(inv["gateway_ref"]) != trx:
        return 400, "transaction id tidak cocok"
    jumlah = _angka_int(params.get("sub_total") or params.get("amount"))
    total = _angka_int(params.get("total"))
    if jumlah is None:
        jumlah = total
    if jumlah is not None and jumlah != inv["jumlah_rp"] \
            and total != inv["jumlah_rp"]:
        return 400, "amount tidak sama dengan invoice"
    fee = _angka_int(params.get("fee"))
    if params.get("is_refund") in (True, 1, "1", "true", "True"):
        _tandai_gateway(c, ref, "refund", fee_rp=fee,
                        gateway_ref=trx or None,
                        error="gateway melaporkan refund")
        return 200, "OK"
    status_gateway = _ipaymu_status_dari(params)
    if inv["status"] == "lunas":
        return 200, "OK"
    # Konfirmasi server-to-server sebelum mengubah status apa pun.
    if not inv.get("gateway_ref") and trx:
        c.execute("""UPDATE invoice_topup SET gateway_ref=?, reference=?
                     WHERE ref=?""", (trx, trx, ref))
        inv = _baris_invoice(c, ref)
    cek = cek_status_invoice(c, ref, paksa=True)
    if cek.get("status") == "lunas":
        return 200, "OK"
    if status_gateway == "paid":
        # Callback bilang lunas tetapi cek belum membuktikan: minta
        # gateway mengirim ulang, jangan kredit dan jangan tutup.
        _tandai_gateway(c, ref, "unknown", fee_rp=fee,
                        gateway_ref=trx or None,
                        error="callback lunas belum terkonfirmasi cek "
                              "transaksi")
        return 503, "belum terkonfirmasi, kirim ulang"
    if cek.get("kode_http") not in (200,):
        return 503, "cek transaksi gagal, kirim ulang"
    return 200, "OK"


def _callback_duitku(c, params):
    if not all(_kredensial("duitku")):
        return 503, "QRIS Duitku belum aktif"
    merchant = _env("DUITKU_MERCHANT_CODE")
    ref = str(params.get("merchantOrderId") or "")
    inv = _baris_invoice(c, ref)
    if not inv or (inv.get("gateway") or "") != "duitku":
        return 404, "invoice tidak ditemukan"
    if str(params.get("merchantCode") or "") != merchant:
        return 400, "merchant tidak cocok"
    jumlah = _angka_int(params.get("amount"))
    if jumlah is None or jumlah != inv["jumlah_rp"]:
        return 400, "amount tidak sama dengan invoice"
    payment_code = str(params.get("paymentCode") or "").upper()
    if payment_code and payment_code not in KODE_QRIS_DUITKU:
        return 400, "channel bukan QRIS"
    reference = str(params.get("reference") or "")
    if inv.get("gateway_ref") and reference \
            and str(inv["gateway_ref"]) != reference:
        return 400, "reference tidak cocok"
    result = str(params.get("resultCode") or "")
    tanda = str(params.get("signature") or "").lower()
    if (inv.get("gateway_signature_version") or "") == "2":
        pesan = (f"{merchant}{params.get('amount')}{ref}{reference}"
                 f"{payment_code}{result}"
                 f"{params.get('publisherOrderId') or ''}")
    else:
        pesan = f"{merchant}{params.get('amount')}{ref}"
    if not hmac.compare_digest(tanda, _duitku_tanda(pesan)):
        return 400, "signature tidak valid"
    if inv["status"] == "lunas":
        return 200, "OK"
    cek = cek_status_invoice(c, ref, paksa=True)
    if cek.get("status") == "lunas":
        return 200, "OK"
    if result == "00":
        _tandai_gateway(c, ref, "unknown",
                        gateway_ref=reference or None,
                        error="callback lunas belum terkonfirmasi cek "
                              "transaksi")
        return 503, "belum terkonfirmasi, kirim ulang"
    if cek.get("kode_http") not in (200,):
        return 503, "cek transaksi gagal, kirim ulang"
    return 200, "OK"


def proses_callback(c, params, headers=None, provider_nama=None,
                    dari_form=False):
    """Webhook gateway. Return (http_code, teks). Idempotent."""
    migrasi(c)
    params = params if isinstance(params, dict) else {}
    headers = {str(k).lower(): v for k, v in (headers or {}).items()}
    p = provider_nama or provider()
    if p == "ipaymu":
        return _callback_ipaymu(c, params, headers, dari_form)
    if p == "duitku":
        return _callback_duitku(c, params)
    return 503, "QRIS belum aktif"


# ---------- render QR ----------

def qr_svg(qr_string):
    import segno
    buf = io.BytesIO()
    segno.make(qr_string, error="m").save(
        buf, kind="svg", scale=6, border=2, dark="#111111",
        light="#ffffff")
    return buf.getvalue()


def qr_png(qr_string):
    import segno
    buf = io.BytesIO()
    segno.make(qr_string, error="m").save(
        buf, kind="png", scale=8, border=2, dark="#111111",
        light="#ffffff")
    return buf.getvalue()
