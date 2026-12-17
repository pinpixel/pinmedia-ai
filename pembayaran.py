#!/usr/bin/env python3
"""Top up QRIS PIN MEDIA AI lewat payment gateway (Duitku v2).

NONAKTIF secara bawaan. Integrasi baru jalan bila SEMUA terisi di
environment / .env server (tidak pernah di kode/repo):

- QRIS_AKTIF=1
- DUITKU_MERCHANT_CODE
- DUITKU_API_KEY
Opsional: DUITKU_SANDBOX=1, DUITKU_PAYMENT_METHOD (bawaan "SP" =
QRIS ShopeePay), QRIS_CALLBACK_URL, QRIS_RETURN_URL.

Selama belum aktif: buat_invoice() menolak dengan status
"segera_hadir" dan webhook menolak semua callback, sehingga UI
menampilkan top up QRIS sebagai segera hadir.

Keamanan:
- Invoice dicatat dulu di DB (status 'menunggu') sebelum gateway
  dihubungi; merchantOrderId unik = ref idempotency.
- Callback diverifikasi tanda tangannya (HMAC-SHA256 dengan API key
  sebagai kunci, pesan merchantCode+amount+merchantOrderId, sesuai
  skema Duitku API v2) dengan perbandingan constant-time, jumlah
  harus sama persis dengan invoice, dan kredit hanya masuk tepat
  sekali lewat transisi invoice menunggu -> lunas + ref unik di
  dompet.catat_topup (callback ganda tidak menggandakan kredit).

CATATAN sebelum mengaktifkan di produksi: cocokkan ulang skema
tanda tangan dan kode metode QRIS dengan dokumentasi resmi Duitku
terbaru dan uji di sandbox; skema lama (MD5) sudah tidak dipakai.
"""
import hashlib, hmac, json, os, time, urllib.request, uuid

import dompet

NOMINAL_MIN = 5000
NOMINAL_MAKS = 1000000
NOMINAL_PILIHAN = (5000, 10000, 20000, 50000, 100000, 200000)


def _env(nama, bawaan=""):
    return os.environ.get(nama, bawaan).strip()


def aktif():
    """True hanya bila diaktifkan eksplisit DAN kredensial lengkap."""
    return (_env("QRIS_AKTIF") == "1"
            and bool(_env("DUITKU_MERCHANT_CODE"))
            and bool(_env("DUITKU_API_KEY")))


def _tanda_tangan(pesan):
    kunci = _env("DUITKU_API_KEY").encode()
    return hmac.new(kunci, pesan.encode(), hashlib.sha256).hexdigest()


def migrasi(c):
    c.execute("""CREATE TABLE IF NOT EXISTS invoice_topup(
        ref TEXT PRIMARY KEY, user INTEGER, jumlah_rp INTEGER,
        status TEXT DEFAULT 'menunggu', payment_url TEXT,
        reference TEXT, dibuat INTEGER, diperbarui INTEGER)""")


def _url_gateway():
    if _env("DUITKU_SANDBOX") == "1":
        return "https://sandbox.duitku.com/webapi/api/merchant/v2/inquiry"
    return "https://passport.duitku.com/webapi/api/merchant/v2/inquiry"


def _kirim_ke_gateway(payload):
    """Satu-satunya panggilan jaringan ke gateway; dipisah agar uji
    logika bisa menggantinya tanpa jaringan."""
    req = urllib.request.Request(
        _url_gateway(), data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def buat_invoice(c, uid, jumlah_rp, email="", nama=""):
    """Buat invoice top up. Return dict:
    {status: 'segera_hadir'} bila gateway belum aktif;
    {status: 'menunggu', ref, jumlah_rp, payment_url} bila berhasil;
    {status: 'gagal', error} bila gateway menolak/gagal dihubungi
    (invoice ditandai gagal, tidak ada kredit yang masuk)."""
    migrasi(c)
    jumlah_rp = int(jumlah_rp)
    if not (NOMINAL_MIN <= jumlah_rp <= NOMINAL_MAKS):
        return {"status": "gagal",
                "error": f"Nominal top up Rp{NOMINAL_MIN:,}-Rp{NOMINAL_MAKS:,}.".replace(",", ".")}
    if not aktif():
        return {"status": "segera_hadir",
                "error": "Top up QRIS segera hadir. Untuk sekarang hubungi admin PIN MEDIA."}
    ref = "PM" + uuid.uuid4().hex[:24].upper()
    kini = int(time.time())
    c.execute("""INSERT INTO invoice_topup(ref,user,jumlah_rp,status,dibuat,diperbarui)
                 VALUES(?,?,?,'menunggu',?,?)""", (ref, uid, jumlah_rp, kini, kini))
    merchant = _env("DUITKU_MERCHANT_CODE")
    payload = {
        "merchantCode": merchant,
        "paymentAmount": jumlah_rp,
        "paymentMethod": _env("DUITKU_PAYMENT_METHOD", "SP"),
        "merchantOrderId": ref,
        "productDetails": f"Top up {jumlah_rp} kredit PIN MEDIA AI",
        "email": email or "pengguna@pinmedia.biz.id",
        "customerVaName": (nama or "Pengguna PIN MEDIA")[:20],
        "callbackUrl": _env("QRIS_CALLBACK_URL",
                            "https://pinmedia.biz.id/webhook/duitku"),
        "returnUrl": _env("QRIS_RETURN_URL", "https://pinmedia.biz.id/"),
        "expiryPeriod": 60,
        "signature": _tanda_tangan(f"{merchant}{ref}{jumlah_rp}"),
    }
    try:
        hasil = _kirim_ke_gateway(payload)
    except Exception:
        c.execute("UPDATE invoice_topup SET status='gagal', diperbarui=? WHERE ref=?",
                  (int(time.time()), ref))
        return {"status": "gagal",
                "error": "Gateway pembayaran tidak terjangkau. Coba lagi nanti."}
    url = hasil.get("paymentUrl") or hasil.get("payment_url") or ""
    if str(hasil.get("statusCode")) != "00" or not url:
        c.execute("UPDATE invoice_topup SET status='gagal', diperbarui=? WHERE ref=?",
                  (int(time.time()), ref))
        return {"status": "gagal",
                "error": "Gateway menolak invoice. Coba nominal lain / hubungi admin."}
    c.execute("""UPDATE invoice_topup SET payment_url=?, reference=?, diperbarui=?
                 WHERE ref=?""",
              (url, str(hasil.get("reference") or ""), int(time.time()), ref))
    return {"status": "menunggu", "ref": ref, "jumlah_rp": jumlah_rp,
            "payment_url": url}


def proses_callback(c, params):
    """Proses callback gateway. Return (http_code, teks_respons).

    Idempotent: callback lunas yang sama dikirim ulang tetap 200
    tanpa kredit ganda. Tanda tangan salah / jumlah beda -> 400.
    Gateway nonaktif -> 503 (tidak ada kredit yang bisa masuk)."""
    migrasi(c)
    if not aktif():
        return 503, "QRIS belum aktif"
    merchant = _env("DUITKU_MERCHANT_CODE")
    kode_merchant = str(params.get("merchantCode") or "")
    ref = str(params.get("merchantOrderId") or "")
    try:
        jumlah_float = float(str(params.get("amount") or "0"))
        if jumlah_float != int(jumlah_float):
            return 400, "amount tidak valid"
        jumlah = int(jumlah_float)
    except (ValueError, OverflowError):
        return 400, "amount tidak valid"
    tanda = str(params.get("signature") or "").lower()
    harapan = _tanda_tangan(f"{merchant}{jumlah}{ref}")
    if kode_merchant != merchant or not hmac.compare_digest(tanda, harapan):
        return 400, "signature tidak valid"
    row = c.execute("SELECT user,jumlah_rp,status FROM invoice_topup WHERE ref=?",
                    (ref,)).fetchone()
    if not row:
        return 404, "invoice tidak ditemukan"
    uid, jumlah_invoice, status = row
    if jumlah != jumlah_invoice:
        return 400, "amount tidak sama dengan invoice"
    result = str(params.get("resultCode") or "")
    if result != "00":
        # Gagal/kedaluwarsa: hanya invoice menunggu yang ditutup.
        c.execute("""UPDATE invoice_topup SET status='gagal', diperbarui=?
                     WHERE ref=? AND status='menunggu'""",
                  (int(time.time()), ref))
        return 200, "OK"
    # Klaim lunas tepat sekali; callback ganda berhenti di sini.
    c.execute("BEGIN IMMEDIATE")
    try:
        cur = c.execute("""UPDATE invoice_topup SET status='lunas', diperbarui=?
                           WHERE ref=? AND status='menunggu'""",
                        (int(time.time()), ref))
        c.execute("COMMIT")
    except Exception:
        c.execute("ROLLBACK"); raise
    # Kredit masuk 1:1 + poin referral pengajak, idempotent per ref.
    # Dipanggil juga pada callback ulang invoice yang sudah lunas:
    # bila proses sempat mati setelah klaim lunas tetapi sebelum
    # kredit masuk, callback ulang memulihkannya tanpa menggandakan
    # (ref topup unik di dompet).
    dompet.catat_topup(c, uid, jumlah_invoice, f"qris:{ref}",
                       "topup QRIS")
    return 200, "OK"
