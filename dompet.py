#!/usr/bin/env python3
"""Dompet PIN MEDIA AI: kredit atomik, order, dan ledger poin.

Aturan (keputusan CEO 17 Des 2026):
- Kredit khusus generate. 1 kredit = Rp1.
- Poin terpisah dari kredit. 1 poin = Rp1.
- Referral: pengajak dapat poin 10% dari nilai rupiah top up rujukan.
- Royalti marketplace: kreator menerima 80% harga formula sebagai poin.
- Generate tidak memberi poin. Saldo poin lama tetap berlaku.
- Tukar poin -> kredit 1:1. Cair rupiah minimal Rp50.000,
  status menunggu -> dibayar/ditolak (ditolak = poin kembali).
- Top up di-refund -> poin referral ditarik kembali (clawback),
  saldo poin boleh minus (utang poin) bila sudah terlanjur dicairkan.

Keamanan saldo:
- Semua mutasi dalam satu transaksi BEGIN IMMEDIATE; potong kredit/poin
  memakai UPDATE bersyarat (saldo >= jumlah) sehingga race dan
  double-submit tidak bisa membuat saldo minus.
- Setiap mutasi ledger punya `ref` unik (idempotency key): panggilan
  ulang dengan ref sama tidak menggandakan mutasi.
- Order dibuat di DB (status 'dibuat', kredit sudah dipotong atomik)
  SEBELUM generate Muller dimulai. Gagal/timeout -> refund tepat
  sekali lewat transisi status yang diklaim atomik.
"""
import os, sqlite3, time, uuid

POIN_REFERRAL_PERSEN = 10
CAIR_MINIMAL = 50000
ORDER_TIMEOUT_DETIK = int(os.environ.get("ORDER_TIMEOUT_DETIK", "7200"))


def koneksi(path):
    c = sqlite3.connect(path, timeout=30, isolation_level=None)
    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA busy_timeout=30000")
    c.execute("PRAGMA foreign_keys=ON")
    return c


def _kolom(c, tabel):
    return {r[1] for r in c.execute(f"PRAGMA table_info({tabel})")}


def _tambah_kolom(c, tabel, kolom, tipe):
    if kolom not in _kolom(c, tabel):
        c.execute(f"ALTER TABLE {tabel} ADD COLUMN {kolom} {tipe}")


def migrasi(c):
    """Idempotent; aman dipanggil tiap start."""
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, kredit INTEGER DEFAULT 0, pengajak INTEGER, komisi INTEGER DEFAULT 0)")
    _tambah_kolom(c, "users", "poin", "INTEGER DEFAULT 0")
    c.execute("CREATE TABLE IF NOT EXISTS trx(id INTEGER PRIMARY KEY AUTOINCREMENT, user INTEGER, jumlah INTEGER, ket TEXT, ts INTEGER)")
    _tambah_kolom(c, "trx", "ref", "TEXT")
    # Saldo sesudah mutasi (diisi penyesuaian admin) agar balasan
    # idempotent mengembalikan saldo hasil yang sama persis.
    _tambah_kolom(c, "trx", "saldo_setelah", "INTEGER")
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_trx_ref ON trx(ref) WHERE ref IS NOT NULL")
    c.execute("""CREATE TABLE IF NOT EXISTS poin_trx(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user INTEGER, jumlah INTEGER,
        ket TEXT, ref TEXT UNIQUE, ts INTEGER)""")
    _tambah_kolom(c, "poin_trx", "saldo_setelah", "INTEGER")
    c.execute("""CREATE TABLE IF NOT EXISTS orders(
        oid TEXT PRIMARY KEY, uid INTEGER, chat INTEGER, cbkey TEXT,
        harga INTEGER, status TEXT)""")
    for kol, tipe in (("prompt", "TEXT"), ("source", "TEXT"), ("url", "TEXT"),
                      ("idem", "TEXT"), ("muller_oid", "TEXT"), ("jenis", "TEXT"),
                      ("dibuat", "INTEGER"), ("diperbarui", "INTEGER"),
                      ("kirim_telegram", "INTEGER DEFAULT 0"),
                      ("telegram_terkirim", "INTEGER DEFAULT 0"),
                      ("deadline", "INTEGER"),
                      ("queue_ahead", "INTEGER"),
                      ("progress", "INTEGER"),
                      ("supplier_status", "TEXT"), ("rasio", "TEXT"),
                      ("durasi", "INTEGER"), ("resolusi", "TEXT"),
                      ("mode_generate", "TEXT")):
        _tambah_kolom(c, "orders", kol, tipe)
    c.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_orders_idem ON orders(uid, idem) WHERE idem IS NOT NULL")
    c.execute("""CREATE TABLE IF NOT EXISTS topup(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user INTEGER, jumlah_rp INTEGER,
        status TEXT DEFAULT 'paid', ref TEXT UNIQUE, pengajak INTEGER,
        poin_referral INTEGER DEFAULT 0, ts INTEGER)""")
    # Kredit yang benar-benar diberikan bisa lebih besar dari rupiah
    # pada paket berbonus; refund harus menarik angka ini, bukan
    # hanya jumlah_rp. Baris lama diisi 1:1.
    _tambah_kolom(c, "topup", "kredit", "INTEGER")
    c.execute("UPDATE topup SET kredit=jumlah_rp WHERE kredit IS NULL")
    c.execute("""CREATE TABLE IF NOT EXISTS pencairan(
        id INTEGER PRIMARY KEY AUTOINCREMENT, user INTEGER, jumlah INTEGER,
        status TEXT DEFAULT 'menunggu', ref TEXT UNIQUE, ts INTEGER,
        diputus INTEGER)""")
    # Order lama (sebelum tahap 2): oid adalah id Muller, belum ada cap waktu.
    c.execute("UPDATE orders SET muller_oid=oid WHERE muller_oid IS NULL AND status='processing'")
    c.execute("UPDATE orders SET dibuat=? WHERE dibuat IS NULL", (int(time.time()),))
    c.execute("UPDATE orders SET deadline=dibuat+? WHERE deadline IS NULL",
              (ORDER_TIMEOUT_DETIK,))


def _pastikan_user(c, uid):
    c.execute("INSERT OR IGNORE INTO users(id) VALUES(?)", (uid,))


def _ledger_kredit(c, uid, jumlah, ket, ref):
    # Dipanggil setelah saldo diubah di transaksi yang sama, jadi
    # saldo_setelah adalah saldo persis sesudah mutasi ini.
    row = c.execute("SELECT kredit FROM users WHERE id=?", (uid,)).fetchone()
    c.execute("INSERT INTO trx(user,jumlah,ket,ts,ref,saldo_setelah) "
              "VALUES(?,?,?,?,?,?)",
              (uid, jumlah, ket, int(time.time()), ref,
               int(row[0] or 0) if row else None))


def _ledger_poin(c, uid, jumlah, ket, ref):
    row = c.execute("SELECT poin FROM users WHERE id=?", (uid,)).fetchone()
    c.execute("INSERT INTO poin_trx(user,jumlah,ket,ref,ts,saldo_setelah) "
              "VALUES(?,?,?,?,?,?)",
              (uid, jumlah, ket, ref, int(time.time()),
               int(row[0] or 0) if row else None))


def saldo_kredit(c, uid):
    _pastikan_user(c, uid)
    return c.execute("SELECT kredit FROM users WHERE id=?", (uid,)).fetchone()[0]


def saldo_poin(c, uid):
    _pastikan_user(c, uid)
    return c.execute("SELECT poin FROM users WHERE id=?", (uid,)).fetchone()[0]


def daftar_ledger(c, uid, jenis="kredit", batas=50, before_id=None):
    """Ledger rinci kredit/poin, terbaru dulu, cursor before_id."""
    migrasi(c)
    jenis = str(jenis or "kredit").strip().lower()
    if jenis not in ("kredit", "poin"):
        return None
    try:
        batas = max(1, min(int(batas or 50), 200))
    except Exception:
        batas = 50
    tabel = "trx" if jenis == "kredit" else "poin_trx"
    sql = (f"SELECT id,jumlah,ket,ref,ts,saldo_setelah FROM {tabel} "
           "WHERE user=?")
    params = [uid]
    if before_id not in (None, ""):
        try:
            params.append(int(before_id))
        except Exception:
            return None
        sql += " AND id<?"
    sql += " ORDER BY id DESC LIMIT ?"
    params.append(batas + 1)
    rows = c.execute(sql, params).fetchall()
    ada_lagi = len(rows) > batas
    rows = rows[:batas]
    return {
        "jenis": jenis,
        "saldo": saldo_kredit(c, uid) if jenis == "kredit"
                 else saldo_poin(c, uid),
        "ledger": [{"id": r[0], "jumlah": r[1], "keterangan": r[2],
                    "ref": r[3], "ts": r[4], "saldo_setelah": r[5]}
                   for r in rows],
        "next_before_id": rows[-1][0] if ada_lagi and rows else None,
    }


def tambah_kredit(c, uid, jumlah, ket, ref=None):
    """Kredit masuk, idempotent per ref. Return True bila mutasi baru."""
    if not isinstance(jumlah, int) or isinstance(jumlah, bool) or jumlah <= 0:
        return False
    ref = ref or ("kredit:" + uuid.uuid4().hex)
    c.execute("BEGIN IMMEDIATE")
    try:
        if c.execute("SELECT 1 FROM trx WHERE ref=?", (ref,)).fetchone():
            c.execute("COMMIT"); return False
        _pastikan_user(c, uid)
        c.execute("UPDATE users SET kredit=kredit+? WHERE id=?", (jumlah, uid))
        _ledger_kredit(c, uid, jumlah, ket, ref)
        c.execute("COMMIT"); return True
    except Exception:
        c.execute("ROLLBACK"); raise


def potong_kredit(c, uid, jumlah, ket, ref=None):
    """Potong atomik; False bila saldo kurang. Idempotent per ref:
    ref yang sudah tercatat dianggap sudah terpotong (True)."""
    if jumlah <= 0:
        return True
    ref = ref or ("potong:" + uuid.uuid4().hex)
    c.execute("BEGIN IMMEDIATE")
    try:
        if c.execute("SELECT 1 FROM trx WHERE ref=?", (ref,)).fetchone():
            c.execute("COMMIT"); return True
        _pastikan_user(c, uid)
        cur = c.execute("UPDATE users SET kredit=kredit-? WHERE id=? AND kredit>=?",
                        (jumlah, uid, jumlah))
        if cur.rowcount != 1:
            c.execute("ROLLBACK"); return False
        _ledger_kredit(c, uid, -jumlah, ket, ref)
        c.execute("COMMIT"); return True
    except Exception:
        c.execute("ROLLBACK"); raise


BATAS_PENYESUAIAN_ADMIN = 10_000_000


def penyesuaian_kredit_admin(c, uid, jumlah, alasan, admin_uid,
                             idempotency_key):
    """Tambah/kurangi kredit manual oleh admin (bonus/koreksi/refund).

    BUKAN top up berbayar: tidak membuat baris topup/invoice dan tidak
    memicu poin referral. Mutasi tercatat di ledger kredit (trx) dengan
    keterangan "Penyesuaian admin: <alasan> (admin uid <admin_uid>)"
    dan ref unik dari idempotency_key, dalam satu transaksi
    BEGIN IMMEDIATE: cek user ada + cek saldo cukup + ubah saldo +
    tulis ledger atomik, jadi pengurangan tidak bisa membuat saldo
    negatif dan request ulang dengan kunci sama tidak menggandakan.

    Return (kode_http, dict): 200 {ok, uid, jumlah, saldo, duplikat},
    400 input tidak valid, 402 saldo tidak cukup untuk dikurangi,
    404 user target tidak ada (tidak dibuat diam-diam),
    409 idempotency_key sudah dipakai untuk penyesuaian lain.
    """
    if type(uid) is not int or uid == 0:
        return 400, {"error": "uid target wajib bilangan bulat bukan nol."}
    if type(jumlah) is not int or jumlah == 0:
        return 400, {"error": "Jumlah kredit wajib bilangan bulat bukan nol "
                              "(positif = tambah, negatif = kurangi)."}
    if abs(jumlah) > BATAS_PENYESUAIAN_ADMIN:
        return 400, {"error": "Jumlah per penyesuaian maksimal "
                              f"{BATAS_PENYESUAIAN_ADMIN:,} kredit.".replace(",", ".")}
    if not isinstance(alasan, str) or not alasan.strip():
        return 400, {"error": "Alasan penyesuaian wajib diisi."}
    alasan = " ".join(alasan.split())[:200]
    if (not isinstance(idempotency_key, str)
            or not 8 <= len(idempotency_key.strip()) <= 80
            or any(not (ch.isalnum() or ch in "._:-")
                   for ch in idempotency_key.strip())):
        return 400, {"error": "idempotency_key wajib ada (8-80 karakter "
                              "huruf/angka/._:-)."}
    if type(admin_uid) is not int or admin_uid == 0:
        return 400, {"error": "Admin pelaku tidak valid."}
    ref = "admin-credit:" + idempotency_key.strip()
    ket = f"Penyesuaian admin: {alasan} (admin uid {admin_uid})"
    migrasi(c)
    c.execute("BEGIN IMMEDIATE")
    try:
        lama = c.execute(
            "SELECT user,jumlah,ket,saldo_setelah FROM trx WHERE ref=?",
            (ref,)).fetchone()
        if lama:
            if lama[0] != uid or lama[1] != jumlah or lama[2] != ket:
                c.execute("ROLLBACK")
                return 409, {"error": "idempotency_key sudah dipakai untuk "
                                      "penyesuaian lain."}
            saldo = lama[3]
            if saldo is None:
                row = c.execute("SELECT kredit FROM users WHERE id=?",
                                (uid,)).fetchone()
                saldo = int(row[0] or 0) if row else 0
            c.execute("COMMIT")
            return 200, {"ok": True, "uid": uid, "jumlah": jumlah,
                         "saldo": int(saldo), "duplikat": True}
        ada_user = c.execute("SELECT 1 FROM users WHERE id=?",
                             (uid,)).fetchone()
        if not ada_user:
            # Akun web (uid negatif) saldonya di tabel users yang sama;
            # bila baris users belum ada tapi akun webnya nyata, buat
            # baris saldo untuk akun itu. Selain itu: tidak ada user,
            # jangan buat diam-diam.
            ada_web = ("web_accounts" in
                       {r[0] for r in c.execute(
                           "SELECT name FROM sqlite_master "
                           "WHERE type='table'")}
                       and c.execute(
                           "SELECT 1 FROM web_accounts WHERE uid=?",
                           (uid,)).fetchone())
            if not ada_web:
                c.execute("ROLLBACK")
                return 404, {"error": f"User uid {uid} tidak ditemukan."}
            c.execute("INSERT INTO users(id,kredit,poin) VALUES(?,0,0)",
                      (uid,))
        if jumlah < 0:
            cur = c.execute(
                "UPDATE users SET kredit=COALESCE(kredit,0)+? "
                "WHERE id=? AND COALESCE(kredit,0)>=?",
                (jumlah, uid, -jumlah))
            if cur.rowcount != 1:
                row = c.execute("SELECT kredit FROM users WHERE id=?",
                                (uid,)).fetchone()
                saldo = int(row[0] or 0) if row else 0
                c.execute("ROLLBACK")
                return 402, {"error": "Saldo tidak cukup untuk dikurangi "
                                      f"{-jumlah:,} kredit (saldo sekarang "
                                      f"{saldo:,} kredit).".replace(",", "."),
                             "saldo": saldo}
        else:
            c.execute("UPDATE users SET kredit=COALESCE(kredit,0)+? "
                      "WHERE id=?", (jumlah, uid))
        saldo = int(c.execute("SELECT kredit FROM users WHERE id=?",
                              (uid,)).fetchone()[0] or 0)
        c.execute("INSERT INTO trx(user,jumlah,ket,ts,ref,saldo_setelah) "
                  "VALUES(?,?,?,?,?,?)",
                  (uid, jumlah, ket, int(time.time()), ref, saldo))
        c.execute("COMMIT")
        return 200, {"ok": True, "uid": uid, "jumlah": jumlah,
                     "saldo": saldo, "duplikat": False}
    except Exception:
        try:
            c.execute("ROLLBACK")
        except Exception:
            pass
        raise


def tambah_poin(c, uid, jumlah, ket, ref):
    """Poin masuk/keluar paksa (clawback boleh minus), idempotent per ref."""
    if jumlah == 0:
        return False
    c.execute("BEGIN IMMEDIATE")
    try:
        if c.execute("SELECT 1 FROM poin_trx WHERE ref=?", (ref,)).fetchone():
            c.execute("COMMIT"); return False
        _pastikan_user(c, uid)
        c.execute("UPDATE users SET poin=poin+? WHERE id=?", (jumlah, uid))
        _ledger_poin(c, uid, jumlah, ket, ref)
        c.execute("COMMIT"); return True
    except Exception:
        c.execute("ROLLBACK"); raise


# ---------- Order generate ----------

def buat_order(c, uid, chat, cbkey, jenis, harga, prompt="", source="bot", idem=None, kirim_telegram=False, rasio=None, durasi=None, resolusi=None, mode_generate=None):
    """Buat order + potong kredit atomik dalam satu transaksi.

    Return (oid, status): status 'baru' (kredit terpotong, silakan
    mulai Muller), 'sudah_ada' (idem sama, jangan generate ulang),
    atau (None, 'saldo_kurang').
    """
    if not isinstance(harga, int) or isinstance(harga, bool) or harga <= 0:
        return None, "harga_tidak_valid"
    idem = idem or ("auto:" + uuid.uuid4().hex)
    oid = "pm-" + uuid.uuid4().hex[:20]
    kini = int(time.time())
    c.execute("BEGIN IMMEDIATE")
    try:
        lama = c.execute("SELECT oid FROM orders WHERE uid=? AND idem=?",
                         (uid, idem)).fetchone()
        if lama:
            c.execute("COMMIT"); return lama[0], "sudah_ada"
        _pastikan_user(c, uid)
        cur = c.execute("UPDATE users SET kredit=kredit-? WHERE id=? AND kredit>=?",
                        (harga, uid, harga))
        if cur.rowcount != 1:
            c.execute("ROLLBACK"); return None, "saldo_kurang"
        try:
            durasi = int(durasi) if durasi not in (None, "") else None
        except Exception:
            durasi = None
        c.execute("""INSERT INTO orders(oid,uid,chat,cbkey,harga,status,prompt,
                     source,idem,jenis,dibuat,diperbarui,kirim_telegram,
                     deadline,progress,rasio,durasi,resolusi,mode_generate)
                     VALUES(?,?,?,?,?,'dibuat',?,?,?,?,?,?,?,?,0,?,?,?,?)""",
                  (oid, uid, chat, cbkey, harga, prompt, source, idem, jenis, kini, kini,
                   1 if kirim_telegram else 0, kini + ORDER_TIMEOUT_DETIK,
                   str(rasio or "")[:20] or None, durasi,
                   str(resolusi or "")[:30] or None,
                   str(mode_generate or "")[:60] or None))
        _ledger_kredit(c, uid, -harga, f"generate {cbkey} order {oid}", f"order:{oid}")
        c.execute("COMMIT"); return oid, "baru"
    except Exception:
        c.execute("ROLLBACK"); raise


def tandai_processing(c, oid, muller_oid):
    c.execute("UPDATE orders SET status='processing', muller_oid=?, diperbarui=? "
              "WHERE oid=? AND status='dibuat'",
              (str(muller_oid), int(time.time()), oid))


def ambil_order(c, oid):
    migrasi(c)
    row = c.execute("""SELECT oid,uid,chat,cbkey,harga,status,prompt,source,
                       url,muller_oid,jenis,dibuat,kirim_telegram,
                       telegram_terkirim,deadline,queue_ahead,progress,
                       supplier_status,diperbarui,rasio,durasi,resolusi,
                       mode_generate
                       FROM orders WHERE oid=?""",
                    (oid,)).fetchone()
    if not row:
        return None
    kunci = ("oid", "uid", "chat", "cbkey", "harga", "status", "prompt",
             "source", "url", "muller_oid", "jenis", "dibuat",
             "kirim_telegram", "telegram_terkirim", "deadline",
             "queue_ahead", "progress", "supplier_status", "diperbarui",
             "rasio", "durasi", "resolusi", "mode_generate")
    return dict(zip(kunci, row))


def perbarui_progres_order(c, oid, queue_ahead=None, progress=None,
                           supplier_status=None, deadline=None):
    """Simpan queue/progress/deadline dari supplier bila tersedia."""
    migrasi(c)
    sets, params = [], []
    if queue_ahead is not None:
        try:
            sets.append("queue_ahead=?")
            params.append(max(0, int(queue_ahead)))
        except Exception:
            pass
    if progress is not None:
        try:
            sets.append("progress=?")
            params.append(max(0, min(100, int(float(progress)))))
        except Exception:
            pass
    if supplier_status:
        sets.append("supplier_status=?")
        params.append(str(supplier_status)[:80])
    if deadline:
        try:
            sets.append("deadline=?")
            params.append(int(deadline))
        except Exception:
            pass
    if not sets:
        return False
    sets.append("diperbarui=?")
    params.extend([int(time.time()), oid])
    cur = c.execute(
        "UPDATE orders SET " + ",".join(sets) + " WHERE oid=?", params)
    c.commit()
    return cur.rowcount == 1


def antrean_di_depan(c, oid):
    """Perkiraan lokal: order terbuka yang dibuat sebelum order ini."""
    migrasi(c)
    row = c.execute("SELECT rowid FROM orders WHERE oid=?", (oid,)).fetchone()
    if not row:
        return None
    return c.execute(
        "SELECT COUNT(*) FROM orders WHERE rowid<? "
        "AND status IN ('dibuat','processing')", (row[0],)).fetchone()[0]


def klaim_kirim_telegram(c, oid):
    """Klaim pengiriman hasil ke Telegram tepat sekali.

    True hanya untuk pemanggil pertama pada order sukses yang
    meminta kirim Telegram dan belum terkirim.
    """
    cur = c.execute(
        "UPDATE orders SET telegram_terkirim=1 WHERE oid=? "
        "AND status='succeeded' AND kirim_telegram=1 "
        "AND COALESCE(telegram_terkirim,0)=0", (oid,))
    return cur.rowcount == 1


def lepas_klaim_telegram(c, oid):
    """Pengiriman gagal: lepas klaim agar bisa dicoba lagi."""
    c.execute("UPDATE orders SET telegram_terkirim=0 WHERE oid=?", (oid,))


def selesai_order(c, oid, url):
    """Klaim sukses tepat sekali, tanpa poin generate. True bila baru selesai.

    Sukses tanpa URL hasil https ditolak (False, order tetap berjalan):
    user tidak boleh ditagih untuk hasil yang tidak bisa dibuka.
    Pemanggil lanjut memantau; URL tidak kunjung muncul -> refund
    timeout seperti kegagalan lain.
    """
    if not isinstance(url, str) or not url.startswith("https://"):
        return False
    c.execute("BEGIN IMMEDIATE")
    try:
        row = c.execute("SELECT uid,jenis FROM orders WHERE oid=? AND status IN ('dibuat','processing')",
                        (oid,)).fetchone()
        if not row:
            c.execute("COMMIT"); return False
        uid, jenis = row
        c.execute("UPDATE orders SET status='succeeded', url=?, diperbarui=?, "
                  "progress=100, queue_ahead=0 WHERE oid=?",
                  (url, int(time.time()), oid))
        c.execute("COMMIT"); return True
    except Exception:
        c.execute("ROLLBACK"); raise


def refund_order(c, oid, alasan="gagal"):
    """Klaim gagal tepat sekali + kredit kembali. True bila refund baru."""
    c.execute("BEGIN IMMEDIATE")
    try:
        row = c.execute("SELECT uid,harga,cbkey FROM orders WHERE oid=? AND status IN ('dibuat','processing')",
                        (oid,)).fetchone()
        if not row:
            c.execute("COMMIT"); return False
        uid, harga, cbkey = row
        c.execute("UPDATE orders SET status='failed', diperbarui=?, "
                  "queue_ahead=0 WHERE oid=?",
                  (int(time.time()), oid))
        _pastikan_user(c, uid)
        c.execute("UPDATE users SET kredit=kredit+? WHERE id=?", (harga, uid))
        _ledger_kredit(c, uid, harga, f"refund generate {cbkey} ({alasan})",
                       f"refund:{oid}")
        c.execute("COMMIT"); return True
    except Exception:
        c.execute("ROLLBACK"); raise


def order_terbuka(c):
    """Order belum tuntas untuk pemulihan setelah restart."""
    rows = c.execute("""SELECT oid,uid,chat,cbkey,harga,status,source,muller_oid,jenis,dibuat,
                        kirim_telegram,telegram_terkirim
                        FROM orders WHERE status IN ('dibuat','processing')""").fetchall()
    kunci = ("oid", "uid", "chat", "cbkey", "harga", "status", "source",
             "muller_oid", "jenis", "dibuat", "kirim_telegram",
             "telegram_terkirim")
    return [dict(zip(kunci, r)) for r in rows]


def order_kedaluwarsa(order, kini=None):
    kini = kini or int(time.time())
    return kini - (order.get("dibuat") or kini) > ORDER_TIMEOUT_DETIK


# ---------- Top up + referral + clawback ----------

def _catat_topup_kredit_tx(c, uid, jumlah_rp, kredit, ref, ket="topup"):
    """Catat top up di dalam transaksi pemanggil (tanpa BEGIN/COMMIT).

    Dipakai aktivasi invoice agar status invoice, kredit, bonus paket,
    dan poin referral berubah atomik dalam satu transaksi. Idempotent
    per ref topup. Return ringkasan atau None bila ref sudah tercatat.
    """
    migrasi(c)
    if (not isinstance(jumlah_rp, int) or isinstance(jumlah_rp, bool)
            or jumlah_rp <= 0 or not isinstance(kredit, int)
            or isinstance(kredit, bool) or kredit <= 0):
        raise ValueError("jumlah_rp dan kredit top up harus bilangan positif")
    if c.execute("SELECT 1 FROM topup WHERE ref=?", (ref,)).fetchone():
        return None
    poin_ref = jumlah_rp * POIN_REFERRAL_PERSEN // 100
    _pastikan_user(c, uid)
    row = c.execute("SELECT pengajak FROM users WHERE id=?", (uid,)).fetchone()
    pengajak = row[0] if row else None
    if pengajak == uid:
        pengajak = None
    c.execute("UPDATE users SET kredit=kredit+? WHERE id=?", (kredit, uid))
    _ledger_kredit(c, uid, kredit, ket, f"topup:{ref}")
    if pengajak and poin_ref:
        _pastikan_user(c, pengajak)
        c.execute("UPDATE users SET poin=poin+?, komisi=komisi+? WHERE id=?",
                  (poin_ref, poin_ref, pengajak))
        _ledger_poin(c, pengajak, poin_ref,
                     f"poin referral 10% top up rujukan Rp{jumlah_rp:,}".replace(",", "."),
                     f"referral:{ref}")
    else:
        poin_ref = 0
    c.execute("""INSERT INTO topup(user,jumlah_rp,kredit,status,ref,pengajak,
                                   poin_referral,ts)
                 VALUES(?,?,?,'paid',?,?,?,?)""",
              (uid, jumlah_rp, kredit, ref, pengajak, poin_ref,
               int(time.time())))
    return {"user": uid, "jumlah_rp": jumlah_rp, "kredit": kredit,
            "pengajak": pengajak, "poin_referral": poin_ref}


def catat_topup_kredit(c, uid, jumlah_rp, kredit, ref, ket="topup"):
    """Top up/paket terbayar: kredit dapat berbonus, referral 10% dari
    rupiah yang dibayar. Idempotent per ref."""
    if (not isinstance(jumlah_rp, int) or isinstance(jumlah_rp, bool)
            or jumlah_rp <= 0 or not isinstance(kredit, int)
            or isinstance(kredit, bool) or kredit <= 0):
        return None
    c.execute("BEGIN IMMEDIATE")
    try:
        hasil = _catat_topup_kredit_tx(c, uid, jumlah_rp, kredit, ref, ket)
        c.execute("COMMIT")
        return hasil
    except Exception:
        c.execute("ROLLBACK"); raise


def catat_topup(c, uid, jumlah_rp, ref, ket="topup"):
    """Top up terbayar: kredit masuk 1:1, pengajak dapat poin 10%.
    Idempotent per ref. Return dict ringkasan atau None bila ref lama."""
    return catat_topup_kredit(c, uid, jumlah_rp, jumlah_rp, ref, ket)


def refund_topup(c, ref):
    """Refund top up: kredit ditarik, poin referral di-clawback.
    Tepat sekali lewat transisi paid -> refunded."""
    c.execute("BEGIN IMMEDIATE")
    try:
        migrasi(c)
        row = c.execute("SELECT user,jumlah_rp,COALESCE(kredit,jumlah_rp),"
                        "pengajak,poin_referral FROM topup "
                        "WHERE ref=? AND status='paid'", (ref,)).fetchone()
        if not row:
            c.execute("COMMIT"); return False
        uid, jumlah_rp, kredit, pengajak, poin_ref = row
        c.execute("UPDATE topup SET status='refunded' WHERE ref=?", (ref,))
        _pastikan_user(c, uid)
        c.execute("UPDATE users SET kredit=kredit-? WHERE id=?", (kredit, uid))
        _ledger_kredit(c, uid, -kredit, "refund top up", f"topup-refund:{ref}")
        if pengajak and poin_ref:
            _pastikan_user(c, pengajak)
            c.execute("UPDATE users SET poin=poin-?, komisi=komisi-? WHERE id=?",
                      (poin_ref, poin_ref, pengajak))
            _ledger_poin(c, pengajak, -poin_ref,
                         "clawback poin referral (top up rujukan di-refund)",
                         f"referral-clawback:{ref}")
        c.execute("COMMIT"); return True
    except Exception:
        c.execute("ROLLBACK"); raise


# ---------- Tukar poin & pencairan ----------

def tukar_poin(c, uid, jumlah, ref=None):
    """Poin -> kredit 1:1 atomik. False bila poin kurang."""
    if jumlah <= 0:
        return False
    ref = ref or ("tukar:" + uuid.uuid4().hex)
    c.execute("BEGIN IMMEDIATE")
    try:
        if c.execute("SELECT 1 FROM poin_trx WHERE ref=?", (ref,)).fetchone():
            c.execute("COMMIT"); return True
        _pastikan_user(c, uid)
        cur = c.execute("UPDATE users SET poin=poin-? WHERE id=? AND poin>=?",
                        (jumlah, uid, jumlah))
        if cur.rowcount != 1:
            c.execute("ROLLBACK"); return False
        c.execute("UPDATE users SET kredit=kredit+? WHERE id=?", (jumlah, uid))
        _ledger_poin(c, uid, -jumlah, "tukar poin ke kredit", ref)
        _ledger_kredit(c, uid, jumlah, "tukar poin ke kredit", f"tukar-kredit:{ref}")
        c.execute("COMMIT"); return True
    except Exception:
        c.execute("ROLLBACK"); raise


def ajukan_cair(c, uid, jumlah, ref=None):
    """Tahan poin untuk pencairan rupiah. Return id pencairan atau None
    (di bawah minimum / poin kurang). Idempotent per ref."""
    if jumlah < CAIR_MINIMAL:
        return None
    ref = ref or ("cair:" + uuid.uuid4().hex)
    c.execute("BEGIN IMMEDIATE")
    try:
        lama = c.execute("SELECT id FROM pencairan WHERE ref=?", (ref,)).fetchone()
        if lama:
            c.execute("COMMIT"); return lama[0]
        _pastikan_user(c, uid)
        cur = c.execute("UPDATE users SET poin=poin-? WHERE id=? AND poin>=?",
                        (jumlah, uid, jumlah))
        if cur.rowcount != 1:
            c.execute("ROLLBACK"); return None
        cur = c.execute("""INSERT INTO pencairan(user,jumlah,status,ref,ts)
                           VALUES(?,?,'menunggu',?,?)""",
                        (uid, jumlah, ref, int(time.time())))
        _ledger_poin(c, uid, -jumlah, "pengajuan cair rupiah (ditahan)",
                     f"cair-tahan:{ref}")
        c.execute("COMMIT"); return cur.lastrowid
    except Exception:
        c.execute("ROLLBACK"); raise


def putuskan_cair(c, pencairan_id, dibayar):
    """menunggu -> dibayar (poin hangus) / ditolak (poin kembali).
    Tepat sekali. True bila keputusan baru tercatat."""
    c.execute("BEGIN IMMEDIATE")
    try:
        row = c.execute("SELECT user,jumlah,ref FROM pencairan WHERE id=? AND status='menunggu'",
                        (pencairan_id,)).fetchone()
        if not row:
            c.execute("COMMIT"); return False
        uid, jumlah, ref = row
        status = "dibayar" if dibayar else "ditolak"
        c.execute("UPDATE pencairan SET status=?, diputus=? WHERE id=?",
                  (status, int(time.time()), pencairan_id))
        if dibayar:
            _ledger_poin(c, uid, 0, "pencairan rupiah dibayar", f"cair-dibayar:{ref}")
        else:
            _pastikan_user(c, uid)
            c.execute("UPDATE users SET poin=poin+? WHERE id=?", (jumlah, uid))
            _ledger_poin(c, uid, jumlah, "pencairan ditolak, poin kembali",
                         f"cair-ditolak:{ref}")
        c.execute("COMMIT"); return True
    except Exception:
        c.execute("ROLLBACK"); raise


# ---------- Bacaan UI poin & admin panel ----------

def riwayat_poin(c, uid, batas=10):
    rows = c.execute("""SELECT jumlah,ket,ts FROM poin_trx WHERE user=?
                        ORDER BY id DESC LIMIT ?""", (uid, batas)).fetchall()
    return [{"jumlah": r[0], "ket": r[1], "ts": r[2]} for r in rows]


def pencairan_user(c, uid, batas=5):
    rows = c.execute("""SELECT id,jumlah,status,ts FROM pencairan WHERE user=?
                        ORDER BY id DESC LIMIT ?""", (uid, batas)).fetchall()
    return [{"id": r[0], "jumlah": r[1], "status": r[2], "ts": r[3]}
            for r in rows]


def daftar_pencairan(c, status="menunggu", batas=20):
    rows = c.execute("""SELECT id,user,jumlah,status,ts FROM pencairan
                        WHERE status=? ORDER BY id ASC LIMIT ?""",
                     (status, batas)).fetchall()
    return [{"id": r[0], "user": r[1], "jumlah": r[2], "status": r[3],
             "ts": r[4]} for r in rows]


def ambil_pencairan(c, pencairan_id):
    row = c.execute("""SELECT id,user,jumlah,status,ts FROM pencairan
                       WHERE id=?""", (pencairan_id,)).fetchone()
    if not row:
        return None
    return {"id": row[0], "user": row[1], "jumlah": row[2],
            "status": row[3], "ts": row[4]}


def ringkasan_admin(c, batas=10):
    """Angka dasar admin panel: total saldo, user, order, pencairan."""
    total_user, total_kredit, total_poin = c.execute(
        "SELECT COUNT(*), COALESCE(SUM(kredit),0), COALESCE(SUM(poin),0) "
        "FROM users").fetchone()
    order_per_status = dict(c.execute(
        "SELECT status, COUNT(*) FROM orders GROUP BY status").fetchall())
    cair_menunggu, cair_total = c.execute(
        "SELECT COUNT(*), COALESCE(SUM(jumlah),0) FROM pencairan "
        "WHERE status='menunggu'").fetchone()
    saldo_teratas = [{"user": r[0], "kredit": r[1], "poin": r[2]}
                     for r in c.execute(
                         """SELECT id,kredit,poin FROM users
                            ORDER BY kredit DESC LIMIT ?""",
                         (batas,)).fetchall()]
    order_terbaru = [{"oid": r[0], "user": r[1], "model": r[2],
                      "harga": r[3], "status": r[4], "source": r[5],
                      "dibuat": r[6]}
                     for r in c.execute(
                         """SELECT oid,uid,cbkey,harga,status,source,dibuat
                            FROM orders ORDER BY rowid DESC LIMIT ?""",
                         (batas,)).fetchall()]
    return {"total_user": total_user, "total_kredit": total_kredit,
            "total_poin": total_poin,
            "order_per_status": order_per_status,
            "cair_menunggu": cair_menunggu, "cair_total_rp": cair_total,
            "saldo_teratas": saldo_teratas, "order_terbaru": order_terbaru}
