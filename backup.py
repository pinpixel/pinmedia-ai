#!/usr/bin/env python3
"""Backup mandiri PIN MEDIA AI: bot.db + storage/ (tanpa .env).

Aman dijalankan manual atau dari cron di Altare selagi aplikasi
jalan: database disalin memakai SQLite backup API (konsisten
walau ada transaksi WAL berjalan, sumber dibuka read-only),
storage/ disalin file per file. Sumber tidak pernah diubah atau
dihapus; yang dihapus hanya folder backup lama buatan skrip ini
sendiri (pola nama ``pinmedia-backup-*`` di folder tujuan) saat
melewati retensi.

Hasil: ``<tujuan>/pinmedia-backup-YYYYmmdd-HHMMSS/`` berisi
``bot.db``, ``storage/``, ``katalog_cache.json`` (bila ada), dan
``manifest.json`` (waktu, ukuran, sha256 bot.db, hasil
integrity_check, jumlah file storage). Folder ditulis sebagai
``.partial-*`` dulu lalu di-rename, jadi backup setengah jadi
tidak pernah terlihat sebagai backup utuh. File ``.env`` dan
rahasia lain TIDAK ikut dibackup.

Contoh:
    python3 backup.py                  # bawaan: folder skrip ini
    python3 backup.py --keep 30        # simpan 30 backup terbaru
    python3 backup.py --dest /path/backup --db /path/bot.db \
        --storage /path/storage

Cron harian pukul 03.15 (sesuaikan path Altare):
    15 3 * * * cd /path/pinmedia-ai && python3 backup.py >> backup.log 2>&1

Env opsional: PINMEDIA_DB_PATH, PINMEDIA_STORAGE_DIR (sama
seperti fitur.py), PINMEDIA_BACKUP_DIR, PINMEDIA_BACKUP_KEEP.
Hanya stdlib; tidak butuh requirements.txt.
"""
import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import time

FOLDER = os.path.dirname(os.path.abspath(__file__))
AWALAN = "pinmedia-backup-"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for potong in iter(lambda: f.read(1024 * 1024), b""):
            h.update(potong)
    return h.hexdigest()


def _di_dalam(anak, induk):
    anak = os.path.realpath(anak)
    induk = os.path.realpath(induk)
    return anak == induk or anak.startswith(induk + os.sep)


def backup_db(sumber, tujuan):
    """Salin SQLite via backup API; sumber read-only, tak disentuh."""
    uri = "file:" + sumber.replace("?", "%3f") + "?mode=ro"
    asal = sqlite3.connect(uri, uri=True, timeout=30)
    try:
        salinan = sqlite3.connect(tujuan)
        try:
            asal.backup(salinan)
            # Salinan mandiri satu file: jangan warisi mode WAL
            # sumber (restore cukup menyalin bot.db saja).
            salinan.execute("PRAGMA journal_mode=DELETE")
            salinan.commit()
        finally:
            salinan.close()
    finally:
        asal.close()
    cek = sqlite3.connect("file:" + tujuan + "?mode=ro", uri=True)
    try:
        hasil = cek.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        cek.close()
    if hasil != "ok":
        raise RuntimeError(f"integrity_check salinan bot.db: {hasil}")
    return hasil


def salin_storage(sumber, tujuan):
    """Salin isi storage/; symlink dilewati (dicatat), bukan diikuti."""
    jumlah, total, dilewati = 0, 0, []
    os.makedirs(tujuan, exist_ok=True)
    if not os.path.isdir(sumber):
        return jumlah, total, dilewati
    for akar, dirs, files in os.walk(sumber):
        dirs[:] = [d for d in dirs
                   if not os.path.islink(os.path.join(akar, d))]
        rel = os.path.relpath(akar, sumber)
        folder_tujuan = tujuan if rel == "." else os.path.join(tujuan, rel)
        os.makedirs(folder_tujuan, exist_ok=True)
        for nama in files:
            asal = os.path.join(akar, nama)
            if os.path.islink(asal) or not os.path.isfile(asal):
                dilewati.append(os.path.relpath(asal, sumber))
                continue
            shutil.copy2(asal, os.path.join(folder_tujuan, nama))
            jumlah += 1
            total += os.path.getsize(asal)
    return jumlah, total, dilewati


def retensi(tujuan, keep):
    """Hapus backup lama buatan skrip ini; folder lain tak disentuh."""
    if keep <= 0:
        return []
    kandidat = []
    for nama in os.listdir(tujuan):
        path = os.path.join(tujuan, nama)
        if nama.startswith(AWALAN) and os.path.isdir(path) \
                and not os.path.islink(path):
            kandidat.append((os.path.getmtime(path), nama, path))
    kandidat.sort(reverse=True)
    dihapus = []
    for _mtime, nama, path in kandidat[keep:]:
        shutil.rmtree(path)
        dihapus.append(nama)
    return dihapus


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--db", default=os.environ.get(
        "PINMEDIA_DB_PATH", os.path.join(FOLDER, "bot.db")))
    p.add_argument("--storage", default=os.environ.get(
        "PINMEDIA_STORAGE_DIR", os.path.join(FOLDER, "storage")))
    p.add_argument("--dest", default=os.environ.get(
        "PINMEDIA_BACKUP_DIR", os.path.join(FOLDER, "backups")))
    p.add_argument("--keep", type=int, default=int(
        os.environ.get("PINMEDIA_BACKUP_KEEP", "14")),
        help="jumlah backup terbaru yang disimpan (0 = simpan semua)")
    args = p.parse_args(argv)

    db = os.path.abspath(args.db)
    storage = os.path.abspath(args.storage)
    dest = os.path.abspath(args.dest)
    if not os.path.isfile(db):
        print(f"GAGAL: database tidak ditemukan: {db}", file=sys.stderr)
        return 2
    # Cegah backup menyalin dirinya sendiri / menelan sumber.
    if _di_dalam(dest, storage) or _di_dalam(storage, dest) \
            or _di_dalam(db, dest):
        print("GAGAL: folder tujuan bertabrakan dengan sumber "
              "(db/storage); pilih folder tujuan lain.", file=sys.stderr)
        return 2

    os.makedirs(dest, exist_ok=True)
    kunci = os.path.join(dest, ".backup.lock")
    try:
        fd = os.open(kunci, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print("GAGAL: backup lain sedang jalan "
              f"(kunci {kunci}); bila yakin tidak ada, hapus kunci itu.",
              file=sys.stderr)
        return 3
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)

    stempel = time.strftime("%Y%m%d-%H%M%S")
    nama = AWALAN + stempel
    akhir = os.path.join(dest, nama)
    n = 2
    while os.path.exists(akhir):
        nama = f"{AWALAN}{stempel}-{n}"
        akhir = os.path.join(dest, nama)
        n += 1
    partial = os.path.join(dest, ".partial-" + nama)
    try:
        os.makedirs(partial)
        integritas = backup_db(db, os.path.join(partial, "bot.db"))
        jumlah, total, dilewati = salin_storage(
            storage, os.path.join(partial, "storage"))
        cache = os.path.join(os.path.dirname(db), "katalog_cache.json")
        if not os.path.isfile(cache):
            cache = os.path.join(FOLDER, "katalog_cache.json")
        ada_cache = os.path.isfile(cache) and not _di_dalam(cache, dest)
        if ada_cache:
            shutil.copy2(cache, os.path.join(partial, "katalog_cache.json"))
        manifest = {
            "dibuat": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "db": {"berkas": "bot.db",
                   "ukuran": os.path.getsize(os.path.join(partial, "bot.db")),
                   "sha256": _sha256(os.path.join(partial, "bot.db")),
                   "integrity_check": integritas},
            "storage": {"ada": os.path.isdir(storage),
                        "jumlah_file": jumlah, "total_bytes": total,
                        "symlink_dilewati": dilewati},
            "katalog_cache": bool(ada_cache),
        }
        with open(os.path.join(partial, "manifest.json"), "w",
                  encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)
        os.rename(partial, akhir)
    except Exception as e:
        shutil.rmtree(partial, ignore_errors=True)
        print(f"GAGAL: {e}", file=sys.stderr)
        return 1
    finally:
        try:
            os.remove(kunci)
        except OSError:
            pass

    dihapus = retensi(dest, args.keep)
    print(f"OK {akhir}")
    print(f"   bot.db {manifest['db']['ukuran']} byte, "
          f"integrity_check={integritas}, "
          f"sha256={manifest['db']['sha256'][:16]}…")
    print(f"   storage {jumlah} file, {total} byte"
          + (f", {len(dilewati)} symlink dilewati" if dilewati else "")
          + ("" if manifest["storage"]["ada"]
             else " (folder storage sumber belum ada)"))
    if dihapus:
        print(f"   retensi --keep {args.keep}: hapus {len(dihapus)} "
              f"backup lama ({', '.join(dihapus)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
