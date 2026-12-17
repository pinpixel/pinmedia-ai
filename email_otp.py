#!/usr/bin/env python3
"""OTP email PIN MEDIA AI — pengirim noreply@pinmedia.biz.id via SMTP.

Konfigurasi hanya dari environment / .env server (tidak pernah lewat chat):
  SMTP_HOST, SMTP_PORT (587 STARTTLS / 465 SSL), SMTP_USERNAME,
  SMTP_PASSWORD, SMTP_FROM (bawaan noreply@pinmedia.biz.id),
  opsional SMTP_REPLY_TO, SMTP_ENVELOPE_FROM,
  SMTP_TLS=1|0 (STARTTLS), SMTP_SSL=1 (SSL implisit, bawaan aktif di 465),
  SMTP_TIMEOUT (detik, bawaan 20).

Kode OTP tidak pernah dicatat di log oleh modul ini.
Panduan pasang + SPF/DKIM/DMARC: PANDUAN-OTP-EMAIL.md
"""
import html
import os
import re
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr, formatdate, make_msgid

PENGIRIM_BAWAAN = "noreply@pinmedia.biz.id"
_RE_EMAIL = re.compile(r"^[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+$")


def _env(kunci, bawaan=""):
    return os.environ.get(kunci, bawaan).strip()


def konfigurasi():
    """Baca konfigurasi SMTP saat dipanggil (env bisa berubah saat uji)."""
    try:
        port = int(_env("SMTP_PORT", "587") or 587)
    except ValueError:
        port = 0
    ssl_aktif = _env("SMTP_SSL", "1" if port == 465 else "0") == "1"
    return {
        "host": _env("SMTP_HOST"),
        "port": port,
        "username": _env("SMTP_USERNAME"),
        "password": os.environ.get("SMTP_PASSWORD", ""),
        "from": _env("SMTP_FROM", PENGIRIM_BAWAAN) or PENGIRIM_BAWAAN,
        "reply_to": _env("SMTP_REPLY_TO"),
        "envelope_from": _env("SMTP_ENVELOPE_FROM"),
        "tls": _env("SMTP_TLS", "1") != "0",
        "ssl": ssl_aktif,
        "timeout": max(5, min(60, int(_env("SMTP_TIMEOUT", "20") or 20)
                               if (_env("SMTP_TIMEOUT", "20") or "20").isdigit() else 20)),
    }


def masalah_konfigurasi(cfg=None):
    """Daftar masalah konfigurasi (tanpa nilai rahasia). Kosong = siap."""
    cfg = cfg or konfigurasi()
    masalah = []
    if not cfg["host"]:
        masalah.append("SMTP_HOST belum diisi")
    if not (1 <= cfg["port"] <= 65535):
        masalah.append("SMTP_PORT tidak valid")
    if not _RE_EMAIL.match(cfg["from"]):
        masalah.append("SMTP_FROM bukan alamat email valid")
    if cfg["reply_to"] and not _RE_EMAIL.match(cfg["reply_to"]):
        masalah.append("SMTP_REPLY_TO bukan alamat email valid")
    if cfg["envelope_from"] and not _RE_EMAIL.match(cfg["envelope_from"]):
        masalah.append("SMTP_ENVELOPE_FROM bukan alamat email valid")
    if cfg["username"] and not cfg["password"]:
        masalah.append("SMTP_PASSWORD belum diisi")
    if cfg["username"] and not cfg["ssl"] and not cfg["tls"]:
        # Kredensial SMTP tidak boleh dikirim tanpa TLS.
        masalah.append("SMTP TLS/SSL wajib aktif bila memakai username")
    return masalah


def aktif(cfg=None):
    return not masalah_konfigurasi(cfg)


def status_publik(cfg=None):
    """Status aman ditampilkan ke admin/UI: tanpa host, username, password."""
    cfg = cfg or konfigurasi()
    return {"aktif": aktif(cfg), "pengirim": cfg["from"],
            "mode": "SSL" if cfg["ssl"] else ("STARTTLS" if cfg["tls"] else "tanpa TLS")}


def buat_pesan(email, kode, nama="", mode="masuk", cfg=None):
    """EmailMessage multipart teks + HTML mewah senada PIN MEDIA."""
    cfg = cfg or konfigurasi()
    aksi = "menyelesaikan pendaftaran" if mode == "daftar" else "masuk ke studio"
    sapaan = f"Halo {nama}," if nama else "Halo,"
    pesan = EmailMessage()
    pesan["From"] = formataddr(("PIN MEDIA AI", cfg["from"]))
    pesan["To"] = email
    if cfg["reply_to"]:
        pesan["Reply-To"] = cfg["reply_to"]
    pesan["Subject"] = f"{kode} adalah kode masuk PIN MEDIA AI kamu"
    pesan["Date"] = formatdate(localtime=True)
    domain = cfg["from"].rsplit("@", 1)[-1] if "@" in cfg["from"] else "pinmedia.biz.id"
    pesan["Message-ID"] = make_msgid(domain=domain)
    pesan["Auto-Submitted"] = "auto-generated"
    pesan["X-Auto-Response-Suppress"] = "All"
    pesan.set_content(
        f"{sapaan}\n\n"
        f"Kode OTP PIN MEDIA AI kamu: {kode}\n\n"
        f"Pakai kode ini untuk {aksi}. Kode berlaku 10 menit dan "
        "hanya bisa dipakai sekali.\n"
        "Jangan berikan kode ini ke siapa pun — tim PIN MEDIA tidak "
        "pernah memintanya.\n\n"
        "Tidak merasa meminta kode ini? Abaikan email ini, akunmu tetap aman.\n\n"
        "PIN MEDIA AI — Studio Video & Gambar AI\n"
        "https://pinmedia.biz.id")
    kode_aman = html.escape(kode)
    sapaan_aman = html.escape(sapaan)
    pesan.add_alternative(f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kode masuk PIN MEDIA AI</title></head>
<body style="margin:0;padding:0;background:#0c0a08;font-family:Georgia,'Times New Roman',serif">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0c0a08;padding:32px 16px">
<tr><td align="center">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#16130e;border:1px solid #3a2f1d;border-radius:20px;overflow:hidden">
<tr><td style="padding:28px 32px 8px;text-align:center">
<div style="display:inline-block;width:52px;height:52px;line-height:52px;border:1px solid #c9a45c;border-radius:50%;color:#c9a45c;font-size:17px;letter-spacing:1px">PM</div>
<div style="margin-top:12px;color:#f3ecdd;font-size:19px;letter-spacing:3px">PIN MEDIA <span style="color:#c9a45c">AI</span></div>
<div style="margin-top:4px;color:#a99f8a;font-size:12px;letter-spacing:2px">STUDIO VIDEO &amp; GAMBAR AI</div>
</td></tr>
<tr><td style="padding:18px 32px 6px;color:#f3ecdd;font-size:15px;line-height:1.6;font-family:Arial,Helvetica,sans-serif">
<p style="margin:0 0 10px">{sapaan_aman}</p>
<p style="margin:0">Pakai kode berikut untuk {html.escape(aksi)}:</p>
</td></tr>
<tr><td style="padding:14px 32px">
<div style="background:#201b13;border:1px solid #c9a45c;border-radius:14px;padding:18px;text-align:center;color:#e6c887;font-size:34px;font-weight:bold;letter-spacing:12px;font-family:'Courier New',monospace">{kode_aman}</div>
</td></tr>
<tr><td style="padding:4px 32px 24px;color:#a99f8a;font-size:13px;line-height:1.7;font-family:Arial,Helvetica,sans-serif">
Kode berlaku <b style="color:#f3ecdd">10 menit</b> dan hanya bisa dipakai sekali.
Jangan berikan kode ini ke siapa pun — tim PIN MEDIA tidak pernah memintanya.<br><br>
Tidak merasa meminta kode ini? Abaikan email ini, akunmu tetap aman.
</td></tr>
<tr><td style="padding:16px 32px;border-top:1px solid #3a2f1d;text-align:center;color:#a99f8a;font-size:12px;font-family:Arial,Helvetica,sans-serif">
<a href="https://pinmedia.biz.id" style="color:#c9a45c;text-decoration:none">pinmedia.biz.id</a>
&nbsp;·&nbsp; Email otomatis, mohon tidak dibalas
</td></tr>
</table>
</td></tr></table>
</body></html>""", subtype="html")
    return pesan


def kirim(email, kode, nama="", mode="masuk", cfg=None):
    """Kirim OTP lewat SMTP. Return True; exception bila gagal.

    SSL implisit (465) atau STARTTLS (587) dengan verifikasi sertifikat.
    Envelope-from mengikuti SMTP_FROM agar SPF/DKIM/DMARC selaras.
    """
    cfg = cfg or konfigurasi()
    masalah = masalah_konfigurasi(cfg)
    if masalah:
        raise RuntimeError("Konfigurasi SMTP belum siap: " + "; ".join(masalah))
    pesan = buat_pesan(email, kode, nama=nama, mode=mode, cfg=cfg)
    konteks = ssl.create_default_context()
    if cfg["ssl"]:
        smtp = smtplib.SMTP_SSL(cfg["host"], cfg["port"],
                                timeout=cfg["timeout"], context=konteks)
    else:
        smtp = smtplib.SMTP(cfg["host"], cfg["port"], timeout=cfg["timeout"])
    with smtp:
        smtp.ehlo()
        if not cfg["ssl"] and cfg["tls"]:
            smtp.starttls(context=konteks)
            smtp.ehlo()
        if cfg["username"]:
            smtp.login(cfg["username"], cfg["password"])
        ditolak = smtp.send_message(
            pesan, from_addr=cfg["envelope_from"] or cfg["from"],
            to_addrs=[email])
        if ditolak:
            raise RuntimeError("Server email menolak alamat tujuan")
    return True
