"""Stok kredit supplier internal — KHUSUS Admin PIN MEDIA.

Saldo stok adalah modal generate di akun supplier (bukan saldo user,
bukan saldo admin sebagai pengguna). Modul ini hanya dipanggil dari
jalur admin (panel web admin + panel bot admin) dan dari cek stok
sebelum generate. Datanya tidak pernah masuk respons publik/user:
nama supplier, saldo stok, dan riwayat pemakaian hanya untuk admin.

Riwayat pemakaian diturunkan dari snapshot saldo: setiap cek stok
yang saldonya berubah (atau snapshot terakhir >1 jam) dicatat.
Delta negatif = pemakaian generate, delta positif = top-up stok.
"""
import os
import time

AMBANG_BAWAAN = 5000      # kredit: di bawah ini peringatan "rendah"
KRITIS_BAWAAN = 1000      # kredit: di bawah ini peringatan "kritis"
JEDA_SNAPSHOT = 3600      # detik: snapshot ulang walau saldo tetap


def _angka_env(nama, bawaan):
    try:
        nilai = int(str(os.environ.get(nama, "")).strip())
        return nilai if nilai > 0 else bawaan
    except (TypeError, ValueError):
        return bawaan


def ambang():
    return _angka_env("SUPPLIER_STOCK_LOW_CREDITS", AMBANG_BAWAAN)


def ambang_kritis():
    nilai = _angka_env("SUPPLIER_STOCK_CRITICAL_CREDITS", KRITIS_BAWAAN)
    return min(nilai, ambang())


def migrasi(c):
    c.execute(
        "CREATE TABLE IF NOT EXISTS supplier_stock_log("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, "
        "saldo INTEGER, delta INTEGER, sumber TEXT)")
    c.execute(
        "CREATE INDEX IF NOT EXISTS idx_supplier_stock_ts "
        "ON supplier_stock_log(ts)")


def level(saldo):
    """aman / rendah / kritis / tidak_diketahui dari saldo stok."""
    if saldo is None:
        return "tidak_diketahui"
    if saldo < ambang_kritis():
        return "kritis"
    if saldo < ambang():
        return "rendah"
    return "aman"


def peringatan(saldo):
    lvl = level(saldo)
    if lvl == "kritis":
        return (f"Stok supplier KRITIS: {saldo:,} kredit "
                f"(di bawah {ambang_kritis():,}). Segera top-up stok "
                "agar generate user tidak berhenti.").replace(",", ".")
    if lvl == "rendah":
        return (f"Stok supplier rendah: {saldo:,} kredit "
                f"(di bawah ambang {ambang():,}). Siapkan top-up stok."
                ).replace(",", ".")
    if lvl == "tidak_diketahui":
        return "Stok supplier belum bisa dicek (supplier tidak terjangkau)."
    return ""


def catat(c, saldo, sumber="", sekarang=None):
    """Catat snapshot bila saldo berubah / snapshot lama. Return delta."""
    migrasi(c)
    sekarang = int(sekarang or time.time())
    saldo = int(saldo)
    terakhir = c.execute(
        "SELECT ts, saldo FROM supplier_stock_log "
        "ORDER BY id DESC LIMIT 1").fetchone()
    if terakhir and terakhir[1] == saldo and \
            sekarang - int(terakhir[0] or 0) < JEDA_SNAPSHOT:
        return 0
    delta = saldo - int(terakhir[1]) if terakhir else 0
    c.execute(
        "INSERT INTO supplier_stock_log(ts,saldo,delta,sumber) "
        "VALUES(?,?,?,?)",
        (sekarang, saldo, delta, str(sumber or "")[:40]))
    c.commit()
    return delta


def _pemakaian(c, sejak):
    baris = c.execute(
        "SELECT COALESCE(SUM(-delta),0) FROM supplier_stock_log "
        "WHERE delta<0 AND ts>=?", (sejak,)).fetchone()
    return int(baris[0] or 0)


def ringkasan(c, saldo=None, diperiksa=None, terjangkau=True,
              batas_riwayat=30, sekarang=None):
    """Data stok untuk panel admin saja."""
    migrasi(c)
    sekarang = int(sekarang or time.time())
    riwayat = []
    for ts, sal, delta, sumber in c.execute(
            "SELECT ts,saldo,delta,sumber FROM supplier_stock_log "
            "ORDER BY id DESC LIMIT ?", (int(batas_riwayat),)).fetchall():
        delta = int(delta or 0)
        riwayat.append({
            "ts": int(ts or 0), "saldo": int(sal or 0), "delta": delta,
            "jenis": ("pemakaian" if delta < 0 else
                      "top_up" if delta > 0 else "cek"),
            "sumber": sumber or ""})
    if saldo is None and riwayat:
        saldo = riwayat[0]["saldo"]
        diperiksa = diperiksa or riwayat[0]["ts"]
    return {
        "saldo": saldo,
        "terjangkau": bool(terjangkau),
        "diperiksa": diperiksa,
        "ambang_rendah": ambang(),
        "ambang_kritis": ambang_kritis(),
        "level": level(saldo if terjangkau else None),
        "peringatan": peringatan(saldo if terjangkau else None),
        "pemakaian_7_hari": _pemakaian(c, sekarang - 7 * 86400),
        "pemakaian_30_hari": _pemakaian(c, sekarang - 30 * 86400),
        "riwayat": riwayat,
    }
