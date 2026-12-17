#!/usr/bin/env python3
"""Penjaga email PIN MEDIA AI: anti email sementara (temp mail).

Dipakai sebelum daftar/masuk OTP, daftar email+password, verifikasi OTP,
dan login Google. Lapisan pemeriksaan:

1. Validasi format ketat + normalisasi IDNA (punycode).
2. Blocklist domain disposable terkenal; subdomain ikut terblokir
   (mis. ``x.mailinator.com`` dan ``mailinator.com`` sama-sama ditolak).
3. Pola nama domain layanan temp mail (tempmail, throwaway, dst).
4. Cek MX domain: bila MX menunjuk layanan disposable, domain
   custom pun ditolak. Untuk pendaftaran baru MX wajib ada dan bisa
   diverifikasi (DNS UDP, cadangan DNS-over-HTTPS Cloudflare).
5. Daftar tambahan dari environment tanpa ubah kode:
   ``EMAIL_DOMAIN_BLOCKLIST`` dan ``EMAIL_DOMAIN_ALLOWLIST``
   (pisah koma; allowlist menang, untuk koreksi false positive).
   ``EMAIL_MX_CHECK=0`` mematikan cek MX (tidak disarankan).

Tidak ada alamat email yang dicatat di log oleh modul ini.
"""
import json
import os
import re
import secrets
import socket
import struct
import threading
import time
import urllib.parse
import urllib.request

PESAN_TEMP_MAIL = (
    "Email sementara (temp mail) tidak bisa dipakai untuk daftar/masuk. "
    "Pakai email permanen kamu, misalnya Gmail, Outlook, Yahoo, iCloud, "
    "atau email kerja/sekolah."
)
PESAN_FORMAT = "Format email tidak valid."
PESAN_DOMAIN_MATI = (
    "Domain email itu tidak menerima email (MX tidak ditemukan). "
    "Cek lagi alamatnya atau pakai email permanen lain."
)
PESAN_MX_GAGAL = (
    "Domain email belum bisa diverifikasi. Coba lagi sebentar lagi "
    "atau pakai email permanen lain."
)

# Penyedia email permanen besar: lewati cek MX (tetap format/blocklist).
DOMAIN_PERMANEN = {
    "gmail.com", "googlemail.com", "outlook.com", "hotmail.com",
    "live.com", "msn.com", "yahoo.com", "yahoo.co.id", "ymail.com",
    "icloud.com", "me.com", "mac.com", "proton.me", "protonmail.com",
    "pm.me", "aol.com", "zoho.com", "zohomail.com", "gmx.com",
    "gmx.net", "mail.com", "yandex.com", "yandex.ru", "fastmail.com",
    "tutanota.com", "tuta.io", "duck.com", "privaterelay.appleid.com",
}

# Domain layanan email sementara/disposable yang dikenal. Subdomain
# dari domain mana pun di daftar ini ikut terblokir.
DOMAIN_DISPOSABLE = {
    "10minemail.com", "10minutemail.com", "10minutemail.net",
    "10minutemail.org", "10minutemail.co.uk", "10minutemail.de",
    "10minutemail.ru", "10minutemail.be", "10minutemail.pl",
    "20minutemail.com", "1secmail.com", "1secmail.net", "1secmail.org",
    "esiix.com", "wwjmp.com", "xojxe.com", "yoggm.com", "qiott.com",
    "anonbox.net", "anonymbox.com", "bccto.me",
    "binkmail.com", "bobmail.info", "bodhi.lawlita.com",
    "burnermail.io", "burnermailbox.com", "byom.de", "cachedot.net",
    "chammy.info", "chitthi.in", "choicemail1.com", "cool.fr.nf",
    "crazymailing.com", "cust.in", "deadaddress.com", "despam.it",
    "devnullmail.com", "discard.email", "discardmail.com",
    "discardmail.de", "disposable-email.ml", "disposableaddress.com",
    "disposableemailaddresses.com", "disposableinbox.com",
    "disposablemail.com", "dispostable.com", "dodgeit.com",
    "dodgit.com", "dodgit.org", "dontreg.com", "dropmail.me",
    "dump-email.info", "dumpmail.de", "e4ward.com", "email60.com",
    "emailfake.com", "emailfake.ml", "emailias.com", "emailmiser.com",
    "emailondeck.com", "emailresort.com", "emailsensei.com",
    "emailtemporanea.com", "emailtemporanea.net", "emailtemporar.ro",
    "emailtemp.org", "emailthe.net", "emailtmp.com", "emailto.de",
    "emailwarden.com", "emailx.at.hm", "emailxfer.com",
    "emz.net", "enterto.com", "ephemail.net", "etranquil.com",
    "etranquil.net", "etranquil.org", "evopo.com", "explodemail.com",
    "eyepaste.com", "fakeinbox.com", "fakeinbox.info", "fakeinbox.net",
    "fakeinbox.org", "fakemail.net", "fakemailgenerator.com",
    "fansworldwide.de", "fantasymail.de", "fexbox.org", "fexpost.com",
    "fextemp.com", "fightallspam.com", "filzmail.com", "fivemail.de",
    "fleckens.hu", "flurrys.com", "flyspam.com", "fr33mail.info",
    "frapmail.com", "freeletter.me", "freemails.ga", "freetemp.net",
    "fudgerub.com", "fux0ringduh.com", "garbagecollector.org",
    "garbagemail.org", "get1mail.com", "get2mail.fr", "getairmail.com",
    "getmails.eu", "getnada.com", "getonemail.com", "ghosttexter.de",
    "giantmail.de", "girlsundertheinfluence.com", "gishpuppy.com",
    "glench.com", "glitch.sx", "gmal.com", "goemailgo.com",
    "gotmail.net", "gotmail.org", "gotti.otherinbox.com", "great-host.in",
    "greensloth.com", "grr.la", "gsrv.co.uk", "guerillamail.biz",
    "guerillamail.com", "guerillamail.de", "guerillamail.net",
    "guerillamail.org", "guerillamailblock.com", "guerrillamail.biz",
    "guerrillamail.com", "guerrillamail.de", "guerrillamail.info",
    "guerrillamail.net", "guerrillamail.org", "guerrillamailblock.com",
    "gustr.com", "harakirimail.com", "hat-geld.de", "hatespam.org",
    "helpinghandtaxcenter.org", "herp.in", "hidemail.de", "hidzz.com",
    "hmamail.com", "hopemail.biz", "ieh-mail.de", "igb.net",
    "iheartspam.org", "ikbenspamvrij.nl", "imails.info", "inbax.tk",
    "inboxalias.com", "inboxbear.com", "inboxclean.com",
    "inboxclean.org", "inboxkitten.com", "inboxproxy.com",
    "inboxstore.me", "incognitomail.com", "incognitomail.net",
    "incognitomail.org", "infocom.zp.ua", "inoutmail.de",
    "inoutmail.eu", "inoutmail.info", "inoutmail.net", "insorg-mail.info",
    "intopwa.com", "ip6.li", "irish2me.com", "iroid.com",
    "iu54.com", "jetable.com", "jetable.fr.nf", "jetable.net",
    "jetable.org", "jnxjn.com", "jourrapide.com", "jsrsolutions.com",
    "junk1e.com", "junkmail.com", "justemail.net", "kasmail.com",
    "kaspop.com", "keepmymail.com", "killmail.com", "killmail.net",
    "kir.ch.tc", "klassmaster.com", "klassmaster.net", "klzlk.com",
    "koszmail.pl", "kurzepost.de", "letthemeatspam.com", "lhsdv.com",
    "lifebyfood.com", "link2mail.net", "litedrop.com", "lol.ovpn.to",
    "lookugly.com", "lopl.co.cc", "lortemail.dk", "losemymail.com",
    "lovemeleaveme.com", "lr78.com", "lukop.dk", "luxusmail.org",
    "m4ilweb.info", "maboard.com", "mac-24.com", "mail-temp.com",
    "mail-tester.com", "mail.gw", "mail.mezimages.net",
    "mail.org.uk", "mail.rescueteam.com", "mail.svenz.eu",
    "mail.tm", "mail.zp.ua", "mail2rss.org", "mail333.com",
    "mail4trash.com", "mailb.ro", "mailbidon.com", "mailbiz.biz",
    "mailblocks.com", "mailbox.in.ua", "mailbox92.biz", "mailbucket.org",
    "mailcatch.com", "mailde.de", "mailde.info", "maildrop.cc",
    "maileater.com", "maileimer.de", "mailexpire.com", "mailfa.tk",
    "mailforspam.com", "mailfreeonline.com", "mailguard.me",
    "mailimate.com", "mailin8r.com", "mailinater.com", "mailinblack.com",
    "mailincubator.com", "mailinator.com", "mailinator.net",
    "mailinator.org", "mailinator.us", "mailinator2.com",
    "mailinbox.cf", "mailinbox.ga", "mailinbox.gq", "mailinbox.ml",
    "mailinbox.tk", "mailita.tk", "mailjunk.com", "mailjunkie.com",
    "mailkutu.com", "mailme.ir", "mailme.lv", "mailme24.com",
    "mailmetrash.com", "mailmoat.com", "mailms.com", "mailnator.com",
    "mailnesia.com", "mailnull.com", "mailorg.org", "mailpick.biz",
    "mailproxsy.com", "mailquack.com", "mailrock.biz", "mailsac.com",
    "mailshell.com", "mailsiphon.com", "mailslite.com", "mailspam.xyz",
    "mailtemp.info", "mailtemporaire.com", "mailtemporaire.fr",
    "mailtome.de", "mailtothis.com", "mailtrash.net", "mailtv.net",
    "mailtv.tv", "mailzilla.com", "mailzilla.org", "makemetheking.com",
    "manifestgenerator.com", "manybrain.com", "mbx.cc", "mega.zik.dj",
    "meinspamschutz.de", "meltmail.com", "merepost.com", "messagebeamer.de",
    "mierdamail.com", "migmail.net", "migmail.pl", "mintemail.com",
    "minuteinbox.com", "misterpinball.de", "mm.my", "moakt.com",
    "moakt.ws", "mobileninja.co.uk", "mockmyinbox.com", "mohmal.com",
    "mohmal.in", "mohmal.tech", "moncourrier.fr.nf", "monemail.fr.nf",
    "monmail.fr.nf", "monumentmail.com", "mostlysunny.com",
    "mt2009.com", "mt2014.com", "mycleaninbox.net", "mymail-in.net",
    "mymailoasis.com", "mypacks.net", "myphantomemail.com",
    "myrobotmail.com", "myspaceinc.com", "myspaceinc.net",
    "myspaceinc.org", "myspacepimpedup.com", "mytemp.email",
    "mytempmail.com", "mytrashmail.com", "nabuma.com", "nada.email",
    "nada.ltd", "nepwk.com", "nervmich.net", "nervtmich.net",
    "netmails.com", "netmails.net", "neverbox.com", "nice-4u.com",
    "nincsmail.com", "nnh.com", "no-spam.ws", "noblepioneer.com",
    "nobulk.com", "noclickemail.com", "nogmailspam.info", "nomail.cf",
    "nomail.ga", "nomail.gq", "nomail.ml", "nomail.xl.cx",
    "nomail2me.com", "nomorespamemails.com", "nonspam.eu",
    "nonspammer.de", "noref.in", "nospam.ze.tc", "nospam4.us",
    "nospamfor.us", "nospammail.net", "nospamthanks.info",
    "notmailinator.com", "nowmymail.com", "nurfuerspam.de",
    "objectmail.com", "obobbo.com", "odaymail.com",
    "odnorazovoe.ru", "oneoffemail.com", "oneoffmail.com",
    "onewaymail.com", "onlatedotcom.info", "oopi.org",
    "opayq.com", "ordinaryamerican.net", "otherinbox.com",
    "ourklips.com", "outlawspam.com", "ovpn.to", "owlpic.com",
    "owlymail.com", "pancakemail.com", "paplease.com", "pcusers.otherinbox.com",
    "peterdethier.com", "petml.com", "plexolan.de",     "pokemail.net", "poofy.org", "pookmail.com", "pookmail.com",
    "privatdemail.net", "privy-mail.com",
    "privymail.de", "proxymail.eu", "prtnx.com", "punkass.com",
    "putthisinyourspamdatabase.com", "quickinbox.com",
    "quickmail.nl", "rcpt.at", "reallymymail.com", "recode.me",
    "recursor.net", "redfeathercrow.com", "regbypass.com",
    "regbypass.comsafe-mail.net", "rejectmail.com", "reliable-mail.com",
    "rhyta.com", "rklips.com", "rmqkr.net", "rppkn.com",
    "rtrtr.com", "s0ny.net", "safersignup.de",
    "safetymail.info", "safetypost.de", "sandelf.de", "saynotospams.com",
    "schafmail.de", "schrott-email.de", "secretemail.de",
    "secure-mail.biz", "selfdestructingmail.com", "sendspamhere.com",
    "senseless-entertainment.com", "services391.com", "sharedmailbox.org",
    "sharklasers.com", "shieldedmail.com", "shiftmail.com",
    "shitmail.me", "shitmail.org", "shortmail.net", "sibmail.com",
    "sinnlos-mail.de", "slaskpost.se", "slopsbox.com",
    "smashmail.de", "smellfear.com", "snakemail.com", "sneakemail.com",
    "sneakmail.de", "snkmail.com", "sofort-mail.de", "sofortmail.de",
    "sogetthis.com", "soodonims.com", "spam.la", "spam.su",
    "spam4.me", "spamavert.com", "spambob.com", "spambob.net",
    "spambob.org", "spambog.com", "spambog.de", "spambog.net",
    "spambog.ru", "spambox.info", "spambox.irishspringrealty.com",
    "spambox.us", "spamcannon.com", "spamcannon.net", "spamcon.org",
    "spamcorptastic.com", "spamcowboy.com", "spamcowboy.net",
    "spamcowboy.org", "spamday.com", "spamex.com", "spamfree24.com",
    "spamfree24.de", "spamfree24.eu", "spamfree24.info",
    "spamfree24.net", "spamfree24.org", "spamgoes.in",     "spamherelots.com",
    "spamhereplease.com", "spamhole.com", "spamify.com", "spaminator.de",
    "spamkill.info", "spaml.com", "spaml.de", "spammotel.com",
    "spamobox.com", "spamoff.de", "spamsalad.in", "spamserver.info",
    "spamslicer.com", "spamspot.com", "spamstack.net", "spamthis.co.uk",
    "spamthisplease.com", "spamtrail.com", "spamtroll.net",
    "speed.1s.fr", "spoofmail.de", "spymail.one", "squizzy.de",
    "sry.li", "ssl.tls.cloudns.asia", "startkeys.com", "stinkefinger.net",
    "stop-my-spam.com", "streetwisemail.com", "stuffmail.de",
    "super-auswahl.de", "supergreatmail.com", "supermailer.jp",
    "superrito.com", "suremail.info", "tafmail.com", "tagyourself.com",
    "talkinator.com", "tapchicuoihoi.com", "teewars.org",
    "teleworm.com", "teleworm.us", "temp-mail.com", "temp-mail.io",
    "temp-mail.net", "temp-mail.org", "temp-mail.ru", "temp-mailbox.com",
    "tempemail.biz", "tempemail.co", "tempemail.co.za", "tempemail.com",
    "tempemail.net", "tempemail.org", "tempinbox.co.uk",
    "tempinbox.com", "tempinbox.xyz", "tempmail.biz", "tempmail.co",
    "tempmail.com", "tempmail.de", "tempmail.eu", "tempmail.it",
    "tempmail.net", "tempmail.ninja", "tempmail.org", "tempmail.plus",
    "tempmail.pp.ua", "tempmail.us", "tempmail.ws", "tempmail2.com",
    "tempmailaddress.com", "tempmaildemo.com", "tempmailer.com",
    "tempmailer.de", "tempmailo.com", "tempmails.net", "tempmailx.com",
    "tempomail.fr", "temporarily.de", "temporarioemail.com.br",
    "temporaryemail.net", "temporaryemail.us", "temporaryforwarding.com",
    "temporaryinbox.com", "temporarymailaddress.com", "tempr.email",
    "tempsky.com", "tempthe.net", "tempymail.com", "thanksnospam.info",
    "thankyou2010.com", "thc.st", "thelimestones.com", "thisisnotmyrealemail.com",
    "throwam.com", "throwaway.email", "throwawayemailaddresses.com",
    "throwawaymail.com", "throwawaymailbox.com", "throwmail.com",
    "tittbit.in", "tmail.ws", "tmailinator.com", "tmp.emeraldwebmail.com",
    "tmpbox.net", "tmpeml.com", "tmpmail.net", "tmpmail.org",
    "tmpmailtor.com", "toiea.com", "toomail.biz", "topranklist.de",
    "tradermail.info", "trash-amil.com", "trash-mail.at",
    "trash-mail.com", "trash-mail.de", "trash2009.com", "trash2010.com",
    "trash2011.com", "trashcanmail.com", "trashemail.de",
    "trashinbox.com", "trashmail.at", "trashmail.com", "trashmail.de",
    "trashmail.me", "trashmail.net", "trashmail.org", "trashmail.ws",
    "trashmailer.com", "trashmails.com", "trashymail.com",
    "trashymail.net", "trayna.com", "trbvm.com", "trbvn.com",
    "trbvo.com", "trbvr.com", "trialmail.de", "trickmail.net",
    "trillianpro.com", "trollmail.de", "turual.com", "twinmail.de",
    "twoweirdtricks.com", "tyldd.com", "uggsrock.com", "umail.net",
    "uroid.com", "us.af", "venompen.com", "vermutlich.net",
    "veryrealemail.com", "viditag.com", "viewcastmedia.com",
    "viewcastmedia.net", "viewcastmedia.org", "vomoto.com",
    "vpn.st", "vsimcard.com", "vubby.com", "wasteland.rfc822.org",
    "webemail.me", "webm4il.info", "weg-werf-email.de", "wegwerf-email-addressen.de",
    "wegwerf-email.de", "wegwerf-email.net", "wegwerf-email.org",
    "wegwerf-emails.de", "wegwerfadresse.de", "wegwerfemail.com",
    "wegwerfemail.de", "wegwerfemail.info", "wegwerfemail.net",
    "wegwerfemail.org", "wegwerfmail.de", "wegwerfmail.info",
    "wegwerfmail.net", "wegwerfmail.org", "wetrainbayarea.com",
    "wetrainbayarea.org", "wh4f.org", "whyspam.me", "wickmail.net",
    "willhackforfood.biz", "willselfdestruct.com", "winemaven.info",
    "wronghead.com", "wuzup.net", "wuzupmail.net", "www.e4ward.com",
    "www.gishpuppy.com", "www.mailinator.com", "x.ip6.li", "xagloo.com",
    "xemaps.com", "xents.com", "xmaily.com", "xoxy.net", "xyzfree.net",
    "yapped.net", "yep.it", "yogamaven.com", "yopmail.com",
    "yopmail.fr", "yopmail.net", "yopmail.org",     "yuurok.com", "z1p.biz", "zehnminuten.de", "zehnminutenmail.de",
    "zippymail.info", "zoemail.com", "zoemail.net", "zoemail.org",
    "zomg.info",
}

# Pola nama yang sangat khas layanan temp mail. Dipakai untuk domain
# baru yang belum masuk blocklist dan untuk host MX.
_POLA_DISPOSABLE = re.compile(
    r"(temp[-.]?mail|temp[-.]?inbox|temp[-.]?email|disposable[-.]?mail|"
    r"throwaway|trash[-.]?mail|fake[-.]?inbox|minute[-.]?inbox|"
    r"burner[-.]?mail|guerrilla[-.]?mail|guerilla[-.]?mail|"
    r"mailinator|yopmail|tmp[-.]?mail|10[-.]?minute|1sec[-.]?mail|"
    r"spam[-.]?box|spam[-.]?gourmet|wegwerf|jetable|"
    r"harakiri[-.]?mail|mint[-.]?email|sharklasers)",
    re.IGNORECASE,
)

# Host MX yang dikenal melayani inbox disposable. Suffix match.
MX_DISPOSABLE = {
    "mailinator.com", "guerrillamail.com", "guerillamail.com",
    "yopmail.com", "mail.tm", "mail.gw", "1secmail.com",
    "temp-mail.org", "tempmail.com", "getnada.com", "nada.email",
    "maildrop.cc", "mailnesia.com", "sharklasers.com", "grr.la",
    "mohmal.com", "moakt.com", "tempmail.plus", "fexpost.com",
    "dropmail.me", "inboxkitten.com", "burnermail.io", "mailsac.com",
    "emailondeck.com", "dispostable.com", "throwawaymail.com",
    "minuteinbox.com", "luxusmail.org", "tempinbox.com",
    "generator.email", "crazymailing.com", "emailfake.com",
}

_RE_LOCAL = re.compile(r"^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+$")
_RE_LABEL = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
_MX_CACHE = {}
_MX_LOCK = threading.Lock()


def _daftar_env(kunci):
    hasil = set()
    for bagian in os.environ.get(kunci, "").split(","):
        domain = bagian.strip().lower().strip(".")
        if domain:
            hasil.add(domain)
    return hasil


def _cocok_suffix(domain, daftar):
    """True bila domain sama dengan entri daftar atau subdomainnya."""
    domain = (domain or "").lower().strip(".")
    if not domain:
        return False
    bagian = domain.split(".")
    for i in range(len(bagian) - 1):
        if ".".join(bagian[i:]) in daftar:
            return True
    return domain in daftar


def normalisasi_email(email):
    """Return email ternormalisasi (IDNA) atau None bila format buruk."""
    if not isinstance(email, str):
        return None
    email = email.strip().lower()
    if not email or len(email) > 254 or email.count("@") != 1:
        return None
    if any(ord(ch) < 33 or ord(ch) == 127 for ch in email):
        return None
    lokal, domain = email.rsplit("@", 1)
    domain = domain.strip(".")
    if not (1 <= len(lokal) <= 64) or not _RE_LOCAL.match(lokal):
        return None
    if lokal.startswith(".") or lokal.endswith(".") or ".." in lokal:
        return None
    if not domain or len(domain) > 253 or "." not in domain:
        return None
    # Tolak IP literal / domain angka semua.
    if re.fullmatch(r"[0-9.]+", domain):
        return None
    try:
        domain_idna = domain.encode("idna").decode("ascii").lower()
    except Exception:
        return None
    label = domain_idna.split(".")
    if len(label) < 2 or any(not _RE_LABEL.match(x) for x in label):
        return None
    tld = label[-1]
    if len(tld) < 2 or not (tld.isalpha() or tld.startswith("xn--")):
        return None
    return lokal + "@" + domain_idna


def domain_dari(email):
    email = normalisasi_email(email)
    return email.rsplit("@", 1)[-1] if email else None


def domain_disposable(domain):
    """True bila domain/subdomain/pola nama dikenal disposable."""
    domain = (domain or "").lower().strip(".")
    if not domain:
        return False
    if _cocok_suffix(domain, _daftar_env("EMAIL_DOMAIN_ALLOWLIST")):
        return False
    if _cocok_suffix(domain, _daftar_env("EMAIL_DOMAIN_BLOCKLIST")):
        return True
    if _cocok_suffix(domain, DOMAIN_DISPOSABLE):
        return True
    return bool(_POLA_DISPOSABLE.search(domain))


def _mx_disposable(host_mx):
    for host in host_mx or []:
        host = str(host or "").lower().strip(".")
        if not host or host == ".":
            continue
        if _cocok_suffix(host, _daftar_env("EMAIL_DOMAIN_ALLOWLIST")):
            continue
        if (_cocok_suffix(host, MX_DISPOSABLE)
                or _cocok_suffix(host, DOMAIN_DISPOSABLE)
                or _cocok_suffix(host, _daftar_env("EMAIL_DOMAIN_BLOCKLIST"))
                or _POLA_DISPOSABLE.search(host)):
            return True
    return False


def _nameserver():
    server = []
    try:
        with open("/etc/resolv.conf", encoding="utf-8", errors="ignore") as f:
            for baris in f:
                bagian = baris.split()
                if len(bagian) >= 2 and bagian[0] == "nameserver":
                    server.append(bagian[1])
    except OSError:
        pass
    for cadangan in ("1.1.1.1", "8.8.8.8"):
        if cadangan not in server:
            server.append(cadangan)
    return server[:4]


def _baca_nama_dns(data, offset):
    """Baca nama DNS (termasuk pointer kompresi). Return (nama, next)."""
    label = []
    lompatan = 0
    berikut = None
    while True:
        if offset >= len(data):
            raise ValueError("dns pendek")
        panjang = data[offset]
        if panjang == 0:
            offset += 1
            break
        if panjang & 0xC0 == 0xC0:
            if offset + 1 >= len(data):
                raise ValueError("pointer dns pendek")
            pointer = ((panjang & 0x3F) << 8) | data[offset + 1]
            if berikut is None:
                berikut = offset + 2
            offset = pointer
            lompatan += 1
            if lompatan > 20:
                raise ValueError("pointer dns berputar")
            continue
        if panjang & 0xC0:
            raise ValueError("label dns buruk")
        offset += 1
        if offset + panjang > len(data):
            raise ValueError("label dns pendek")
        label.append(data[offset:offset + panjang].decode("ascii", "ignore"))
        offset += panjang
    return ".".join(label).lower().strip("."), (berikut if berikut is not None else offset)


def _mx_udp(domain, timeout=2.5):
    """Query MX via DNS UDP. Return (status, [host]).

    status: ok | tidak_ada | nxdomain | gagal
    """
    txid = secrets.randbits(16)
    qname = b"".join(bytes([len(x)]) + x.encode("ascii")
                     for x in domain.split(".")) + b"\x00"
    paket = struct.pack("!HHHHHH", txid, 0x0100, 1, 0, 0, 0) + qname + struct.pack("!HH", 15, 1)
    for server in _nameserver():
        try:
            keluarga = socket.AF_INET6 if ":" in server else socket.AF_INET
            with socket.socket(keluarga, socket.SOCK_DGRAM) as sock:
                sock.settimeout(timeout)
                sock.sendto(paket, (server, 53))
                data, _ = sock.recvfrom(4096)
        except OSError:
            continue
        try:
            if len(data) < 12:
                continue
            rid, flags, qd, an, _ns, _ar = struct.unpack("!HHHHHH", data[:12])
            if rid != txid:
                continue
            rcode = flags & 0x000F
            if rcode == 3:
                return "nxdomain", []
            if rcode != 0:
                continue
            offset = 12
            for _ in range(qd):
                _nama, offset = _baca_nama_dns(data, offset)
                offset += 4
            host = []
            for _ in range(an):
                _nama, offset = _baca_nama_dns(data, offset)
                if offset + 10 > len(data):
                    raise ValueError("jawaban dns pendek")
                tipe, _kelas, _ttl, rdlen = struct.unpack(
                    "!HHIH", data[offset:offset + 10])
                offset += 10
                rdata = data[offset:offset + rdlen]
                if tipe == 15 and len(rdata) >= 3:
                    nama_mx, _ = _baca_nama_dns(data, offset + 2)
                    if nama_mx and nama_mx != ".":
                        host.append(nama_mx)
                offset += rdlen
            return ("ok", host) if host else ("tidak_ada", [])
        except Exception:
            continue
    return "gagal", []


def _mx_doh(domain, timeout=3.0):
    """Cadangan DNS-over-HTTPS Cloudflare bila UDP diblokir."""
    url = "https://cloudflare-dns.com/dns-query?" + urllib.parse.urlencode(
        {"name": domain, "type": "MX"})
    req = urllib.request.Request(
        url, headers={"Accept": "application/dns-json",
                      "User-Agent": "PIN-MEDIA-AI-email-guard/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", "ignore"))
    except Exception:
        return "gagal", []
    status = data.get("Status")
    if status == 3:
        return "nxdomain", []
    if status != 0:
        return "gagal", []
    host = []
    for jawaban in data.get("Answer") or []:
        if jawaban.get("type") != 15:
            continue
        bagian = str(jawaban.get("data") or "").strip().split()
        nama = bagian[-1].lower().strip(".") if bagian else ""
        if nama and nama != ".":
            host.append(nama)
    return ("ok", host) if host else ("tidak_ada", [])


def lookup_mx(domain):
    """Return (status, [host MX]) dengan cache proses."""
    domain = (domain or "").lower().strip(".")
    kini = time.time()
    with _MX_LOCK:
        cache = _MX_CACHE.get(domain)
        if cache and cache[0] > kini:
            return cache[1], list(cache[2])
    status, host = _mx_udp(domain)
    if status == "gagal":
        status, host = _mx_doh(domain)
    ttl = 6 * 3600 if status in ("ok", "tidak_ada", "nxdomain") else 300
    with _MX_LOCK:
        if len(_MX_CACHE) > 2000:
            _MX_CACHE.clear()
        _MX_CACHE[domain] = (kini + ttl, status, list(host))
    return status, host


def periksa_email(email, wajib_mx=False, resolver=None):
    """Periksa email untuk daftar/masuk.

    Return dict: {ok, email, domain, kode, error, mx}
    ``wajib_mx=True`` untuk pendaftaran baru: domain harus punya MX
    yang bisa diverifikasi dan bukan MX disposable.
    ``resolver`` hanya untuk pengujian: callable(domain)->(status,[mx]).
    """
    ternormal = normalisasi_email(email)
    if not ternormal:
        return {"ok": False, "email": None, "domain": None,
                "kode": "format_email", "error": PESAN_FORMAT, "mx": []}
    domain = ternormal.rsplit("@", 1)[-1]
    if _cocok_suffix(domain, _daftar_env("EMAIL_DOMAIN_ALLOWLIST")):
        return {"ok": True, "email": ternormal, "domain": domain,
                "kode": "allowlist", "error": None, "mx": []}
    if domain_disposable(domain):
        return {"ok": False, "email": ternormal, "domain": domain,
                "kode": "email_sementara", "error": PESAN_TEMP_MAIL, "mx": []}
    if domain in DOMAIN_PERMANEN:
        return {"ok": True, "email": ternormal, "domain": domain,
                "kode": "permanen", "error": None, "mx": []}
    if os.environ.get("EMAIL_MX_CHECK", "1").strip() == "0" and resolver is None:
        return {"ok": True, "email": ternormal, "domain": domain,
                "kode": "mx_dimatikan", "error": None, "mx": []}
    status, host_mx = (resolver(domain) if resolver else lookup_mx(domain))
    if status == "ok" and _mx_disposable(host_mx):
        return {"ok": False, "email": ternormal, "domain": domain,
                "kode": "email_sementara", "error": PESAN_TEMP_MAIL,
                "mx": host_mx}
    if wajib_mx:
        if status in ("tidak_ada", "nxdomain"):
            return {"ok": False, "email": ternormal, "domain": domain,
                    "kode": "domain_tidak_menerima_email",
                    "error": PESAN_DOMAIN_MATI, "mx": host_mx}
        if status != "ok":
            return {"ok": False, "email": ternormal, "domain": domain,
                    "kode": "mx_tidak_terverifikasi",
                    "error": PESAN_MX_GAGAL, "mx": host_mx}
    return {"ok": True, "email": ternormal, "domain": domain,
            "kode": "ok", "error": None, "mx": host_mx}
