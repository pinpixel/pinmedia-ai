#!/usr/bin/env python3
"""Dashboard web PIN MEDIA AI.

Sidebar semua menu, tema hitam hangat + gading + emas champagne.
Fungsi web: Studio video/gambar/musik/motion, posting dan auto-post
jadwal Galeri Kreator, profil sosial, AI Editing, downloader
TikTok/Reels berizin + file langsung legal (YouTube sementara tidak
tersedia), Developer API, invoice manual top up/paket, storage
salinan hasil, riwayat, aset, poin, admin. Kalodata tampil sebagai
Coming Soon; API/impor datanya belum dibuka. Auto-post eksternal
tidak diklaim aktif tanpa OAuth/API resmi.
"""

WEB_PANEL = """
<section id="studio-web" class="pm-wrap __PM_AUTH_CLASS__">
<style>
.pm-wrap{width:100vw;margin:0 calc(50% - 50vw);padding:0;background:#0c0a08;color:#f3ecdd;font-family:'Plus Jakarta Sans',system-ui,sans-serif}
.pm-top{display:flex;align-items:center;gap:12px;padding:12px 16px;border-bottom:1px solid #2c2619;background:rgba(12,10,8,.88);backdrop-filter:blur(10px);flex-wrap:wrap;position:sticky;top:0;z-index:30}
.pm-logo{width:40px;height:40px;flex:none;display:grid;place-items:center;border-radius:50%;border:1px solid #2c2619;background:#201b13;color:#c9a45c;font-family:Fraunces,Georgia,serif;font-size:13px}
.pm-brand{line-height:1.15}.pm-brand b{font-family:Fraunces,Georgia,serif;font-size:1.13rem;letter-spacing:.02em}
.pm-brand small{display:block;margin-top:2px;font-size:.75rem;color:#a89e8a}
.pm-saldo{margin-left:auto;font-family:monospace;text-align:right;font-size:.92rem}
.pm-saldo b{color:#c9a45c}
.pm-layout{display:flex;align-items:stretch}
.pm-side{flex:0 0 264px;padding:16px 12px;border-right:1px solid #2c2619;background:#0c0a08;display:flex;flex-direction:column;gap:2px;max-height:calc(100dvh - 65px);overflow-y:auto;position:sticky;top:65px}
.pm-side h5{font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#a89e8a;margin:20px 8px 6px}
.pm-side h5:first-child{margin-top:0}
.pm-menu{display:flex;align-items:center;gap:12px;width:100%;text-align:left;padding:10px 14px;border-radius:16px;border:0;background:transparent;color:#f3ecdd;cursor:pointer;font:inherit;font-size:.9rem;font-weight:600}
.pm-menu:hover{background:#16130e}
.pm-menu.aktif{background:#201b13;color:#f3ecdd;font-weight:700;box-shadow:inset 0 0 0 1px #2c2619}
.pm-badge{margin-left:auto;font-size:10px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:2px 8px;border-radius:99px;border:1px solid #c9a45c;color:#c9a45c;white-space:nowrap}
.pm-menu.aktif .pm-badge{background:rgba(36,26,8,.18);color:#221a08}
.pm-main{flex:1 1 340px;padding:24px 16px 96px;min-width:280px;max-width:1024px;margin-inline:auto;width:100%;box-sizing:border-box}
.pm-main h3{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:1.5rem;margin:0 0 6px;color:#f3ecdd}.pm-main h4{font-family:Fraunces,Georgia,serif;font-weight:600;font-size:1.13rem}
.pm-sub{line-height:1.65;color:#a89e8a;margin:0 0 16px}
.pm-card{border:1px solid #2c2619;border-radius:20px;padding:20px;background:#16130e;margin-bottom:14px}
.pm-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin-bottom:14px}
.pm-model{text-align:left;padding:13px;border-radius:13px;cursor:pointer;background:#16130e;color:#f3ecdd;border:2px solid #2c2619;font:inherit}
.pm-model.pilih{border-color:#c9a45c;background:rgba(201,164,92,.10)}
.pm-input{width:100%;box-sizing:border-box;padding:13px;border-radius:12px;background:#16130e;color:#fff;border:1px solid rgba(216,179,106,.5);font:inherit}
.pm-btn{padding:13px 24px;border-radius:16px;border:0;background:#c9a45c;color:#221a08;font-weight:800;cursor:pointer;font:inherit}
.pm-btn:disabled{opacity:.55;cursor:wait}
.pm-btn2{padding:12px 18px;border-radius:16px;border:1px solid #2c2619;background:#16130e;color:#f3ecdd;font-weight:700;cursor:pointer;font:inherit}
.pm-row{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:12px 0}
.pm-link{color:#c9a45c;font-weight:700}
.pm-baris{border-bottom:1px solid rgba(201,164,92,.14);padding:10px 0;margin:0;line-height:1.6}
.pm-segera{text-align:center;padding:34px 18px}
.pm-segera .pm-ikon{font-size:2.2rem}
.pm-hasil{border:1px dashed #2c2619;border-radius:14px;padding:18px;text-align:center;min-height:90px;display:flex;align-items:center;justify-content:center}
.pm-angka{font-family:Fraunces,Georgia,serif;font-size:1.7rem;color:#f3ecdd}
.pm-avatar{width:40px;height:40px;flex:none;display:grid;place-items:center;border-radius:50%;background:#c9a45c;color:#221a08;font-family:Fraunces,Georgia,serif;font-size:.9rem}
.pm-profil-card{display:flex;gap:12px;align-items:center}
.pm-profil-card b{display:block;font-size:1.05rem}.pm-profil-card small{color:#a89e8a;word-break:break-all}
.pm-ikon-brand{width:30px;height:30px;object-fit:contain;border-radius:8px;background:#fff;padding:3px;box-sizing:border-box;vertical-align:middle;margin-right:8px}
.pm-bottom{display:none}
/* Gerbang login: sebelum masuk tidak ada saldo/profil/dashboard/bottom bar.
   Server memberi kelas pm-masuk bila sesi valid; JS menambahkannya
   setelah login OTP/kode bot/Google berhasil. */
#pmStudio,#pmAdminConsole{display:none}
.pm-wrap.pm-masuk #pmLogin{display:none}
.pm-wrap.pm-masuk:not(.pm-admin) #pmStudio{display:block}
.pm-wrap.pm-masuk.pm-admin #pmAdminConsole{display:block}
.pm-wrap:not(.pm-masuk) .pm-saldo,.pm-wrap:not(.pm-masuk) .pm-mode{display:none!important}
/* Mode Guest: jelajah dashboard/studio/katalog/galeri tanpa login.
   Saldo, profil pribadi, dan aksi berbayar tetap terkunci login. */
.pm-wrap.pm-tamu #pmStudio{display:block}
.pm-wrap.pm-tamu #pmLogin{display:none}
.pm-wrap.pm-tamu.pm-login-buka #pmStudio{display:none}
.pm-wrap.pm-tamu.pm-login-buka #pmLogin{display:block}
.pm-guest-only{display:none!important}
.pm-wrap.pm-tamu .pm-guest-only{display:block!important}
.pm-wrap.pm-tamu .pm-guest-flex{display:inline-flex!important}
.pm-wrap.pm-tamu .pm-saldo-card,.pm-wrap.pm-tamu #pmSideProfil,.pm-wrap.pm-tamu #pmKeluar,.pm-wrap.pm-tamu .pm-credit-pill,.pm-wrap.pm-tamu .pm-top-avatar{display:none!important}
.pm-wrap.pm-tamu .pm-dash-stats .pm-card:nth-child(-n+3),.pm-wrap.pm-tamu .pm-dash-bawah{display:none!important}
.pm-guest-banner{border:1px solid #3a2f1c;border-radius:18px;padding:16px;background:linear-gradient(145deg,#211a10,#12100c);margin:0 0 14px}
.pm-guest-banner b{display:block;margin-bottom:4px}.pm-guest-banner p{margin:0;color:#a89e8a;line-height:1.55;font-size:.88rem}
.pm-guest-masuk{margin-left:auto;border:0;border-radius:999px;padding:9px 16px;background:#c9a45c;color:#221a08;font:inherit;font-weight:800;cursor:pointer;white-space:nowrap}
.pm-sub-masuk{display:none}
.pm-wrap.pm-masuk .pm-sub-masuk{display:block}
.pm-wrap.pm-masuk .pm-sub-tamu{display:none}
@media(max-width:760px){.pm-wrap{margin:24px 0 84px;border-radius:18px}.pm-top{padding:14px}.pm-saldo{font-size:.82rem}.pm-layout{flex-direction:column}.pm-side{display:none;flex:none;max-height:none;border-right:0;border-bottom:1px solid #2c2619}.pm-side.buka{display:flex}.pm-main{padding:18px 14px 28px;min-width:0}.pm-grid{grid-template-columns:1fr 1fr}.pm-wrap.pm-masuk:not(.pm-admin) .pm-bottom,.pm-wrap.pm-tamu:not(.pm-login-buka) .pm-bottom{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:80;gap:2px;padding:8px 8px calc(8px + env(safe-area-inset-bottom));background:rgba(12,10,8,.94);border-top:1px solid #2c2619;backdrop-filter:blur(10px)}.pm-bottom button{flex:1;border:0;background:transparent;color:#a89e8a;font:inherit;font-size:.68rem;font-weight:700;padding:6px 1px;border-radius:12px;cursor:pointer}.pm-bottom button.aktif{background:#c9a45c;color:#221a08}.pm-bottom span{display:block;font-size:1.15rem;margin-bottom:2px}}

.pm-mode{display:none;gap:0;background:#16130e;border:1px solid #2c2619;border-radius:999px;padding:4px}
.pm-mode button{border:0;background:transparent;color:#f3ecdd;font:inherit;font-weight:800;padding:8px 16px;border-radius:999px;cursor:pointer}
.pm-mode button.aktif{background:#c9a45c;color:#221a08}
.pm-auth{max-width:430px;margin:0 auto;padding:28px 22px}
.pm-auth h3{font-family:Fraunces,Georgia,serif;font-size:1.5rem;margin:0 0 6px}
.pm-google{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;box-sizing:border-box;padding:14px 20px;border-radius:12px;border:1px solid rgba(245,239,228,.55);background:#fff;color:#1f1f1f;font-weight:800;text-decoration:none}
.pm-google .g{font-weight:900;font-size:1.15rem}
.pm-google svg{flex:none;display:block}
.pm-divider{display:flex;align-items:center;gap:12px;color:#a89e8a;margin:18px 0;font-size:.85rem}
.pm-divider::before,.pm-divider::after{content:"";flex:1;border-top:1px solid #2c2619}
.pm-tabs{display:flex;gap:8px;margin:14px 0}
.pm-tabs button{flex:1}
.pm-profil{margin-top:auto;padding:14px 8px 6px;border-top:1px solid #2c2619;color:#a89e8a;font-size:.9rem;line-height:1.5;display:flex;gap:12px;align-items:center}
.pm-profil b{color:#f3ecdd}
@media(max-width:760px){.pm-profil{display:block}.pm-mode{order:3}}

/* ===== Mode aplikasi layar penuh: tiap menu halaman sendiri =====
   Landing tidak ikut scroll. Hanya .pm-main halaman aktif yang
   scroll atas-bawah; sidebar/topbar/bottom bar tetap di tempat. */
body.pm-app{overflow:hidden;height:100dvh}
body.pm-app>header,body.pm-app>footer{display:none!important}
body.pm-app main>*:not(#studio-web){display:none!important}
body.pm-app .wrap{width:100%;margin:0}
body.pm-app main{height:100dvh}
body.pm-app #studio-web{position:fixed;inset:0;z-index:70;width:100vw;height:100dvh;margin:0;overflow:hidden;display:flex;flex-direction:column}
.pm-top{flex:none;min-height:57px;box-sizing:border-box}
.pm-app-burger{display:none;width:42px;height:42px;flex:none;border-radius:12px;border:1px solid #2c2619;background:#16130e;color:#f3ecdd;cursor:pointer;font-size:1.15rem}
.pm-page-title{display:none;font-weight:800;font-size:1rem;white-space:nowrap}
.pm-credit-pill{display:none;align-items:center;gap:6px;margin-left:auto;border:1px solid #2c2619;background:#16130e;color:#f3ecdd;border-radius:999px;padding:8px 13px;font:inherit;font-weight:800;cursor:pointer;white-space:nowrap}
.pm-credit-pill b{color:#e6c887}
.pm-top-avatar{display:none;width:38px;height:38px;flex:none;border:0;border-radius:50%;background:#c9a45c;color:#221a08;font-family:Fraunces,Georgia,serif;font-weight:800;cursor:pointer}
body.pm-app .pm-page-title{display:block}
body.pm-app.pm-masuk .pm-credit-pill{display:inline-flex}
body.pm-app.pm-masuk .pm-top-avatar{display:grid;place-items:center}
body.pm-admin-mode .pm-credit-pill,body.pm-admin-mode .pm-top-avatar{display:none!important}
body.pm-app .pm-brand,body.pm-app .pm-saldo{display:none!important}
#pmLogin,#pmStudio,#pmAdminConsole{min-height:0}
body.pm-app #pmLogin{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch}
body.pm-app #pmStudio,body.pm-app #pmAdminConsole{flex:1;min-height:0}
.pm-layout{height:100%;min-height:0}
.pm-side{height:100%;max-height:none;position:relative;top:auto;overflow-y:auto;overscroll-behavior:contain}
.pm-main{height:100%;overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;scrollbar-gutter:stable}
[data-panel],[data-admin-panel]{min-height:100%;box-sizing:border-box}
.pm-side-scrim{display:none}
@media(max-width:760px){
 .pm-app-burger{display:grid;place-items:center}
 .pm-wrap{margin:0;border-radius:0}
 .pm-main{padding:18px 14px 104px}
 .pm-side{display:flex!important;position:fixed;z-index:95;top:0;left:0;width:min(320px,86vw);height:100dvh;max-height:none;transform:translateX(-106%);transition:transform .28s cubic-bezier(.32,.72,.24,1);box-shadow:28px 0 70px rgba(0,0,0,.55)}
 .pm-side.buka{transform:translateX(0)}
 .pm-side-scrim{display:block;position:fixed;inset:0;z-index:94;background:rgba(5,4,3,.62);opacity:0;pointer-events:none;transition:opacity .25s}
 .pm-side-scrim.buka{opacity:1;pointer-events:auto}
 .pm-credit-pill{padding:7px 10px;font-size:.82rem}
 .pm-page-title{font-size:.94rem;overflow:hidden;text-overflow:ellipsis}
}
@media(prefers-reduced-motion:reduce){.pm-side,.pm-side-scrim{transition:none}}
/* ===== Profil kreator (branding PIN MEDIA) ===== */
.pm-prof{max-width:760px;margin:0 auto}
.pm-prof-cover{position:relative;height:210px;border-radius:22px;overflow:hidden;border:1px solid #2c2619;background:#16130e}
.pm-prof-cover img{width:100%;height:100%;object-fit:cover;display:block;filter:saturate(1.05)}
.pm-prof-cover::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(12,10,8,.18),rgba(12,10,8,.78))}
.pm-prof-cover b{position:absolute;z-index:2;left:0;right:0;top:34px;text-align:center;letter-spacing:.24em;font-size:.78rem;color:#f3ecdd;text-shadow:0 2px 18px #000}
.pm-prof-cover span{position:absolute;z-index:2;left:0;right:0;top:58px;text-align:center;font-family:Fraunces,Georgia,serif;font-size:1.7rem;font-weight:700;color:#fff;text-shadow:0 2px 22px #000}
.pm-prof-head{text-align:center;margin-top:-58px;position:relative;z-index:3;padding:0 16px}
.pm-prof-avatar{width:118px;height:118px;margin:0 auto;border-radius:50%;border:4px solid #0c0a08;outline:2px solid rgba(243,236,221,.75);background:#201b13;color:#f3ecdd;display:grid;place-items:center;font-size:2.6rem;font-weight:800;position:relative}
.pm-prof-cam{position:absolute;right:2px;bottom:4px;width:32px;height:32px;border-radius:50%;background:#c9a45c;color:#221a08;display:grid;place-items:center;font-size:.9rem;border:3px solid #0c0a08}
.pm-prof-head h3{font-family:"Plus Jakarta Sans",system-ui,sans-serif;font-size:1.45rem;font-weight:800;margin:14px 0 6px}
.pm-prof-id{display:inline-flex;gap:7px;align-items:center;border:1px solid #2c2619;background:#16130e;border-radius:999px;padding:5px 12px;color:#cbbfa8;font-size:.82rem;font-weight:700}
.pm-prof-bio{color:#a89e8a;margin:12px auto 0;max-width:34em;line-height:1.6}
.pm-prof-bio button{background:none;border:0;color:#c9a45c;font:inherit;font-weight:700;cursor:pointer;padding:2px}
.pm-prof-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:22px 0 14px}
.pm-prof-stats div{background:#16130e;border:1px solid #2c2619;border-radius:16px;padding:14px 4px;text-align:center}
.pm-prof-stats b{display:block;font-size:1.15rem}.pm-prof-stats small{color:#a89e8a;font-size:.62rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase}
.pm-prof-row{display:flex;align-items:center;gap:14px;width:100%;text-align:left;background:#16130e;border:1px solid #2c2619;color:#f3ecdd;border-radius:18px;padding:16px;margin:0 0 12px;font:inherit;cursor:pointer;box-sizing:border-box}
.pm-prof-row .ic{width:42px;height:42px;flex:none;display:grid;place-items:center;border-radius:13px;background:#201b13;font-size:1.15rem}
.pm-prof-row b{display:block}.pm-prof-row small{color:#a89e8a}.pm-prof-row .kanan{margin-left:auto;color:#a89e8a;font-weight:800}
.pm-upgrade{margin-left:auto;background:#c9a45c;color:#221a08;border-radius:999px;padding:6px 14px;font-size:.8rem;font-weight:900}
.pm-prof-tabs{display:flex;gap:26px;border-bottom:1px solid #2c2619;margin:24px 0 14px;overflow-x:auto}
.pm-prof-tabs button{background:none;border:0;border-bottom:2px solid transparent;color:#a89e8a;font:inherit;font-weight:800;padding:10px 2px;cursor:pointer;white-space:nowrap}
.pm-prof-tabs button.aktif{color:#f3ecdd;border-bottom-color:#c9a45c}
.pm-prof-filter{display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap}
.pm-prof-filter button{border:1px solid #2c2619;background:#16130e;color:#f3ecdd;border-radius:999px;padding:8px 16px;font:inherit;font-weight:800;cursor:pointer}
.pm-prof-filter button.aktif{background:#c9a45c;color:#221a08;border-color:#c9a45c}
.pm-karya-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.pm-karya{border:1px solid #2c2619;border-radius:18px;overflow:hidden;background:#16130e;color:#f3ecdd;text-decoration:none}
.pm-karya img,.pm-karya video{width:100%;aspect-ratio:4/5;object-fit:cover;display:block;background:#201b13}
.pm-karya video,.pm-dash-karya video,.pm-order-card video,.pm-social-card>video,.pm-thumb video{object-fit:contain;background:#000}
video.pm-media-potret{aspect-ratio:9/16!important;max-height:560px}
video.pm-media-lanskap{aspect-ratio:16/9!important;max-height:420px}
video.pm-media-persegi{aspect-ratio:1/1!important;max-height:520px}
.pm-karya div{padding:12px}.pm-karya small{color:#a89e8a}
.pm-prof-empty{text-align:center;border:1px solid #2c2619;border-radius:22px;padding:42px 22px;background:#12100c}
.pm-prof-empty .ic{width:58px;height:58px;margin:0 auto 16px;display:grid;place-items:center;border-radius:18px;background:#201b13;font-size:1.4rem}
@media(max-width:520px){.pm-prof-cover{height:190px}.pm-prof-stats{grid-template-columns:repeat(4,1fr)}}

/* Ikon mewah senada: garis tipis emas lembut di hitam hangat */
.pm-ic{width:19px;height:19px;flex:none;color:#c9a45c;vertical-align:-4px}
.pm-menu .pm-ic{width:20px;height:20px}
.pm-menu:hover .pm-ic,.pm-menu.aktif .pm-ic{color:#e6c887}
.pm-app-burger .pm-ic{width:21px;height:21px;color:#e6c887;vertical-align:middle}
.pm-credit-pill .pm-ic{width:17px;height:17px}
.pm-model .pm-ic{width:23px;height:23px}
.pm-segera .pm-ikon .pm-ic{width:42px;height:42px}
.pm-bottom .pm-ic{display:block;width:22px;height:22px;margin:0 auto 2px;color:inherit}
.pm-prof-row .ic .pm-ic{width:21px;height:21px}
.pm-prof-row small .pm-ic{width:14px;height:14px;vertical-align:-2px}
.pm-prof-cam .pm-ic{width:16px;height:16px;color:#221a08;vertical-align:middle}
.pm-prof-empty .ic .pm-ic{width:27px;height:27px}
.pm-prof-tabs .pm-ic,.pm-prof-filter .pm-ic{width:16px;height:16px;vertical-align:-3px;margin-right:5px}
.pm-prof-filter button.aktif .pm-ic{color:#221a08}
.pm-prof-id .pm-ic{width:15px;height:15px;vertical-align:-2px}
h4 .pm-ic{width:18px;height:18px;margin-right:2px}
.pm-btn2 .pm-ic{width:17px;height:17px;margin-right:2px}

/* ===== Dashboard ala studio video: padat, kartu gelap, emas senada ===== */
[data-panel="dashboard"]{max-width:1040px;margin:0 auto}
.pm-dash-hero{position:relative;overflow:hidden;border:1px solid #3a2f1c;border-radius:24px;padding:22px;margin-bottom:14px;background:radial-gradient(520px 220px at 88% -30%,rgba(201,164,92,.34),transparent 62%),linear-gradient(145deg,#211a10,#12100c 58%,#0c0a08)}
.pm-dash-hero::after{content:"";position:absolute;right:-44px;bottom:-72px;width:190px;height:190px;border:1px solid rgba(230,200,135,.28);border-radius:50%;box-shadow:0 0 0 24px rgba(201,164,92,.05),0 0 0 52px rgba(201,164,92,.035)}
.pm-dash-hero>*{position:relative;z-index:1}
.pm-dash-kicker{margin:0 0 7px;color:#e6c887;font-size:.68rem;font-weight:900;letter-spacing:.22em;text-transform:uppercase}
.pm-dash-hero h3{font-size:clamp(1.65rem,5vw,2.35rem)!important;line-height:1.12;max-width:13em}
.pm-dash-hero .pm-sub{max-width:38em;margin-bottom:0}
.pm-dash-stats{grid-template-columns:repeat(4,1fr)!important;margin-top:14px}
.pm-dash-stats .pm-card{margin:0;padding:16px;background:linear-gradient(160deg,#1d1810,#14110c);border-color:#332a1a}
.pm-dash-stats .pm-angka{font-size:1.55rem;margin-top:5px}
.pm-section-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin:28px 0 12px}
.pm-section-head h4{margin:0;font-size:1.18rem}
.pm-section-head p{margin:3px 0 0;color:#a89e8a;font-size:.86rem}
.pm-quick{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
.pm-quick button{display:flex;flex-direction:column;align-items:flex-start;gap:10px;min-height:104px;text-align:left;padding:15px;border:1px solid #2c2619;border-radius:18px;background:linear-gradient(155deg,#1b1711,#12100c);color:#f3ecdd;font:inherit;cursor:pointer}
.pm-quick button:hover,.pm-dash-model:hover{border-color:#6b5830;transform:translateY(-1px)}
.pm-quick .ic{width:40px;height:40px;display:grid;place-items:center;border-radius:13px;background:rgba(201,164,92,.14);border:1px solid rgba(201,164,92,.28)}
.pm-quick .ic .pm-ic{width:21px;height:21px}
.pm-quick b{font-size:.92rem}.pm-quick small{color:#a89e8a;line-height:1.35}
#pmDashPopuler{grid-template-columns:repeat(4,1fr)}
.pm-dash-model{margin:0!important;padding:16px!important;background:linear-gradient(160deg,#1c1710,#12100c)!important;border-color:#332a1a!important}
.pm-dash-model .pm-ikon-brand{width:38px;height:38px;border-radius:11px;margin:0 0 12px}
.pm-dash-model b{display:block;line-height:1.35;min-height:2.7em}
.pm-model-meta{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:10px}
.pm-model-jenis{border:1px solid rgba(201,164,92,.35);color:#e6c887;border-radius:999px;padding:3px 8px;font-size:.68rem;font-weight:800;text-transform:capitalize}
.pm-model-harga{font-weight:900;color:#f3ecdd}.pm-model-harga small{color:#a89e8a;font-weight:600}
.pm-dash-model .pm-btn2{width:100%;margin-top:13px;padding:9px 14px}
.pm-promo{position:relative;overflow:hidden;border:1px solid #6b5830;border-radius:24px;padding:22px;margin-top:28px;background:radial-gradient(460px 200px at 100% 0,rgba(230,200,135,.30),transparent 60%),linear-gradient(135deg,#2a2112,#16130e 62%)}
.pm-promo h4{margin:0 0 6px;font-size:1.35rem}.pm-promo p{color:#cbbfa8;line-height:1.6;margin:0}
.pm-paket{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:16px}
.pm-paket button{text-align:left;border:1px solid #453722;border-radius:18px;background:rgba(12,10,8,.58);color:#f3ecdd;padding:15px;font:inherit;cursor:pointer}
.pm-paket button.populer{border-color:#c9a45c;background:rgba(201,164,92,.14)}
.pm-paket small{display:block;color:#e6c887;font-weight:900;letter-spacing:.1em;text-transform:uppercase}
.pm-paket b{display:block;font-family:Fraunces,Georgia,serif;font-size:1.35rem;margin:7px 0 3px}
.pm-paket span{color:#a89e8a;font-size:.84rem;line-height:1.45}
.pm-dash-bawah{display:grid;gap:16px;grid-template-columns:1.15fr .85fr;margin-top:28px}
.pm-dash-karya-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
.pm-dash-karya{overflow:hidden;border:1px solid #2c2619;border-radius:18px;background:#16130e;color:#f3ecdd;text-decoration:none}
.pm-dash-karya img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;background:#201b13}
.pm-dash-karya video{width:100%;aspect-ratio:4/5;object-fit:contain;display:block;background:#000}
.pm-dash-karya div{padding:11px 12px}.pm-dash-karya b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.pm-dash-karya small{color:#a89e8a}
.pm-dash-empty{border:1px dashed #453722;border-radius:20px;padding:24px 20px;background:#12100c;color:#a89e8a;line-height:1.6}
.pm-dash-aktivitas{border:1px solid #2c2619;border-radius:20px;background:#14110c;padding:6px 16px}
.pm-dash-aktivitas .pm-baris:last-child{border-bottom:0}
@media(max-width:760px){
 .pm-dash-hero{padding:19px;border-radius:21px}
 .pm-dash-stats{grid-template-columns:1fr 1fr!important}
 .pm-quick{grid-template-columns:repeat(4,1fr);gap:8px}
 .pm-quick button{min-height:92px;padding:12px 9px;align-items:center;text-align:center;gap:8px}
 .pm-quick small{display:none}.pm-quick b{font-size:.76rem;line-height:1.25}
 #pmDashPopuler{grid-template-columns:1fr 1fr}
 .pm-paket{grid-template-columns:1fr 1fr 1fr;gap:8px}.pm-paket button{padding:12px 10px}.pm-paket b{font-size:1.05rem}.pm-paket span{font-size:.74rem}
 .pm-dash-bawah{grid-template-columns:1fr}
}
@media(max-width:430px){.pm-paket{grid-template-columns:1fr}.pm-paket button{display:flex;align-items:center;justify-content:space-between;gap:12px}.pm-paket b{margin:3px 0}}

/* ===== Studio Kreasi PIN MEDIA ===== */
[data-panel="studio"],[data-panel="riwayat"],[data-panel="aset"],[data-panel="harga"]{max-width:1120px;margin:0 auto}
.pm-studio-tabs,.pm-filter-tabs{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}
.pm-studio-tabs button,.pm-filter-tabs button{border:1px solid #2c2619;background:#16130e;color:#a89e8a;border-radius:999px;padding:10px 18px;font:inherit;font-weight:800;cursor:pointer}
.pm-studio-tabs button.aktif,.pm-filter-tabs button.aktif{background:#c9a45c;color:#221a08;border-color:#c9a45c}
.pm-studio-layout{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(300px,.75fr);gap:16px;align-items:start}
.pm-studio-card{border:1px solid #2c2619;border-radius:22px;background:linear-gradient(160deg,#1a1610,#12100c);padding:18px;margin-bottom:14px}
.pm-studio-card h4{margin:0 0 12px}
.pm-model-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:10px;max-height:430px;overflow-y:auto;padding-right:4px}
.pm-model-grid .pm-model{min-height:118px}
.pm-model-grid .pm-model small{color:#a89e8a;line-height:1.4}
.pm-chip-row{display:flex;gap:8px;flex-wrap:wrap}
.pm-chip{border:1px solid #2c2619;background:#16130e;color:#f3ecdd;border-radius:999px;padding:8px 14px;font:inherit;font-weight:700;cursor:pointer}
.pm-chip.aktif{background:#c9a45c;color:#221a08;border-color:#c9a45c}
.pm-opsi-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.pm-opsi label{display:block;color:#a89e8a;font-size:.78rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;margin-bottom:7px}
.pm-upload{border:1.5px dashed #453722;border-radius:18px;padding:16px;background:#12100c;text-align:center;color:#a89e8a}
.pm-upload.dragover{border-color:#c9a45c;background:rgba(201,164,92,.10);color:#f3ecdd}
.pm-upload input{display:none}
.pm-upload-list{display:grid;gap:8px;margin-top:10px;text-align:left}
.pm-upload-item{display:flex;align-items:center;gap:10px;border:1px solid #2c2619;border-radius:14px;padding:9px 11px;background:#16130e;color:#f3ecdd}
.pm-upload-item img,.pm-upload-item video{width:46px;height:46px;object-fit:cover;border-radius:10px;background:#201b13}
.pm-upload-item button{margin-left:auto;border:0;background:transparent;color:#e6c887;font:inherit;font-weight:800;cursor:pointer}
.pm-estimasi{border:1px solid #453722;border-radius:18px;padding:16px;background:radial-gradient(300px 130px at 100% 0,rgba(230,200,135,.22),transparent 65%),#17130d}
.pm-estimasi b{font-family:Fraunces,Georgia,serif;font-size:1.55rem}
.pm-hasil-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;width:100%}
.pm-toolbar{display:grid;grid-template-columns:1fr auto auto auto;gap:10px;margin:14px 0}
.pm-toolbar .pm-input{width:auto}
.pm-order-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px}
.pm-order-card{border:1px solid #2c2619;border-radius:20px;overflow:hidden;background:#16130e}
.pm-order-card img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;background:#201b13}
.pm-order-card video{width:100%;aspect-ratio:4/5;object-fit:contain;display:block;background:#000}
.pm-order-body{padding:14px}.pm-order-body p{color:#a89e8a;line-height:1.5}
.pm-verified{display:inline-flex;align-items:center;gap:2px;color:#14100c;background:linear-gradient(135deg,#f0d48a,#c9a45c);border-radius:999px;padding:1px 7px;font-size:.66rem;font-weight:900;vertical-align:middle}
.pm-bahan-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:8px;margin:8px 0}
.pm-bahan-grid figure{margin:0}.pm-bahan-grid img{width:100%;height:110px;object-fit:cover;border-radius:10px;background:#000}.pm-bahan-grid .pm-video-wrap{height:150px;aspect-ratio:auto;border-radius:10px}
.pm-bahan-grid figcaption{font-size:.72rem;color:#a89e8a}
.pm-status{display:inline-block;border:1px solid rgba(201,164,92,.4);color:#e6c887;border-radius:999px;padding:2px 9px;font-size:.72rem;font-weight:800;text-transform:capitalize}
.pm-katalog-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.pm-katalog-card{border:1px solid #2c2619;border-radius:20px;padding:17px;background:linear-gradient(160deg,#1b1711,#12100c)}
.pm-katalog-card p{color:#a89e8a;line-height:1.55}
@media(max-width:900px){.pm-studio-layout{grid-template-columns:1fr}.pm-toolbar{grid-template-columns:1fr 1fr}.pm-toolbar input[type="search"]{grid-column:1/-1}}
@media(max-width:520px){.pm-model-grid{grid-template-columns:1fr 1fr}.pm-opsi-grid{grid-template-columns:1fr 1fr}.pm-toolbar{grid-template-columns:1fr}.pm-order-grid{grid-template-columns:1fr 1fr}.pm-katalog-grid{grid-template-columns:1fr}}
.pm-social-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.pm-social-card{border:1px solid #453722;border-radius:18px;background:#16130e;overflow:hidden}
.pm-social-card>img{width:100%;aspect-ratio:4/3;object-fit:cover;background:#201b13;display:block}
.pm-social-card>video{width:100%;aspect-ratio:4/5;object-fit:contain;background:#000;display:block}
.pm-social-audio{aspect-ratio:4/3;display:grid;place-items:center;background:radial-gradient(circle at 50% 35%,#453722,#16130e 68%);padding:18px}
.pm-social-body{padding:14px}.pm-social-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.pm-galeri-toolbar{grid-template-columns:minmax(190px,1.5fr) repeat(4,minmax(118px,.7fr)) auto auto;align-items:stretch}
.pm-galeri-toolbar .pm-dd,.pm-galeri-toolbar .pm-input{width:100%;min-width:0}
.pm-galeri-ikuti{display:inline-flex;align-items:center;justify-content:center;gap:7px;white-space:nowrap;cursor:pointer}
.pm-video-wrap{position:relative;width:100%;aspect-ratio:4/5;max-height:560px;background:radial-gradient(circle at 50% 35%,#2b2113,#000 72%);overflow:hidden}
.pm-video-wrap.pm-media-potret{aspect-ratio:9/16}.pm-video-wrap.pm-media-lanskap{aspect-ratio:16/9;max-height:420px}.pm-video-wrap.pm-media-persegi{aspect-ratio:1/1;max-height:520px}
.pm-video-wrap>video{width:100%;height:100%;object-fit:contain;background:#000;display:block}
.pm-video-play{position:absolute;inset:0;width:100%;border:0;background:linear-gradient(180deg,rgba(0,0,0,.08),rgba(0,0,0,.38));color:#f4eee1;display:grid;place-items:center;cursor:pointer;font:inherit;font-weight:800}
.pm-video-play span{display:inline-flex;align-items:center;gap:8px;background:rgba(16,14,11,.78);border:1px solid rgba(218,185,111,.65);border-radius:999px;padding:9px 14px;backdrop-filter:blur(5px)}
.pm-video-play[hidden]{display:none}
.pm-formula-detail{border:1px solid #453722;border-radius:14px;background:#12100d;margin:10px 0;overflow:hidden}
.pm-formula-detail>summary{cursor:pointer;padding:11px 12px;font-weight:800;color:#eed49c;list-style:none}
.pm-formula-detail>summary::-webkit-details-marker{display:none}
.pm-formula-detail>summary::after{content:"Buka";float:right;font-size:.75rem;color:#c6b99f}
.pm-formula-detail[open]>summary::after{content:"Tutup"}
.pm-formula-isi{padding:0 12px 12px}.pm-formula-meta{display:flex;flex-wrap:wrap;gap:6px;margin:2px 0 10px}
.pm-formula-meta span{border:1px solid rgba(201,164,92,.35);border-radius:999px;padding:3px 8px;font-size:.72rem;color:#e6c887}
.pm-kreator-profil{border:1px solid #453722;border-radius:20px;overflow:hidden;background:#16130e;margin-bottom:14px}
.pm-kreator-cover{height:150px;background:linear-gradient(135deg,#2b2113,#100e0b 65%);position:relative;overflow:hidden}
.pm-kreator-cover img{width:100%;height:100%;object-fit:cover;display:block}
.pm-kreator-cover::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent,rgba(16,14,11,.82))}
.pm-kreator-head{padding:0 16px 16px;margin-top:-42px;position:relative;z-index:2}
.pm-kreator-avatar{width:84px;height:84px;border-radius:50%;border:3px solid #dab96f;background:linear-gradient(135deg,#dab96f,#6b5322);color:#211806;display:grid;place-items:center;font-size:1.7rem;font-weight:900;overflow:hidden}
.pm-kreator-avatar img{width:100%;height:100%;object-fit:cover}
.pm-kreator-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:12px 0}
.pm-kreator-stats div{border:1px solid #332a1a;border-radius:12px;padding:9px;text-align:center;background:#12100d}
.pm-kreator-stats b{display:block;color:#eed49c}.pm-kreator-stats small{color:#a89e8a}
@media(max-width:900px){.pm-galeri-toolbar{grid-template-columns:1fr 1fr}.pm-galeri-toolbar #pmGaleriCari{grid-column:1/-1}}
@media(max-width:520px){.pm-galeri-toolbar{grid-template-columns:1fr 1fr;gap:7px}.pm-galeri-toolbar #pmGaleriCari{grid-column:1/-1}.pm-kreator-cover{height:118px}.pm-kreator-stats{grid-template-columns:repeat(2,1fr)}}
.pm-code{white-space:pre-wrap;word-break:break-word;background:#0c0a08;border:1px solid #453722;border-radius:14px;padding:14px;color:#e6c887;font-size:.84rem;line-height:1.55}
.pm-invoice{border:1px solid #453722;border-radius:16px;padding:14px;margin:10px 0;background:#16130e}
.pm-prof-cover img.pm-cover-user{object-fit:cover}.pm-prof-avatar img{width:100%;height:100%;object-fit:cover;border-radius:50%}

/* ===== Studio Karakter PIN MEDIA ===== */
[data-panel="karakter"]{max-width:780px;margin:0 auto}
[data-panel="karakter"] .pm-kar-hero{padding:16px 18px;margin-bottom:12px}
[data-panel="karakter"] .pm-kar-hero h3{font-size:clamp(1.35rem,4.5vw,1.8rem)!important;margin:0}
.pm-kar-tools{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px;scrollbar-width:none}
.pm-kar-tools::-webkit-scrollbar{display:none}
.pm-kar-tools button{flex:none}
.pm-kar-kat-grid{grid-template-columns:repeat(3,1fr)}
.pm-kar-kat{padding:10px 36px 10px 11px;border-radius:14px}
.pm-kar-kat b{font-size:.92rem}
.pm-kar-ringkasan{flex-wrap:nowrap;overflow-x:auto;padding-bottom:6px;scrollbar-width:none}
.pm-kar-ringkasan::-webkit-scrollbar{display:none}
.pm-kar-ringkasan span{flex:none;white-space:nowrap;font-size:.76rem;padding:5px 10px}
.pm-kar-model{display:flex;overflow-x:auto;padding-bottom:6px;scrollbar-width:none}
.pm-kar-model::-webkit-scrollbar{display:none}
.pm-kar-model button{flex:0 0 168px}
.pm-kar-lipat{border:1px solid #2c2619;border-radius:18px;background:#12100c;margin-bottom:12px;overflow:hidden}
.pm-kar-lipat>summary{cursor:pointer;list-style:none;padding:15px 17px;font-weight:800;color:#f3ecdd;display:flex;align-items:center;gap:10px}
.pm-kar-lipat>summary::-webkit-details-marker{display:none}
.pm-kar-lipat>summary::after{content:"›";margin-left:auto;color:#c9a45c;font-size:1.25rem;transition:transform .2s}
.pm-kar-lipat[open]>summary::after{transform:rotate(90deg)}
.pm-kar-lipat>summary small{display:block;color:#a89e8a;font-weight:600;margin-top:2px}
.pm-kar-lipat-isi{padding:0 17px 17px}
.pm-kar-aksi button{padding:10px}
@media(max-width:520px){.pm-kar-kat-grid{grid-template-columns:1fr 1fr}}
.pm-kar-hero{position:relative;overflow:hidden;border:1px solid #3a2f1c;border-radius:24px;padding:22px;margin-bottom:14px;background:radial-gradient(520px 220px at 88% -30%,rgba(201,164,92,.34),transparent 62%),linear-gradient(145deg,#211a10,#12100c 58%,#0c0a08)}
.pm-kar-hero h3{font-size:clamp(1.65rem,5vw,2.35rem)!important;line-height:1.12;margin:0 0 8px}
.pm-kar-layout{display:grid;grid-template-columns:minmax(0,1fr) minmax(340px,.9fr);gap:16px;align-items:start}
.pm-kar-form{display:grid;gap:10px}
.pm-kar-form label{display:block;color:#a89e8a;font-size:.78rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase}
.pm-kar-form label .pm-input{margin-top:7px;text-transform:none;letter-spacing:0;font-weight:500}
.pm-kar-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.pm-kar-card{border:1px solid #2c2619;border-radius:20px;overflow:hidden;background:#16130e;color:#f3ecdd;text-align:left;padding:0;font:inherit;cursor:pointer}
.pm-kar-card.aktif{border-color:#c9a45c;box-shadow:0 0 0 1px #c9a45c inset}
.pm-kar-card img{width:100%;aspect-ratio:4/5;object-fit:cover;display:block;background:#201b13}
.pm-kar-awal{width:100%;aspect-ratio:4/5;display:grid;place-items:center;background:radial-gradient(circle at 50% 35%,#453722,#16130e 68%);font-family:Fraunces,Georgia,serif;font-size:3rem;color:#e6c887}
.pm-kar-card div{padding:12px}.pm-kar-card small{color:#a89e8a;line-height:1.45}
.pm-kar-detail-head{display:flex;gap:14px;align-items:center}
.pm-kar-detail-head img,.pm-kar-detail-awal{width:84px;height:104px;flex:none;object-fit:cover;border-radius:16px;background:#201b13}
.pm-kar-detail-awal{display:grid;place-items:center;font-family:Fraunces,Georgia,serif;font-size:2rem;color:#e6c887}
.pm-kar-aksi{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.pm-kar-aksi button{border:1px solid #2c2619;background:#16130e;color:#f3ecdd;border-radius:16px;padding:12px;text-align:left;font:inherit;cursor:pointer}
.pm-kar-aksi button.aktif{border-color:#c9a45c;background:rgba(201,164,92,.14)}
.pm-kar-aksi b{display:block}.pm-kar-aksi small{color:#a89e8a;line-height:1.4}
.pm-kar-model{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.pm-kar-model button{border:1px solid #2c2619;background:#16130e;color:#f3ecdd;border-radius:16px;padding:11px;text-align:left;font:inherit;cursor:pointer}
.pm-kar-model button.aktif{border-color:#c9a45c;background:rgba(201,164,92,.14)}
.pm-kar-model small{color:#a89e8a}
.pm-kar-aset{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:12px}
.pm-kar-aset article{border:1px solid #2c2619;border-radius:18px;overflow:hidden;background:#16130e}
.pm-kar-aset img{width:100%;aspect-ratio:4/5;object-fit:cover;display:block;background:#201b13}
.pm-kar-aset .isi{padding:11px}.pm-kar-aset small{color:#a89e8a;line-height:1.45}
.pm-kar-aset .pm-row{gap:6px;margin:10px 0 0}.pm-kar-aset .pm-btn2{padding:7px 10px;font-size:.8rem}
@media(max-width:900px){.pm-kar-layout{grid-template-columns:1fr}}
@media(max-width:520px){.pm-kar-aksi,.pm-kar-model{grid-template-columns:1fr 1fr}.pm-kar-grid,.pm-kar-aset{grid-template-columns:1fr 1fr}}
/* Pembuat Karakter berkategori: popup, gembok anti-acak, ringkasan */
.pm-kar-tools{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}
.pm-kar-tools button{border:1px solid #453722;background:#16130e;color:#f3ecdd;border-radius:999px;padding:10px 15px;font:inherit;font-weight:800;cursor:pointer}
.pm-kar-tools button.aktif{background:linear-gradient(160deg,#e6c887,#c9a45c);color:#221a08;border-color:#c9a45c}
.pm-kar-kat-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:9px}
.pm-kar-kat{position:relative;border:1px solid #2c2619;background:#16130e;color:#f3ecdd;border-radius:16px;padding:12px 40px 12px 13px;text-align:left;font:inherit;cursor:pointer;min-width:0}
.pm-kar-kat:hover{border-color:#6b5830}
.pm-kar-kat.terkunci{border-color:#c9a45c;background:rgba(201,164,92,.12)}
.pm-kar-kat small{display:block;color:#a89e8a;font-size:.68rem;font-weight:900;letter-spacing:.09em;text-transform:uppercase;margin-bottom:4px}
.pm-kar-kat b{display:block;line-height:1.4;overflow-wrap:anywhere}
.pm-kar-gembok{position:absolute;top:8px;right:8px;width:28px;height:28px;border-radius:50%;border:1px solid #453722;background:#0c0a08;color:#a89e8a;font:inherit;cursor:pointer;display:grid;place-items:center;padding:0}
.pm-kar-gembok.aktif{background:#c9a45c;color:#221a08;border-color:#c9a45c}
.pm-kar-gembok svg{width:15px;height:15px}
.pm-kar-ringkasan{display:flex;flex-wrap:wrap;gap:7px;margin-top:12px}
.pm-kar-ringkasan span{border:1px solid #453722;border-radius:999px;padding:6px 11px;font-size:.8rem;color:#e6c887;background:#14110c}
.pm-kar-ringkasan span b{color:#a89e8a;font-weight:700}
.pm-kar-rasio{display:flex;gap:7px;flex-wrap:wrap}
.pm-kar-rasio button{border:1px solid #453722;background:#16130e;color:#f3ecdd;border-radius:999px;padding:8px 14px;font:inherit;font-weight:800;cursor:pointer}
.pm-kar-rasio button.aktif{background:#c9a45c;color:#221a08;border-color:#c9a45c}
.pm-kar-popup-opsi{display:grid;gap:8px;overflow-y:auto;padding:2px;overscroll-behavior:contain}
.pm-kar-popup-opsi button{width:100%;display:flex;align-items:center;gap:11px;text-align:left;border:1px solid #2c2619;border-radius:15px;padding:12px 14px;background:#16130e;color:#f3ecdd;font:inherit;cursor:pointer;box-sizing:border-box}
.pm-kar-popup-opsi button.pilih{border-color:#c9a45c;background:rgba(201,164,92,.13)}
.pm-kar-popup-opsi .pm-row-cek{margin-left:auto;flex:none;width:24px;height:24px;display:grid;place-items:center;border-radius:50%;border:1px solid #453722;color:transparent;font-weight:900}
.pm-kar-popup-opsi button.pilih .pm-row-cek{background:#c9a45c;color:#221a08;border-color:#c9a45c}
@media(max-width:520px){.pm-kar-kat-grid{grid-template-columns:1fr 1fr}.pm-kar-tools button{padding:9px 12px;font-size:.86rem}}


/* ===== Studio Kreasi ala video studio: satu kolom, popup model ===== */
[data-panel="studio"]{max-width:780px;margin:0 auto}
.pm-studio-head{display:flex;align-items:flex-end;justify-content:space-between;gap:14px;margin-bottom:14px}
.pm-studio-head h3{font-size:clamp(1.7rem,5vw,2.3rem)!important;margin:0}
.pm-studio-head p{margin:5px 0 0;color:#a89e8a;line-height:1.55}
.pm-studio-saldo{flex:none;border:1px solid #453722;background:linear-gradient(160deg,#211a10,#14110c);border-radius:999px;padding:9px 15px;font-weight:800;color:#e6c887;white-space:nowrap}
.pm-studio-tabs{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;background:#14110c;border:1px solid #2c2619;border-radius:999px;padding:6px;margin:0 0 14px}
.pm-studio-tabs button{display:flex;flex-direction:column;align-items:center;gap:1px;border:0;background:transparent;color:#a89e8a;border-radius:999px;padding:9px 4px;font:inherit;font-weight:800;cursor:pointer}
.pm-studio-tabs button small{font-size:.68rem;font-weight:700;opacity:.85}
.pm-studio-tabs button.aktif{background:linear-gradient(160deg,#e6c887,#c9a45c);color:#221a08;box-shadow:0 8px 22px rgba(201,164,92,.25)}
.pm-model-picker{width:100%;display:flex;align-items:center;gap:13px;text-align:left;border:1px solid #453722;border-radius:20px;padding:15px 16px;background:linear-gradient(160deg,#1e1911,#12100c);color:#f3ecdd;font:inherit;cursor:pointer;box-sizing:border-box}
.pm-model-picker:hover{border-color:#c9a45c}
.pm-model-picker .pm-ikon-brand{width:44px;height:44px;border-radius:13px;margin:0}
.pm-model-picker b{display:block;font-size:1.05rem;line-height:1.3}
.pm-model-picker small{color:#a89e8a;line-height:1.45}
.pm-model-picker .pm-picker-kanan{margin-left:auto;text-align:right;flex:none}
.pm-model-picker .pm-picker-harga{display:block;color:#e6c887;font-weight:900}
.pm-model-picker .pm-picker-ubah{color:#a89e8a;font-size:.78rem;font-weight:800}
.pm-tier-badge{display:inline-block;border:1px solid rgba(201,164,92,.45);color:#e6c887;border-radius:999px;padding:2px 9px;font-size:.66rem;font-weight:900;letter-spacing:.08em;text-transform:uppercase;vertical-align:2px;margin-left:7px}
.pm-slot-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.pm-slot{position:relative;aspect-ratio:1/1;border:1.5px dashed #453722;border-radius:18px;background:#12100c;color:#a89e8a;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;text-align:center;padding:10px;cursor:pointer;overflow:hidden;box-sizing:border-box}
.pm-slot:hover{border-color:#c9a45c;color:#f3ecdd}
.pm-slot .pm-ic{width:26px;height:26px}
.pm-slot b{color:#f3ecdd;font-size:.86rem}
.pm-slot small{line-height:1.35;font-size:.72rem}
.pm-slot.terisi{border-style:solid;padding:0;cursor:default}
.pm-slot.terisi img,.pm-slot.terisi video{width:100%;height:100%;object-fit:cover;display:block}
.pm-slot .pm-slot-nama{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(transparent,rgba(5,4,3,.88));color:#f3ecdd;font-size:.72rem;font-weight:700;padding:20px 9px 8px;text-align:left;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pm-slot .pm-slot-hapus{position:absolute;top:8px;right:8px;width:30px;height:30px;border:0;border-radius:50%;background:rgba(12,10,8,.82);color:#e6c887;font:inherit;font-weight:900;cursor:pointer}
.pm-slot.nonaktif{opacity:.42;cursor:not-allowed}
.pm-slot.dragover{border-color:#e6c887;background:rgba(201,164,92,.13);color:#f3ecdd}
.pm-media-slot{display:grid;grid-template-columns:1fr;gap:10px;margin-top:10px}
.pm-media-slot .pm-slot{aspect-ratio:auto;min-height:104px}
.pm-telegram-row{display:flex;align-items:center;gap:14px;border:1px solid #2c2619;border-radius:18px;padding:15px 16px;background:#14110c;margin-top:14px}
.pm-telegram-row b{display:block}
.pm-telegram-row small{color:#a89e8a;line-height:1.5}
.pm-switch{margin-left:auto;flex:none;position:relative;width:56px;height:32px}
.pm-switch input{position:absolute;opacity:0;width:100%;height:100%;margin:0;cursor:pointer;z-index:2}
.pm-switch i{position:absolute;inset:0;border-radius:999px;background:#2c2619;border:1px solid #453722;transition:.22s}
.pm-switch i::after{content:"";position:absolute;top:3px;left:3px;width:24px;height:24px;border-radius:50%;background:#a89e8a;transition:.22s}
.pm-switch input:checked+i{background:linear-gradient(160deg,#e6c887,#c9a45c);border-color:#c9a45c}
.pm-switch input:checked+i::after{transform:translateX(24px);background:#221a08}
.pm-switch input:disabled{cursor:not-allowed}
.pm-switch input:disabled+i{opacity:.45}
.pm-generate-bar{position:static;border:1px solid #453722;border-radius:22px;padding:16px;background:radial-gradient(300px 130px at 100% 0,rgba(230,200,135,.18),transparent 65%),#17130d;box-shadow:0 14px 34px rgba(0,0,0,.35);margin:14px 0}
.pm-model-popup{position:fixed;inset:0;z-index:120;display:none;align-items:flex-end;justify-content:center;background:rgba(5,4,3,.68);backdrop-filter:blur(5px)}
.pm-model-popup.buka{display:flex}
.pm-model-sheet{width:min(680px,100%);max-height:88dvh;display:flex;flex-direction:column;background:linear-gradient(170deg,#1d1810,#100e0a);border:1px solid #453722;border-radius:26px 26px 0 0;padding:20px 18px calc(18px + env(safe-area-inset-bottom));box-sizing:border-box;box-shadow:0 -24px 70px rgba(0,0,0,.6)}
.pm-model-sheet-head{display:flex;align-items:flex-start;gap:12px}
.pm-model-sheet-head h4{margin:0;font-size:1.3rem}
.pm-model-sheet-head p{margin:4px 0 0;color:#a89e8a;line-height:1.5}
.pm-popup-tutup{margin-left:auto;flex:none;width:38px;height:38px;border-radius:50%;border:1px solid #453722;background:#16130e;color:#e6c887;font:inherit;font-size:1.1rem;font-weight:900;cursor:pointer}
.pm-tier-tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;background:#100e0a;border:1px solid #2c2619;border-radius:999px;padding:6px;margin:16px 0 12px}
.pm-tier-tabs button{border:0;background:transparent;color:#a89e8a;border-radius:999px;padding:11px 8px;font:inherit;font-weight:900;cursor:pointer}
.pm-tier-tabs button small{display:block;font-size:.7rem;font-weight:700;margin-top:1px}
.pm-tier-tabs button.aktif{background:linear-gradient(160deg,#e6c887,#c9a45c);color:#221a08}
.pm-model-list{overflow-y:auto;display:grid;gap:9px;padding:2px 2px 6px;overscroll-behavior:contain}
.pm-model-row{width:100%;display:flex;align-items:center;gap:13px;text-align:left;border:1px solid #2c2619;border-radius:18px;padding:13px 14px;background:#16130e;color:#f3ecdd;font:inherit;cursor:pointer;box-sizing:border-box}
.pm-model-row:hover{border-color:#6b5830}
.pm-model-row.pilih{border-color:#c9a45c;background:rgba(201,164,92,.13);box-shadow:inset 0 0 0 1px #c9a45c}
.pm-model-row .pm-ikon-brand{width:42px;height:42px;border-radius:12px;margin:0;flex:none}
.pm-model-row b{display:block;line-height:1.35}
.pm-model-row small{color:#a89e8a;line-height:1.45}
.pm-model-row .pm-row-harga{margin-left:auto;text-align:right;flex:none;color:#e6c887;font-weight:900;white-space:nowrap}
.pm-model-row .pm-row-harga small{display:block;color:#a89e8a;font-weight:600}
.pm-model-row .pm-row-cek{flex:none;width:26px;height:26px;display:grid;place-items:center;border-radius:50%;border:1px solid #453722;color:transparent;font-weight:900}
.pm-model-row.pilih .pm-row-cek{background:#c9a45c;color:#221a08;border-color:#c9a45c}
@media(min-width:761px){.pm-model-popup{align-items:center;padding:24px}.pm-model-sheet{border-radius:26px;max-height:86dvh}}
@media(max-width:760px){.pm-studio-head{align-items:flex-start}.pm-studio-saldo{padding:8px 11px;font-size:.82rem}.pm-slot-grid{gap:8px}.pm-slot{border-radius:15px;padding:7px}.pm-slot b{font-size:.78rem}}

/* ===== Audit bug tampilan HP + desktop =====
   Studio hanya tampil sebagai aplikasi layar penuh, tidak ikut
   menempel di bawah landing. Semua panel berada di .pm-main yang
   sama: satu area scroll, tidak bergeser/kepotong ke kanan. */
html,body{overflow-x:clip}
#studio-web{display:none}
body.pm-app #studio-web{display:flex}
.pm-wrap,.pm-wrap *,.pm-wrap *::before,.pm-wrap *::after{box-sizing:border-box}
.pm-wrap img,.pm-wrap video{max-width:100%}
.pm-layout{min-width:0}
.pm-side{box-sizing:border-box}
.pm-main{flex:1 1 auto;min-width:0;width:auto}
[data-panel],[data-admin-panel]{width:100%;max-width:1040px;margin-inline:auto;min-width:0}
[data-panel="studio"]{max-width:780px}
[data-panel="topup"]{max-width:920px}
.pm-grid>*,.pm-quick>*,.pm-paket>*,.pm-katalog-grid>*,.pm-social-grid>*,
.pm-order-grid>*,.pm-kar-grid>*,.pm-kar-aset>*,.pm-toolbar>*{min-width:0}
.pm-toolbar .pm-input{width:100%;min-width:0}
.pm-top{gap:10px}
.pm-page-title{flex:1 1 auto;min-width:0;overflow:hidden;text-overflow:ellipsis}
.pm-logo,.pm-guest-masuk,.pm-mode,.pm-credit-pill,.pm-top-avatar{flex:none}
.pm-wrap.pm-login-buka .pm-guest-masuk,.pm-wrap.pm-login-buka .pm-app-burger{display:none!important}
.pm-auth .pm-input{max-width:100%}
#pmPesan{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:140;
 width:max-content;max-width:min(560px,calc(100vw - 32px));padding:12px 18px!important;
 border:1px solid #453722;border-radius:16px;background:rgba(20,17,12,.96);color:#f3ecdd;
 box-shadow:0 18px 50px rgba(0,0,0,.55);text-align:center;pointer-events:none}
#pmPesan:empty{display:none}
.pm-bottom button{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;line-height:1.25}
.pm-bottom span{line-height:1}
.pm-model-picker>span,.pm-model-row>span,.pm-prof-row>span{min-width:0}
.pm-model-row b,.pm-model-row small,.pm-model-picker b,.pm-model-picker small{overflow-wrap:anywhere}
.pm-model-sheet{min-height:0}
.pm-model-sheet-head,.pm-tier-tabs,.pm-model-sheet>.pm-input{flex:none}
.pm-model-list{flex:1 1 auto;min-height:0}
.pm-studio-tabs button,.pm-slot{min-width:0}
#pmGen{min-width:min(210px,100%)!important}
.pm-prof-tabs{scrollbar-width:none}.pm-prof-tabs::-webkit-scrollbar{display:none}
.pm-upgrade{flex:none;white-space:nowrap}
.pm-invoice,.pm-code{overflow-wrap:anywhere}
.pm-code{overflow-x:auto}
#pmTopupBtns button,#pmTopupQrisBtns button{flex:1 1 118px}
.pm-invoice{margin:10px 0}
.pm-invoice-qr{display:flex;gap:16px;align-items:flex-start;flex-wrap:wrap;margin-top:10px}
.pm-invoice-qr img{width:min(280px,80vw);height:auto;background:#fff;border-radius:14px;padding:8px}
.pm-invoice-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
.pm-buyer-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0}
@media(max-width:640px){.pm-buyer-grid{grid-template-columns:1fr}}
@media(max-width:1180px){.pm-kar-layout{grid-template-columns:minmax(0,1fr)}}
@media(max-width:760px){
 .pm-top{padding:10px 12px;gap:8px}
 .pm-logo{display:none}
 .pm-guest-masuk{padding:8px 12px;font-size:.84rem}
 .pm-mode button{padding:7px 10px}
 #pmPesan{bottom:calc(92px + env(safe-area-inset-bottom))}
 .pm-side{visibility:hidden;transition:transform .28s cubic-bezier(.32,.72,.24,1),visibility 0s linear .28s}
 .pm-side.buka{visibility:visible;transition:transform .28s cubic-bezier(.32,.72,.24,1)}
 .pm-side-scrim{visibility:hidden;transition:opacity .25s,visibility 0s linear .25s}
 .pm-side-scrim.buka{visibility:visible;transition:opacity .25s}
 .pm-profil{display:flex}
 .pm-prof-cover b,.pm-prof-cover span{padding-inline:14px;box-sizing:border-box}
 [data-panel="topup"] .pm-paket{grid-template-columns:1fr}
 [data-panel="topup"] .pm-paket button{display:flex;align-items:center;justify-content:space-between;gap:12px}
 .pm-studio-head{flex-wrap:wrap}
}
@media(max-width:430px){
 .pm-main{padding-inline:12px}
 .pm-card,.pm-studio-card{padding:16px 14px}
 .pm-quick b{font-size:.72rem}
 .pm-opsi-grid{grid-template-columns:1fr 1fr;gap:9px}
 .pm-prof-stats{gap:6px}.pm-prof-stats div{padding:12px 2px}
 .pm-prof-stats small{font-size:.56rem;letter-spacing:.07em}
 .pm-model-row{gap:10px;padding:12px}
 .pm-model-row .pm-ikon-brand{width:36px;height:36px}
 .pm-model-row .pm-row-cek{display:none}
 .pm-generate-bar{padding:14px}
}
@media(max-width:360px){
 .pm-grid{grid-template-columns:1fr}
 .pm-dash-stats{grid-template-columns:1fr 1fr!important}
 #pmDashPopuler{grid-template-columns:1fr 1fr}
 .pm-order-grid,.pm-kar-grid,.pm-kar-aset{grid-template-columns:1fr}
 .pm-slot-grid{gap:6px}.pm-slot small{display:none}
 .pm-credit-pill{padding:7px 8px;font-size:.78rem}
}
@media(prefers-reduced-motion:reduce){.pm-side,.pm-side-scrim{transition:none}}

/* ===== Bug video Studio Kreasi HP: bar Estimasi Biaya =====
   Bar TIDAK lengket/melayang lagi. Dulu position:sticky bottom:92px
   membuatnya menutupi prompt, pengaturan, baris Telegram, dan hasil
   yang scroll di bawahnya, teks terlihat tumpang tindih lewat latar
   tembus pandang. Sekarang bar statis dalam aliran halaman: scroll
   melewatinya bersih, tidak ada konten yang tertutup bar. */
.pm-generate-bar{position:static;bottom:auto;z-index:auto}
.pm-generate-bar>div{min-width:0}
.pm-generate-bar>div>*{min-width:0}
#pmBiayaRinci,#pmStatus{overflow-wrap:anywhere}
#pmBiayaRinci:empty,#pmStatus:empty{display:none}
[data-panel="studio"]{padding-bottom:28px}
.pm-main{scroll-padding-bottom:36px}
@media(max-width:760px){
 /* Ruang bawah cukup agar kartu Hasil terakhir tidak tertutup
    menu bawah tetap (bottom bar) + safe area HP. */
 .pm-main{padding-bottom:calc(124px + env(safe-area-inset-bottom));
  scroll-padding-bottom:calc(124px + env(safe-area-inset-bottom))}
 [data-panel="studio"] .pm-studio-card,[data-panel="studio"] .pm-generate-bar{
  scroll-margin-bottom:calc(124px + env(safe-area-inset-bottom))}
 /* Estimasi dan tombol Generate bertumpuk rapi, tidak sempit/overlap. */
 .pm-generate-bar{margin:14px 0;padding:15px}
 #pmGen{flex:1 1 100%!important;min-width:0!important;width:100%}
}

/* ===== Tipografi kecil ringkas ala studio: tidak menyita tempat =====
   Skala padat untuk dashboard, Studio Kreasi, Studio Karakter, menu,
   kartu, tombol, dan popup. Teks isi 13px, label 11px, judul halaman
   ±20px — tetap terbaca, emas senada hitam hangat. Padding kartu dan
   tombol ikut dirapatkan agar font kecil benar-benar menghemat ruang. */
.pm-wrap{font-size:13px;line-height:1.45;letter-spacing:.002em}
.pm-wrap small{font-size:.78rem}
.pm-top{min-height:48px;padding:7px 12px;gap:9px}
.pm-logo{width:32px;height:32px;font-size:11px}
.pm-brand b{font-size:.95rem}.pm-brand small{font-size:.68rem;margin-top:0}
.pm-page-title{font-size:.88rem}
.pm-app-burger{width:34px;height:34px;border-radius:10px}
.pm-app-burger .pm-ic{width:18px;height:18px}
.pm-credit-pill{padding:6px 10px;font-size:.78rem}
.pm-top-avatar{width:32px;height:32px;font-size:.8rem}
.pm-guest-masuk{padding:7px 12px;font-size:.8rem}
.pm-mode{padding:3px}.pm-mode button{padding:6px 12px;font-size:.82rem}
.pm-side{flex-basis:232px;padding:12px 10px;gap:1px}
.pm-side h5{font-size:10px;margin:14px 8px 4px;letter-spacing:.12em}
.pm-menu{gap:9px;padding:7px 10px;border-radius:11px;font-size:.83rem;line-height:1.3}
.pm-menu .pm-ic{width:17px;height:17px}
.pm-badge{font-size:9px;padding:1px 6px}
.pm-saldo-card{padding:12px!important}
.pm-saldo-card p{font-size:.72rem!important}
.pm-saldo-card p:nth-of-type(2){font-size:1.18rem!important}
.pm-saldo-card .pm-btn,.pm-guest-banner .pm-btn{padding:7px 12px!important;font-size:.8rem!important;margin-top:9px!important}
.pm-guest-banner{padding:12px;border-radius:14px}
.pm-guest-banner p{font-size:.8rem;line-height:1.45}
.pm-profil{padding:10px 6px 4px;font-size:.82rem;line-height:1.35;gap:9px}
.pm-avatar{width:32px;height:32px;font-size:.78rem}
#pmProfilEmail{font-size:.7rem!important}
.pm-main{padding:16px 16px 72px}
.pm-main h3{font-size:1.22rem;line-height:1.25;margin-bottom:4px}
.pm-main h4{font-size:.96rem;line-height:1.3}
.pm-sub{line-height:1.5;margin-bottom:12px;font-size:.86rem}
.pm-card{padding:14px;border-radius:16px;margin-bottom:10px}
.pm-grid{gap:8px;margin-bottom:10px}
.pm-model{padding:10px;border-radius:12px;font-size:.86rem;line-height:1.35}
.pm-model .pm-ic{width:19px;height:19px}
.pm-input{padding:9px 11px;border-radius:10px;font-size:.9rem;line-height:1.45}
textarea.pm-input{min-height:0}
.pm-btn{padding:9px 16px;border-radius:12px;font-size:.86rem;line-height:1.3}
.pm-btn2{padding:8px 12px;border-radius:12px;font-size:.84rem;line-height:1.3}
.pm-row{gap:8px;margin:9px 0}
.pm-baris{padding:7px 0;line-height:1.45;font-size:.86rem}
.pm-angka{font-size:1.28rem;line-height:1.2}
.pm-ikon-brand{width:24px;height:24px;border-radius:7px;margin-right:6px}
.pm-auth{max-width:400px;padding:20px 18px}
.pm-auth h3{font-size:1.22rem}
.pm-google{padding:10px 16px;border-radius:10px;font-size:.9rem}
.pm-divider{margin:13px 0;font-size:.78rem}
.pm-tabs{gap:6px;margin:10px 0}
#pmOtpKode{font-size:1.05rem!important}
/* Dashboard */
.pm-dash-hero{padding:16px;border-radius:18px;margin-bottom:10px}
.pm-dash-kicker{font-size:.62rem;margin-bottom:4px}
.pm-dash-hero h3{font-size:clamp(1.3rem,3.6vw,1.7rem)!important;line-height:1.18}
.pm-dash-stats{margin-top:10px}
.pm-dash-stats .pm-card{padding:12px}
.pm-dash-stats .pm-angka{font-size:1.22rem;margin-top:3px}
.pm-section-head{margin:20px 0 9px}
.pm-section-head h4{font-size:1rem}
.pm-section-head p{font-size:.78rem;margin-top:2px}
.pm-quick{gap:8px}
.pm-quick button{min-height:80px;padding:11px;gap:7px;border-radius:14px}
.pm-quick .ic{width:32px;height:32px;border-radius:10px}
.pm-quick .ic .pm-ic{width:18px;height:18px}
.pm-quick b{font-size:.82rem;line-height:1.3}
.pm-quick small{font-size:.72rem;line-height:1.35}
.pm-dash-model{padding:12px!important}
.pm-dash-model .pm-ikon-brand{width:30px;height:30px;border-radius:9px;margin-bottom:8px}
.pm-dash-model b{line-height:1.3;min-height:2.6em}
.pm-model-meta{margin-top:7px}
.pm-model-jenis{font-size:.62rem;padding:2px 7px}
.pm-dash-model .pm-btn2{margin-top:9px;padding:7px 10px}
.pm-promo{padding:16px;border-radius:18px;margin-top:20px}
.pm-promo h4{font-size:1.08rem;margin-bottom:4px}
.pm-promo p{font-size:.86rem;line-height:1.5}
.pm-paket{gap:8px;margin-top:12px}
.pm-paket button{padding:11px;border-radius:14px}
.pm-paket small{font-size:.68rem}
.pm-paket b{font-size:1.08rem;margin:4px 0 2px}
.pm-paket span{font-size:.76rem;line-height:1.4}
.pm-dash-bawah{gap:12px;margin-top:20px}
.pm-dash-karya div{padding:9px 10px}
.pm-dash-empty{padding:16px 14px;border-radius:16px;font-size:.86rem;line-height:1.5}
.pm-dash-aktivitas{padding:4px 12px;border-radius:16px}
/* Studio Kreasi */
.pm-studio-head{gap:10px;margin-bottom:10px}
.pm-studio-head h3{font-size:clamp(1.3rem,3.8vw,1.7rem)!important}
.pm-studio-head p{font-size:.84rem;line-height:1.45;margin-top:3px}
.pm-studio-saldo{padding:7px 11px;font-size:.8rem}
.pm-studio-tabs{padding:4px;gap:4px;margin-bottom:10px}
.pm-studio-tabs button{padding:7px 3px;font-size:.84rem;line-height:1.25}
.pm-studio-tabs button small{font-size:.62rem}
.pm-filter-tabs{gap:6px;margin:10px 0}
.pm-filter-tabs button{padding:7px 13px;font-size:.84rem}
.pm-model-picker{gap:10px;padding:11px 12px;border-radius:16px}
.pm-model-picker .pm-ikon-brand{width:34px;height:34px;border-radius:10px}
.pm-model-picker b{font-size:.94rem;line-height:1.3}
.pm-model-picker small{font-size:.76rem;line-height:1.4}
.pm-model-picker .pm-picker-ubah{font-size:.7rem}
.pm-tier-badge{font-size:.6rem;padding:1px 7px;margin-left:5px}
.pm-studio-card{padding:14px;border-radius:18px;margin-bottom:10px}
.pm-studio-card h4{margin-bottom:9px}
.pm-chip{padding:6px 11px;font-size:.82rem}
.pm-opsi-grid{gap:9px}
.pm-opsi label{font-size:.68rem;margin-bottom:5px}
.pm-upload{padding:12px;border-radius:14px;font-size:.84rem}
.pm-upload-item{padding:7px 9px;border-radius:11px;font-size:.84rem}
.pm-upload-item img,.pm-upload-item video{width:36px;height:36px;border-radius:8px}
.pm-slot{gap:5px;padding:8px;border-radius:14px}
.pm-slot .pm-ic{width:20px;height:20px}
.pm-slot b{font-size:.78rem}
.pm-slot small{font-size:.66rem;line-height:1.3}
.pm-slot .pm-slot-nama{font-size:.66rem;padding:16px 7px 6px}
.pm-slot .pm-slot-hapus{width:25px;height:25px}
.pm-media-slot .pm-slot{min-height:82px}
.pm-telegram-row{gap:10px;padding:11px 12px;border-radius:14px;margin-top:10px}
.pm-telegram-row small{font-size:.76rem;line-height:1.4}
.pm-switch{width:46px;height:27px}
.pm-switch i::after{width:19px;height:19px}
.pm-switch input:checked+i::after{transform:translateX(19px)}
.pm-generate-bar{padding:12px;border-radius:18px;margin:10px 0}
.pm-estimasi{padding:12px;border-radius:14px}
.pm-estimasi b,#pmBiaya{font-size:1.22rem!important}
.pm-status{font-size:.66rem;padding:1px 7px}
.pm-toolbar{gap:8px;margin:10px 0}
.pm-order-body{padding:11px}
.pm-order-body p{font-size:.84rem;line-height:1.45}
.pm-katalog-card{padding:13px;border-radius:16px}
.pm-katalog-card p{font-size:.84rem;line-height:1.45}
.pm-social-body{padding:11px}
.pm-social-actions{gap:6px;margin-top:9px}
.pm-code{padding:11px;border-radius:11px;font-size:.76rem;line-height:1.5}
.pm-invoice{padding:11px;border-radius:13px;font-size:.86rem}
/* Popup model + kategori karakter */
.pm-model-sheet{padding:15px 14px calc(14px + env(safe-area-inset-bottom));border-radius:20px 20px 0 0}
.pm-model-sheet-head{gap:9px}
.pm-model-sheet-head h4{font-size:1.02rem}
.pm-model-sheet-head p{font-size:.8rem;line-height:1.4;margin-top:2px}
.pm-popup-tutup{width:31px;height:31px;font-size:.95rem}
.pm-tier-tabs{padding:4px;gap:4px;margin:12px 0 9px}
.pm-tier-tabs button{padding:8px 6px;font-size:.86rem;line-height:1.25}
.pm-tier-tabs button small{font-size:.64rem}
.pm-model-list{gap:7px}
.pm-model-row{gap:10px;padding:10px 11px;border-radius:14px;font-size:.88rem}
.pm-model-row .pm-ikon-brand{width:33px;height:33px;border-radius:9px}
.pm-model-row b{line-height:1.3}
.pm-model-row small{font-size:.74rem;line-height:1.35}
.pm-model-row .pm-row-cek{width:21px;height:21px;font-size:.78rem}
.pm-kar-popup-opsi{gap:6px}
.pm-kar-popup-opsi button{gap:9px;padding:9px 11px;border-radius:12px;font-size:.86rem}
.pm-kar-popup-opsi .pm-row-cek{width:20px;height:20px;font-size:.76rem}
/* Studio Karakter */
[data-panel="karakter"] .pm-kar-hero{padding:13px 14px;margin-bottom:10px;border-radius:18px}
[data-panel="karakter"] .pm-kar-hero h3{font-size:clamp(1.18rem,3.6vw,1.45rem)!important}
.pm-kar-tools{gap:6px;margin-bottom:10px}
.pm-kar-tools button{padding:7px 11px;font-size:.82rem}
.pm-kar-kat-grid{gap:7px}
.pm-kar-kat{padding:8px 32px 8px 10px;border-radius:12px}
.pm-kar-kat small{font-size:.62rem;margin-bottom:2px}
.pm-kar-kat b{font-size:.83rem;line-height:1.32}
.pm-kar-gembok{top:6px;right:6px;width:24px;height:24px}
.pm-kar-gembok svg{width:13px;height:13px}
.pm-kar-ringkasan{gap:5px;margin-top:9px}
.pm-kar-ringkasan span{font-size:.72rem;padding:4px 8px}
.pm-kar-rasio{gap:5px}
.pm-kar-rasio button{padding:6px 11px;font-size:.82rem}
.pm-kar-lipat{border-radius:14px;margin-bottom:9px}
.pm-kar-lipat>summary{padding:11px 13px;font-size:.88rem;gap:8px}
.pm-kar-lipat>summary::after{font-size:1.05rem}
.pm-kar-lipat-isi{padding:0 13px 13px}
.pm-kar-form{gap:8px}
.pm-kar-form label{font-size:.68rem}
.pm-kar-form label .pm-input{margin-top:5px}
.pm-kar-card{border-radius:16px;font-size:.86rem}
.pm-kar-card div{padding:9px}
.pm-kar-card small{font-size:.74rem;line-height:1.4}
.pm-kar-awal{font-size:2.2rem}
.pm-kar-detail-head{gap:11px}
.pm-kar-detail-head img,.pm-kar-detail-awal{width:66px;height:82px;border-radius:12px}
.pm-kar-detail-awal{font-size:1.5rem}
.pm-kar-aksi{gap:7px}
.pm-kar-aksi button{padding:9px;border-radius:13px;font-size:.86rem}
.pm-kar-aksi small{font-size:.74rem;line-height:1.35}
.pm-kar-model{gap:7px}
.pm-kar-model button{flex-basis:146px;padding:9px;border-radius:13px;font-size:.86rem}
.pm-kar-model small{font-size:.74rem}
.pm-kar-aset{gap:9px}
.pm-kar-aset article{border-radius:14px}
.pm-kar-aset .isi{padding:9px}
.pm-kar-aset small{font-size:.74rem;line-height:1.4}
.pm-kar-aset .pm-btn2{padding:6px 8px;font-size:.74rem}
/* Profil */
.pm-prof-cover{height:168px;border-radius:18px}
.pm-prof-cover b{top:24px;font-size:.68rem}
.pm-prof-cover span{top:44px;font-size:1.32rem}
.pm-prof-head{margin-top:-46px;padding-inline:12px}
.pm-prof-avatar{width:92px;height:92px;font-size:2rem;border-width:3px}
.pm-prof-cam{width:26px;height:26px}
.pm-prof-head h3{font-size:1.18rem;margin:10px 0 4px}
.pm-prof-id{padding:4px 10px;font-size:.74rem}
.pm-prof-bio{margin-top:9px;line-height:1.5;font-size:.86rem}
.pm-prof-stats{gap:6px;margin:16px 0 10px}
.pm-prof-stats div{padding:10px 3px;border-radius:13px}
.pm-prof-stats b{font-size:1rem}
.pm-prof-stats small{font-size:.56rem}
.pm-prof-row{gap:10px;padding:12px;border-radius:14px;margin-bottom:9px;font-size:.88rem}
.pm-prof-row .ic{width:34px;height:34px;border-radius:10px}
.pm-prof-row .ic .pm-ic{width:18px;height:18px}
.pm-prof-row small{font-size:.76rem}
.pm-upgrade{padding:5px 11px;font-size:.74rem}
.pm-prof-tabs{gap:18px;margin:18px 0 10px}
.pm-prof-tabs button{padding:8px 2px;font-size:.86rem}
.pm-prof-filter{gap:6px;margin-bottom:12px}
.pm-prof-filter button{padding:6px 12px;font-size:.82rem}
.pm-karya-grid{gap:9px}
.pm-karya{border-radius:14px;font-size:.86rem}
.pm-karya div{padding:9px}
.pm-prof-empty{padding:30px 16px;border-radius:18px}
.pm-prof-empty .ic{width:46px;height:46px;margin-bottom:11px;border-radius:14px}
.pm-segera{padding:26px 14px}
.pm-hasil{padding:14px;border-radius:12px;min-height:72px;font-size:.88rem}
.pm-bottom button{font-size:.62rem;padding:5px 1px}
.pm-bottom .pm-ic{width:19px;height:19px}
#pmPesan{padding:10px 14px!important;border-radius:13px;font-size:.84rem}
@media(min-width:761px){.pm-model-sheet{border-radius:20px}}
@media(max-width:760px){
 .pm-wrap{font-size:12.5px}
 .pm-main{padding:13px 12px calc(104px + env(safe-area-inset-bottom))}
 .pm-top{padding:7px 10px}
 .pm-page-title{font-size:.85rem}
 .pm-credit-pill{padding:6px 8px;font-size:.74rem}
 .pm-guest-masuk{padding:6px 10px;font-size:.76rem}
 .pm-dash-hero{padding:14px;border-radius:16px}
 .pm-quick button{min-height:72px;padding:9px 6px;gap:6px}
 .pm-quick b{font-size:.7rem}
 .pm-paket button{padding:9px 8px}
 .pm-paket b{font-size:.94rem}
 .pm-paket span{font-size:.68rem}
 .pm-studio-saldo{padding:6px 9px;font-size:.76rem}
 .pm-slot{padding:6px;border-radius:12px}
 .pm-slot b{font-size:.72rem}
 .pm-model-sheet{padding:13px 12px calc(12px + env(safe-area-inset-bottom))}
 .pm-prof-cover{height:150px}
 .pm-side{width:min(276px,86vw)}
}
@media(max-width:430px){
 .pm-card,.pm-studio-card{padding:12px}
 .pm-quick b{font-size:.68rem}
 .pm-prof-stats div{padding:9px 2px}
 .pm-model-row{gap:8px;padding:9px}
 .pm-model-row .pm-ikon-brand{width:30px;height:30px}
 .pm-generate-bar{padding:11px}
 .pm-kar-tools button{padding:7px 10px;font-size:.78rem}
}
/* Animasi proses render */
.pm-render-proses{border:1px solid #4a3a20;background:linear-gradient(145deg,#1b150d,#100c07);border-radius:15px;padding:13px;margin-top:10px;overflow:hidden}
.pm-render-atas{display:flex;gap:12px;align-items:center}
.pm-render-atas b{font-size:.9rem}.pm-render-persen{color:#eed49c;font-weight:800;font-size:.82rem;white-space:nowrap}
.pm-render-cincin{position:relative;width:54px;height:54px;flex:0 0 54px;display:grid;place-items:center}
.pm-render-cincin::before{content:"";position:absolute;inset:0;border-radius:50%;border:5px solid #3a3124;border-top-color:#dab96f;animation:pmRenderPutar 1.2s linear infinite}
.pm-render-cincin .pm-render-persen{position:relative;z-index:1;animation:none;transform:none}
@keyframes pmRenderPutar{to{transform:rotate(360deg)}}
.pm-render-track{height:10px;background:#2a2114;border-radius:99px;overflow:hidden;margin:10px 0 11px;position:relative}
.pm-render-fill{height:100%;border-radius:99px;background:linear-gradient(90deg,#8a6d35,#dab96f,#f2dfae);transition:width .7s ease;position:relative}
.pm-render-fill::after{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 20%,rgba(255,255,255,.45) 50%,transparent 80%);animation:pmRenderKilau 1.6s linear infinite}
.pm-render-fill.tak-tentu{width:38%!important;animation:pmRenderJalan 1.5s ease-in-out infinite alternate}
@keyframes pmRenderKilau{from{transform:translateX(-100%)}to{transform:translateX(100%)}}
@keyframes pmRenderJalan{from{transform:translateX(-15%)}to{transform:translateX(175%)}}
.pm-render-tahap{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;text-align:center}
.pm-render-tahap span{font-size:.68rem;color:#8f8268;line-height:1.3}
.pm-render-tahap i{display:block;width:9px;height:9px;border-radius:50%;background:#3a2f1d;margin:0 auto 4px}
.pm-render-tahap span.aktif{color:#eed49c;font-weight:800}.pm-render-tahap span.aktif i{background:#dab96f;box-shadow:0 0 0 4px rgba(218,185,111,.16);animation:pmRenderDenyut 1.2s ease-in-out infinite}
.pm-render-tahap span.selesai{color:#c6b99f}.pm-render-tahap span.selesai i{background:#a98a4e}
@keyframes pmRenderDenyut{50%{transform:scale(1.35)}}
.pm-render-meta{color:#b7a888;font-size:.76rem;line-height:1.55;margin:9px 0 0;overflow-wrap:anywhere}
@media(max-width:430px){.pm-render-proses{padding:11px}.pm-render-tahap span{font-size:.62rem}}
@media(prefers-reduced-motion:reduce){.pm-render-fill,.pm-render-fill::after,.pm-render-tahap span.aktif i,.pm-render-cincin::before{animation:none!important;transition:none!important}.pm-render-fill.tak-tentu{transform:none;width:100%!important;opacity:.45}}
/* Animasi upload video */
.pm-upload-video{display:flex;align-items:center;gap:13px;border:1px solid #4a3a20;background:linear-gradient(145deg,#1b150d,#100c07);border-radius:16px;padding:12px 13px;margin-top:10px;overflow:hidden}
.pm-upload-video[hidden]{display:none}
.pm-upload-video-cincin{position:relative;width:64px;height:64px;flex:0 0 64px;display:grid;place-items:center}
.pm-upload-video-cincin::before{content:"";position:absolute;inset:0;border-radius:50%;border:5px solid #3a3124;border-top-color:#dab96f;border-right-color:#eed49c;animation:pmUploadVideoPutar 1.15s linear infinite}
.pm-upload-video-ikon{position:absolute;top:9px;width:25px;height:25px;color:#eed49c;animation:pmUploadVideoNaik 1.5s ease-in-out infinite}
.pm-upload-video-ikon svg{width:100%;height:100%;display:block}
.pm-upload-video-persen{position:absolute;bottom:10px;color:#eed49c;font-weight:900;font-size:.78rem;line-height:1;animation:none;transform:none}
.pm-upload-video-centang{position:absolute;inset:0;display:none;place-items:center;color:#eed49c;font-size:2rem;font-weight:900}
.pm-upload-video.selesai .pm-upload-video-cincin::before{animation:none;border-color:#dab96f}
.pm-upload-video.selesai .pm-upload-video-ikon,.pm-upload-video.selesai .pm-upload-video-persen{display:none}
.pm-upload-video.selesai .pm-upload-video-centang{display:grid;animation:pmUploadVideoCentang .45s ease both}
.pm-upload-video.gagal .pm-upload-video-cincin::before{animation:none;border-color:#8a4a3a;border-top-color:#d98a70}
.pm-upload-video.gagal .pm-upload-video-ikon{animation:none;color:#d98a70}
.pm-upload-video-info{min-width:0;flex:1}
.pm-upload-video-info b{display:block;color:#f4eee1;font-size:.88rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pm-upload-video-info small{display:block;color:#b7a888;font-size:.76rem;line-height:1.45;margin-top:2px;overflow-wrap:anywhere}
.pm-upload-video-track{height:9px;background:#2a2114;border-radius:99px;overflow:hidden;margin-top:9px;position:relative}
.pm-upload-video-fill{height:100%;width:0;border-radius:99px;background:linear-gradient(90deg,#8a6d35,#dab96f,#f2dfae);transition:width .25s ease;position:relative}
.pm-upload-video-fill::after{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 20%,rgba(255,255,255,.45) 50%,transparent 80%);animation:pmRenderKilau 1.6s linear infinite}
.pm-upload-video-fill.tak-tentu{width:38%!important;animation:pmRenderJalan 1.5s ease-in-out infinite alternate}
@keyframes pmUploadVideoPutar{to{transform:rotate(360deg)}}
@keyframes pmUploadVideoNaik{0%,100%{transform:translateY(3px);opacity:.72}50%{transform:translateY(-3px);opacity:1}}
@keyframes pmUploadVideoCentang{from{transform:scale(.45);opacity:0}70%{transform:scale(1.18)}to{transform:scale(1);opacity:1}}
@media(max-width:430px){.pm-upload-video{gap:10px;padding:10px}.pm-upload-video-cincin{width:56px;height:56px;flex-basis:56px}.pm-upload-video-ikon{top:7px;width:22px;height:22px}.pm-upload-video-persen{bottom:8px;font-size:.72rem}}
@media(prefers-reduced-motion:reduce){.pm-upload-video-cincin::before,.pm-upload-video-ikon,.pm-upload-video-fill,.pm-upload-video-fill::after,.pm-upload-video.selesai .pm-upload-video-centang{animation:none!important;transition:none!important}.pm-upload-video-fill.tak-tentu{transform:none;width:100%!important;opacity:.45}}
/* Motion Grafis */
.pm-textarea{display:block;width:100%;max-width:100%;min-width:0;box-sizing:border-box;min-height:96px;padding:12px 13px;border-radius:13px;background:#12100d;color:var(--pm-text,#f4eee1);border:1px solid var(--pm-line,#403627);font:inherit;font-size:1rem;line-height:1.55;resize:vertical}
.pm-textarea::placeholder{color:#aa9d84;opacity:1}
.pm-textarea:focus{outline:2px solid rgba(238,212,156,.78);outline-offset:1px;border-color:var(--pm-gold,#dab96f)}
.pm-wrap input::placeholder,.pm-wrap textarea::placeholder{text-overflow:ellipsis}
.pm-mg{max-width:880px;margin:0 auto;display:flex;flex-direction:column;gap:12px}
.pm-mg-hero{padding:16px}
.pm-mg-hero h3{margin:0 0 5px;font-size:1.15rem}
.pm-mg-hero p{margin:0;color:#cdbd9d;line-height:1.55;font-size:.86rem}
.pm-mg-steps{display:flex;gap:7px;flex-wrap:wrap;margin-top:11px}
.pm-mg-steps span{border:1px solid #4a3a20;background:#171208;color:#e8d5a8;border-radius:999px;padding:5px 10px;font-size:.76rem}
.pm-mg-steps b{color:#c9a45c}
.pm-mg-label{font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:#c9a45c;font-weight:700;margin:0 0 8px}
.pm-mg-gaya{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:8px}
.pm-mg-gaya button{text-align:left;border:1px solid #3a2f1d;background:#14100a;color:#f3ead8;border-radius:13px;padding:10px;cursor:pointer;font:inherit}
.pm-mg-gaya button b{display:block;font-size:.86rem;margin-bottom:3px}
.pm-mg-gaya button span{display:block;color:#b7a888;font-size:.74rem;line-height:1.45}
.pm-mg-gaya button em{display:block;color:#c9a45c;font-style:normal;font-size:.72rem;margin-top:5px}
.pm-mg-gaya button.aktif{border-color:#c9a45c;background:#211806;box-shadow:0 0 0 1px #c9a45c inset}
.pm-mg-contoh{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px}
.pm-mg-contoh button{border:1px solid #3a2f1d;background:transparent;color:#d8c9a3;border-radius:999px;padding:5px 10px;font-size:.76rem;cursor:pointer;font:inherit}
.pm-mg-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px}
.pm-mg-grid label{display:flex;flex-direction:column;gap:6px;font-size:.8rem;color:#d8c9a3}
.pm-mg-news{display:flex;gap:9px;align-items:flex-start;border:1px solid #3a2f1d;background:#14100a;border-radius:13px;padding:11px;font-size:.84rem;line-height:1.5}
.pm-mg-news input{margin-top:3px;accent-color:#c9a45c;width:17px;height:17px;flex:none}
.pm-mg-news small{display:block;color:#b7a888}
.pm-mg-media-list{display:flex;gap:8px;flex-wrap:wrap;margin-top:9px}
.pm-mg-media{position:relative;width:92px;border:1px solid #3a2f1d;border-radius:12px;overflow:hidden;background:#0d0a06}
.pm-mg-media img,.pm-mg-media video{width:100%;height:66px;object-fit:cover;display:block}
.pm-mg-media span{display:block;padding:5px 7px;font-size:.68rem;color:#cdbd9d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pm-mg-media button{position:absolute;top:4px;right:4px;width:24px;height:24px;border:0;border-radius:50%;background:rgba(0,0,0,.72);color:#fff;cursor:pointer}
.pm-mg-estimasi{display:flex;gap:12px;align-items:center;justify-content:space-between;flex-wrap:wrap;border:1px solid #4a3a20;background:#171208;border-radius:15px;padding:13px}
.pm-mg-estimasi b{font-size:1.02rem}
.pm-mg-estimasi small{display:block;color:#b7a888;margin-top:2px}
.pm-mg-naskah{border:1px solid #4a3a20;background:#14100a;border-radius:15px;padding:14px}
.pm-mg-naskah h4{margin:0 0 4px;font-size:1rem}
.pm-mg-naskah ol{margin:10px 0;padding-left:22px;line-height:1.65;color:#efe4cb;font-size:.9rem}
.pm-mg-naskah li{margin:5px 0}
.pm-mg-hasil video{width:100%;max-height:560px;background:#000;border-radius:14px}
.pm-mg-caption{white-space:pre-wrap;background:#0d0a06;border:1px solid #3a2f1d;border-radius:12px;padding:11px;line-height:1.6;font-size:.88rem}
.pm-mg-status{color:#e8d5a8;font-size:.88rem;line-height:1.6}
@media(max-width:560px){.pm-mg-gaya{grid-template-columns:1fr 1fr}.pm-mg-estimasi{align-items:stretch}.pm-mg-estimasi .pm-btn{width:100%}}
.pm-mg-contoh-box{margin-top:10px;border:1px solid #3a2f1d;background:#100c07;border-radius:13px;padding:10px}
.pm-mg-contoh-box video{width:100%;max-height:420px;background:#000;border-radius:10px;margin-top:9px}
.pm-mg-suara-contoh{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:9px}
.pm-mg-suara-contoh audio{height:34px;max-width:100%}
.pm-mg-draft-list{display:flex;flex-direction:column;gap:7px;margin-top:9px}
.pm-mg-draft-list button{text-align:left;border:1px solid #3a2f1d;background:#14100a;color:#f3ead8;border-radius:11px;padding:9px 11px;cursor:pointer;font:inherit}
.pm-mg-draft-list small{display:block;color:#b7a888;margin-top:2px}
/* Panel alat lokal: Faceless / Prompt AI / Remake / Gudang / Referral */
.pm-tool{width:100%;min-width:0;max-width:880px;margin:0 auto;display:flex;flex-direction:column;gap:12px}
.pm-tool>*{min-width:0}
.pm-tool .pm-card{padding:16px;margin:0;min-width:0}
.pm-tool h3{font-size:1.15rem}
.pm-tool .pm-sub{font-size:.86rem;margin-bottom:10px}
.pm-tool-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(170px,100%),1fr));gap:10px;min-width:0}
.pm-tool-grid>*{min-width:0}
.pm-tool label{display:flex;flex-direction:column;gap:6px;font-size:.8rem;color:#d8c9a3;font-weight:600;min-width:0}
.pm-tool .pm-input{padding:10px 11px;font-size:.88rem;border-radius:11px}
.pm-tool textarea.pm-input{line-height:1.55;resize:vertical}
.pm-tool .pm-btn,.pm-tool .pm-btn2{padding:10px 16px;font-size:.88rem;border-radius:13px}
.pm-tool-out{background:#0d0a06;border-color:#3a2f1d}
.pm-tool-status{color:#e8d5a8;font-size:.84rem;line-height:1.55;margin:8px 0 0;min-height:1.2em}
/* Remake Video: generate langsung di halaman ini */
.pm-rm-media{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:9px;margin-top:10px}
.pm-rm-media-kartu{position:relative;border:1px solid #3a2f1d;background:#100c07;border-radius:13px;overflow:hidden}
.pm-rm-media-kartu img,.pm-rm-media-kartu video{width:100%;height:112px;object-fit:cover;display:block;background:#000}
.pm-rm-media-kartu span{display:block;padding:6px 8px;font-size:.72rem;color:#cdbd9d;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pm-rm-media-kartu button{position:absolute;top:5px;right:5px;width:26px;height:26px;border:0;border-radius:50%;background:rgba(0,0,0,.74);color:#fff;cursor:pointer;font-size:1rem;line-height:1}
.pm-rm-hak{display:flex!important;flex-direction:row!important;align-items:flex-start;gap:9px!important;font-weight:500!important;line-height:1.5;cursor:pointer}
.pm-rm-hak input{margin-top:3px;accent-color:#c9a45c}
.pm-rm-hasil video{width:100%;max-height:560px;background:#000;border-radius:14px}
.pm-rm-riwayat{display:flex;flex-direction:column;gap:9px}
.pm-rm-order{border:1px solid #2c2619;background:#14100a;border-radius:13px;padding:11px}
.pm-rm-order video{width:100%;max-height:360px;background:#000;border-radius:11px;margin-bottom:9px}
.pm-rm-order b{font-size:.9rem}.pm-rm-order p{color:#b7a888;font-size:.8rem;line-height:1.55;margin:4px 0}
@media(max-width:560px){.pm-rm-media{grid-template-columns:1fr 1fr}.pm-rm-media-kartu img,.pm-rm-media-kartu video{height:92px}}
.pm-ref-link{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.pm-ref-link input{flex:1 1 260px;min-width:0;padding:10px 11px;font-size:.88rem}
.pm-ref-link .pm-btn{padding:10px 16px;font-size:.88rem;border-radius:13px}
.pm-ref-stat{display:flex;gap:18px;flex-wrap:wrap;font-size:.86rem;color:#cdbd9d;margin-top:10px}
.pm-ref-stat b{color:#f3ecdd;word-break:break-all}
@media(max-width:560px){.pm-tool-grid{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
/* Template Prompt Tool (320 prompt): kartu font kecil ringkas */
.pm-gudang-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:8px}
.pm-gudang-kartu{background:#16130e;border:1px solid #2c2619;border-radius:12px;padding:10px;display:flex;flex-direction:column;gap:6px}
.pm-gudang-kartu b{font-size:.86rem;line-height:1.3}
.pm-gudang-meta{color:#c9a45c;font-size:.72rem;font-weight:700;letter-spacing:.02em}
.pm-gudang-isi{color:#b7a888;font-size:.78rem;line-height:1.5;margin:0;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden;flex:1}
.pm-gudang-aksi{display:flex;gap:6px}
.pm-gudang-aksi .pm-btn,.pm-gudang-aksi .pm-btn2{flex:1;padding:7px 8px;font-size:.78rem;border-radius:10px}
.pm-gudang-lebih{align-self:center}
/* Prompt Tool: pengganti Gudang Prompt, gratis lokal, tema sama */
.pm-pt-tabs{display:flex;gap:7px;overflow-x:auto;padding-bottom:4px;scrollbar-width:thin}
.pm-pt-tab{flex:none;border:1px solid #3a2f1d;background:#14100a;color:#e9dfc9;border-radius:999px;padding:8px 14px;font:inherit;font-size:.84rem;font-weight:700;cursor:pointer}
.pm-pt-tab.aktif{background:#c9a45c;color:#221a08;border-color:#c9a45c}
.pm-pt-skor{display:flex;align-items:center;gap:10px;font-size:.86rem;color:#e8d5a8}
.pm-pt-skorbar{flex:1;height:8px;border-radius:99px;background:#241c11;overflow:hidden}
.pm-pt-skorbar i{display:block;height:100%;background:linear-gradient(90deg,#8a6d35,#e6c887);border-radius:99px}
.pm-pt-kat-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}
.pm-pt-kat{background:#16130e;border:1px solid #2c2619;border-radius:12px;padding:11px;display:flex;flex-direction:column;gap:6px}
.pm-pt-kat b{font-size:.9rem}
.pm-pt-kat small{color:#b7a888;line-height:1.45;flex:1}
.pm-pt-kat .pm-row{margin:0}
.pm-pt-kat .pm-btn,.pm-pt-kat .pm-btn2{flex:1;padding:7px 8px;font-size:.78rem;border-radius:10px}
.pm-pt-simpan{display:flex;flex-direction:column;gap:8px}
.pm-pt-simpan-kartu{background:#16130e;border:1px solid #2c2619;border-radius:12px;padding:11px}
.pm-pt-simpan-kartu b{font-size:.9rem}
.pm-pt-simpan-kartu p{color:#b7a888;font-size:.8rem;line-height:1.5;margin:5px 0;white-space:pre-wrap;max-height:96px;overflow:auto}
.pm-pt-saran{margin:8px 0;padding-left:20px;line-height:1.65;color:#e9dfc9;font-size:.88rem}
@media(max-width:560px){.pm-pt-kat-grid{grid-template-columns:1fr}}

@media(max-width:560px){.pm-gudang-grid{grid-template-columns:1fr}}

/* ===== Panel Admin rapi: navigasi, ringkasan tindakan, KPI ===== */
.pm-badge:empty{display:none}
.pm-admin-toolbar{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 12px;padding:10px 12px;border:1px solid #2c2619;border-radius:14px;background:#12100c}
.pm-admin-toolbar b{font-size:.86rem}
.pm-admin-toolbar small{color:#a89e8a}
.pm-admin-toolbar .pm-btn2{margin-left:auto;padding:7px 13px;font-size:.8rem}
.pm-admin-nav-mobile{display:none}
.pm-admin-panel h4{margin:20px 0 8px}
.pm-admin-panel h4:first-of-type{margin-top:6px}
.pm-admin-seksi{font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:#c9a45c;font-weight:800;margin:18px 0 9px}
.pm-admin-seksi:first-child{margin-top:2px}
.pm-admin-alerts{display:flex;flex-direction:column;gap:8px;margin-bottom:6px}
.pm-admin-alert{display:flex;align-items:center;gap:10px;width:100%;text-align:left;border:1px solid rgba(230,200,135,.45);background:rgba(201,164,92,.08);color:#f3ecdd;border-radius:13px;padding:10px 12px;cursor:pointer;font:inherit;font-size:.86rem;line-height:1.45}
.pm-admin-alert b{color:#e6c887}
.pm-admin-alert span:last-child{margin-left:auto;color:#c9a45c;font-weight:800;white-space:nowrap}
.pm-admin-aman{border:1px solid #2c2619;background:#12100c;color:#cdbd9d;border-radius:13px;padding:10px 12px;font-size:.86rem;margin-bottom:6px}
button.pm-admin-kpi{text-align:left;cursor:pointer;font:inherit;color:#f3ecdd;width:100%}
.pm-admin-kpi{margin:0}
.pm-admin-kpi small{display:block;color:#a89e8a;line-height:1.45}
.pm-admin-kpi .pm-angka{margin:3px 0}
.pm-admin-kpi.perhatian{border-color:rgba(230,200,135,.55)}
.pm-admin-chips{display:flex;gap:7px;flex-wrap:wrap;margin:8px 0 4px}
.pm-admin-chip-stat{border:1px solid #3a2f1d;background:#14100a;color:#d8c9a3;border-radius:999px;padding:5px 11px;font-size:.78rem}
.pm-admin-chip-stat b{color:#f3ecdd}
.pm-admin-chip-stat.aktif b{color:#e6c887}
.pm-admin-empty{border:1px dashed #3a2f1d;border-radius:13px;padding:14px;color:#a89e8a;font-size:.87rem;line-height:1.55;margin:8px 0}
.pm-admin-cari{margin:10px 0 4px}
.pm-admin-cari-info{color:#a89e8a;font-size:.78rem;margin:5px 0 0}
.pm-admin-aksi{display:flex;gap:8px;flex-wrap:wrap;margin-top:9px}
.pm-admin-aksi .pm-btn,.pm-admin-aksi .pm-btn2{padding:8px 14px;font-size:.83rem}
#pmAdminConsole .pm-menu:focus-visible,.pm-admin-alert:focus-visible,button.pm-admin-kpi:focus-visible,.pm-admin-chip:focus-visible{outline:2px solid #c9a45c;outline-offset:2px}
@media(max-width:760px){
 .pm-admin-nav-mobile{display:flex;gap:7px;overflow-x:auto;padding:2px 2px 10px;margin:0 -2px 4px;scrollbar-width:none;-webkit-overflow-scrolling:touch}
 .pm-admin-nav-mobile::-webkit-scrollbar{display:none}
 .pm-admin-chip{flex:none;display:inline-flex;align-items:center;gap:6px;border:1px solid #3a2f1d;background:#14100a;color:#d8c9a3;border-radius:999px;padding:8px 13px;font:inherit;font-size:.8rem;font-weight:700;cursor:pointer;white-space:nowrap}
 .pm-admin-chip.aktif{background:#c9a45c;border-color:#c9a45c;color:#221a08}
 .pm-admin-chip .pm-badge{margin-left:2px}
 .pm-admin-chip.aktif .pm-badge{border-color:#221a08;color:#221a08}
 .pm-admin-toolbar small{flex:1 1 100%}
 .pm-admin-toolbar .pm-btn2{margin-left:0}
}


/* ===== Panel Admin mobile: tidak melebar / tidak terpotong kanan =====
   .pm-main adalah flex item kolom dengan margin-inline:auto; tanpa
   width eksplisit lebarnya mengikuti konten terpanjang (URL/email/
   baris pengguna), sehingga halaman Admin bisa digeser menyamping
   dan teks terpotong. Kunci lebar ke viewport, teks panjang wrap,
   form/kartu stack, dan hanya chip menu yang scroll horizontal. */
#pmAdminConsole,#pmAdminConsole .pm-layout,#pmAdminConsole .pm-main{
 width:100%;max-width:100%;min-width:0;box-sizing:border-box}
#pmAdminConsole .pm-main{margin-inline:0;overflow-x:clip;overscroll-behavior-x:contain}
#pmAdminConsole .pm-admin-toolbar,#pmAdminConsole .pm-admin-panel{
 width:100%;max-width:1040px;min-width:0;box-sizing:border-box}
#pmAdminConsole .pm-admin-panel{margin-inline:auto;overflow-wrap:anywhere}
#pmAdminConsole .pm-admin-panel :where(p,small,b,span,a,button,input,select,textarea){
 min-width:0;max-width:100%}
#pmAdminConsole .pm-sub,#pmAdminConsole .pm-baris,#pmAdminConsole .pm-invoice,
#pmAdminConsole .pm-admin-empty,#pmAdminConsole .pm-admin-aman{
 overflow-wrap:anywhere;word-break:break-word}
#pmAdminConsole .pm-grid{grid-template-columns:repeat(auto-fit,minmax(min(160px,100%),1fr))}
#pmAdminConsole .pm-grid>*{min-width:0}
#pmAdminConsole .pm-admin-kpi{overflow-wrap:anywhere}
#pmAdminConsole .pm-angka{overflow-wrap:anywhere}
#pmAdminConsole .pm-admin-alert>span{min-width:0;overflow-wrap:anywhere}
#pmAdminConsole .pm-admin-alert>span:last-child{flex:none}
#pmAdminConsole .pm-admin-chip-stat{max-width:100%;overflow-wrap:anywhere}
#pmAdminConsole .pm-row{max-width:100%}
#pmAdminConsole .pm-row>*{min-width:0;max-width:100%}
#pmAdminConsole .pm-row .pm-input{flex:1 1 140px;width:auto}
#pmAdminConsole .pm-row .pm-btn,#pmAdminConsole .pm-row .pm-btn2{flex:1 1 150px}
#pmAdminConsole .pm-admin-aksi>*{min-width:0;max-width:100%}
#pmAdminConsole .pm-btn,#pmAdminConsole .pm-btn2{
 white-space:normal;overflow-wrap:anywhere}
#pmAdminConsole .pm-baris .pm-btn,#pmAdminConsole .pm-baris .pm-btn2,
#pmAdminConsole .pm-invoice .pm-btn,#pmAdminConsole .pm-invoice .pm-btn2{
 margin-top:6px}
.pm-admin-user-actions{display:flex;flex-wrap:wrap;gap:7px;margin-top:8px}
.pm-admin-user-actions .pm-btn2{flex:1 1 104px;margin-top:0!important}
@media(max-width:760px){
 #pmAdminConsole .pm-main{padding-inline:12px}
 #pmAdminConsole .pm-admin-toolbar{align-items:stretch}
 #pmAdminConsole .pm-admin-toolbar>b{flex:1 1 auto}
 #pmAdminConsole .pm-admin-toolbar>small{flex:1 1 100%}
 #pmAdminConsole .pm-admin-toolbar .pm-btn2{flex:1 1 100%;margin-left:0}
 .pm-admin-nav-mobile{width:100%;max-width:100%;box-sizing:border-box;
  overflow-x:auto;overflow-y:hidden;overscroll-behavior-x:contain;
  touch-action:pan-x pan-y;margin-inline:0;padding-inline:2px}
 #pmAdminConsole .pm-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
 #pmAdminConsole .pm-card{padding:12px}
 #pmAdminConsole .pm-admin-alert{align-items:flex-start}
 #pmAdminConsole .pm-admin-aksi .pm-btn,
 #pmAdminConsole .pm-admin-aksi .pm-btn2{flex:1 1 140px}
 #pmAdminConsole .pm-row .pm-input{flex-basis:100%}
 #pmAdminConsole .pm-row select.pm-input{flex:1 1 150px;min-width:0!important}
}
@media(max-width:380px){
 #pmAdminConsole .pm-grid{grid-template-columns:minmax(0,1fr)}
}

/* ===== Dropdown custom PIN MEDIA (pengganti <select> native) =====
   Panel pilihan tidak lagi memakai popup bawaan HP/browser yang
   abu-abu dan font besar. Semua dropdown di semua menu tampil
   hitam hangat + ivory + emas champagne, font kecil ringkas.
   <select> asli tetap ada (tersembunyi) sebagai sumber nilai. */
.pm-wrap{color-scheme:dark}
.pm-dd{position:relative;display:block;width:100%;min-width:0}
label>.pm-dd{margin-top:6px}
.pm-tool label>.pm-dd,.pm-mg-grid label>.pm-dd{margin-top:0}
.pm-kar-form label>.pm-dd{margin-top:5px}
.pm-toolbar .pm-dd{width:auto;min-width:128px}
.pm-dd-native{position:absolute!important;width:1px!important;height:1px!important;min-width:0!important;margin:0!important;padding:0!important;border:0!important;opacity:0!important;pointer-events:none!important;overflow:hidden;clip-path:inset(50%)}
.pm-dd-btn{display:flex;align-items:center;gap:8px;width:100%;box-sizing:border-box;min-height:38px;padding:8px 10px;border-radius:10px;background:#16130e;color:#f3ecdd;border:1px solid rgba(216,179,106,.5);font:inherit;font-size:.84rem;font-weight:500;line-height:1.35;letter-spacing:0;text-transform:none;text-align:left;cursor:pointer;transition:border-color .15s,background .15s}
.pm-dd-btn:hover{border-color:rgba(230,200,135,.85)}
.pm-dd-btn:focus-visible{outline:2px solid #c9a45c;outline-offset:2px}
.pm-dd-btn:disabled{opacity:.55;cursor:not-allowed}
.pm-dd.buka .pm-dd-btn{border-color:#c9a45c;background:#1c1710}
.pm-dd-teks{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.pm-dd-chev{flex:none;display:grid;place-items:center;color:#c9a45c;transition:transform .18s}
.pm-dd-chev svg{width:15px;height:15px;display:block}
.pm-dd.buka .pm-dd-chev{transform:rotate(180deg)}
.pm-dd-list{position:absolute;left:0;top:calc(100% + 6px);z-index:130;display:none;width:max-content;min-width:100%;max-width:min(330px,86vw);max-height:min(288px,52dvh);overflow-y:auto;overscroll-behavior:contain;padding:5px;border:1px solid #4a3a20;border-radius:13px;background:#171310;box-shadow:0 18px 44px rgba(0,0,0,.62),0 0 0 1px rgba(201,164,92,.08);scrollbar-width:thin;scrollbar-color:#4a3a20 transparent}
.pm-dd-list::-webkit-scrollbar{width:6px}
.pm-dd-list::-webkit-scrollbar-thumb{background:#4a3a20;border-radius:99px}
.pm-dd.buka .pm-dd-list{display:block;animation:pmDdMasuk .16s ease-out}
.pm-dd.ke-atas .pm-dd-list{top:auto;bottom:calc(100% + 6px)}
@keyframes pmDdMasuk{from{transform:translateY(-4px)}to{transform:none}}
.pm-dd.ke-atas .pm-dd-list{animation-name:pmDdMasukAtas}
@keyframes pmDdMasukAtas{from{transform:translateY(4px)}to{transform:none}}
.pm-dd-opsi{display:flex;align-items:center;gap:8px;width:100%;box-sizing:border-box;min-height:36px;padding:8px 9px;border:0;border-radius:9px;background:transparent;color:#e9dfc9;font:inherit;font-size:.82rem;font-weight:500;line-height:1.4;letter-spacing:0;text-transform:none;text-align:left;cursor:pointer}
.pm-dd-opsi span:first-child{flex:1;min-width:0}
.pm-dd-opsi:hover,.pm-dd-opsi:focus-visible{background:#241c11;color:#f7efdb;outline:none}
.pm-dd-opsi.pilih{background:rgba(201,164,92,.16);color:#f3ecdd;font-weight:700}
.pm-dd-opsi:disabled{opacity:.45;cursor:not-allowed}
.pm-dd-cek{flex:none;color:#e6c887;font-size:.8rem;font-weight:800;visibility:hidden}
.pm-dd-opsi.pilih .pm-dd-cek{visibility:visible}
@media(max-width:760px){
 .pm-dd-btn{min-height:40px;font-size:.86rem}
 .pm-dd-opsi{min-height:40px;font-size:.86rem;padding:9px 10px}
 .pm-toolbar .pm-dd{min-width:0}
}
@media(prefers-reduced-motion:reduce){
 .pm-dd.buka .pm-dd-list{animation:none}
 .pm-dd-chev{transition:none}
}

/* ===== Studio Kreasi sederhana ala template studio =====
   Satu panel ringkas: prompt, model, mode + referensi, pengaturan
   (rasio/durasi/resolusi/jumlah), harga + generate, hasil.
   Tanpa kartu bertumpuk; tema hitam hangat/ivory/emas PIN MEDIA. */
[data-panel="studio"]{max-width:760px}
.pm-simple-head{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:10px}
.pm-simple-head h3{margin:0!important;font-size:1.25rem!important}
.pm-simple-head p{margin:2px 0 0;color:#a89e8a;font-size:.82rem;line-height:1.45}
.pm-simple-panel{border:1px solid #2c2619;border-radius:20px;background:linear-gradient(165deg,#17130d,#100e0a);padding:16px}
.pm-simple-seksi{padding:14px 0;border-top:1px solid rgba(201,164,92,.14)}
.pm-simple-seksi:first-child{padding-top:2px;border-top:0}
.pm-simple-label{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin:0 0 9px}
.pm-simple-label b{font-size:.86rem;color:#f3ecdd}
.pm-simple-label span{color:#a89e8a;font-size:.74rem;text-align:right}
#pmPrompt{min-height:104px;resize:vertical;background:#0c0a08;border-color:#3a2f1c;border-radius:14px;font-size:.95rem;line-height:1.55}
#pmPrompt:focus{outline:2px solid rgba(201,164,92,.55);outline-offset:1px;border-color:#c9a45c}
.pm-simple-panel .pm-model-picker{border-radius:14px;padding:10px 12px;background:#14110c}
.pm-simple-panel .pm-model-picker .pm-ikon-brand{width:32px;height:32px}
#pmModelDeskripsi{margin:8px 2px 0!important;font-size:.78rem;line-height:1.45;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
#pmModelDeskripsi:empty{display:none}
.pm-simple-panel .pm-chip-row{gap:6px}
.pm-simple-panel .pm-chip{padding:7px 12px;font-size:.8rem}
.pm-simple-ref{margin-top:12px}
.pm-simple-ref-head{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin-bottom:8px}
.pm-simple-ref-head b{font-size:.82rem}
.pm-simple-ref-head span{color:#a89e8a;font-size:.72rem;text-align:right}
.pm-simple-panel .pm-slot{aspect-ratio:auto;height:104px;border-radius:13px}
.pm-simple-panel input[type=file]{display:none!important}
.pm-simple-panel .pm-media-slot .pm-slot{min-height:76px}
.pm-simple-opsi{display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
.pm-simple-opsi .pm-opsi label{font-size:.66rem;margin-bottom:5px}
.pm-simple-telegram{display:flex;align-items:center;gap:12px;margin-top:12px;padding-top:12px;border-top:1px dashed rgba(201,164,92,.18)}
.pm-simple-telegram b{display:block;font-size:.82rem}
.pm-simple-telegram small{color:#a89e8a;font-size:.74rem;line-height:1.4}
.pm-simple-telegram .pm-switch{margin-left:auto}
.pm-simple-generate{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.pm-simple-harga small{display:block;color:#a89e8a;font-weight:800;letter-spacing:.1em;text-transform:uppercase;font-size:.64rem}
.pm-simple-harga b{font-family:Fraunces,Georgia,serif;font-size:1.45rem;color:#e6c887}
.pm-simple-harga span{color:#a89e8a;font-size:.8rem}
#pmGen{flex:1;min-width:200px;padding:13px 18px;border-radius:14px;font-size:.95rem}
#pmBiayaRinci,#pmStatus{margin:9px 0 0!important;font-size:.78rem;line-height:1.5}
.pm-simple-hasil{margin-top:12px}
.pm-simple-hasil .pm-hasil{min-height:76px;border-radius:14px;color:#a89e8a;font-size:.84rem;line-height:1.55;padding:16px}

/* ===== Studio Kreasi dua kolom: form | hasil + riwayat ===== */
[data-panel="studio"]{max-width:1180px}
.pm-studio-dua{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(320px,.95fr);gap:16px;align-items:start}
.pm-studio-kanan{display:grid;gap:16px;min-width:0}
.pm-hasil-panel,.pm-riwayat-render{border:1px solid #2c2619;border-radius:20px;background:linear-gradient(165deg,#17130d,#100e0a);padding:16px}
.pm-hasil-panel h4,.pm-riwayat-render h4{margin:0;font-size:.95rem}
.pm-hasil-meta{color:#a89e8a;font-size:.78rem;line-height:1.55;margin:10px 0 0}
.pm-hasil-meta b{color:#f3ecdd}
.pm-aksi-hasil{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.pm-aksi-hasil .pm-btn,.pm-aksi-hasil .pm-btn2{padding:8px 13px;font-size:.82rem;text-decoration:none}
.pm-filter-model{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:10px}
.pm-filter-model .pm-chip{padding:7px 13px;font-size:.8rem}
.pm-filter-model input{flex:1;min-width:150px}
.pm-galeri-model-btn{white-space:nowrap}
.pm-model-list{grid-template-columns:repeat(auto-fill,minmax(210px,1fr));align-content:start}
.pm-model-card{display:flex;flex-direction:column;align-items:stretch;gap:7px;text-align:left}
.pm-model-card .pm-kartu-atas{display:flex;align-items:center;gap:10px}
.pm-model-card .pm-badge-model{margin-left:auto;flex:none;border:1px solid #453722;border-radius:999px;padding:2px 9px;font-size:.66rem;font-weight:800;color:#e6c887}
.pm-model-card .pm-kebutuhan{color:#a89e8a;font-size:.74rem;line-height:1.5}
.pm-model-card .pm-pilih-btn{margin-top:auto;text-align:center;border-radius:11px;padding:8px;font-weight:800;font-size:.82rem;background:#221c12;color:#e6c887;border:1px solid #453722}
.pm-model-card.pilih .pm-pilih-btn{background:linear-gradient(160deg,#e6c887,#c9a45c);color:#221a08;border-color:#c9a45c}
.pm-sumber-baris{display:flex;flex-wrap:wrap;gap:7px;margin-top:9px}
.pm-sumber-baris button{border:1px dashed #453722;background:transparent;color:#e6c887;border-radius:999px;padding:6px 12px;font:inherit;font-size:.76rem;font-weight:700;cursor:pointer}
.pm-sumber-baris button:hover{border-color:#c9a45c}
.pm-riwayat-head{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.pm-riwayat-filter{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0}
.pm-riwayat-filter .pm-chip{padding:6px 12px;font-size:.78rem}
.pm-thumb-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:10px}
.pm-thumb{border:1px solid #2c2619;border-radius:14px;overflow:hidden;background:#14110c;color:#f3ecdd;font:inherit;text-align:left;cursor:pointer;padding:0}
.pm-thumb:hover,.pm-thumb.aktif{border-color:#c9a45c}
.pm-thumb img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;background:#201b13}
.pm-thumb video{width:100%;aspect-ratio:4/5;object-fit:contain;display:block;background:#000}
.pm-thumb .pm-thumb-audio{aspect-ratio:4/3;display:grid;place-items:center;font-size:1.7rem;color:#e6c887;background:#201b13}
.pm-thumb span{display:block;padding:7px 9px;font-size:.72rem;line-height:1.45}
.pm-thumb small{color:#a89e8a}
.pm-audio-extra{display:grid;gap:9px}
.pm-audio-extra .pm-chip-row{gap:6px}
.pm-sumber-list{display:grid;gap:9px;overflow-y:auto;min-height:0}
.pm-sumber-aset{display:flex;gap:11px;align-items:center;text-align:left;border:1px solid #2c2619;border-radius:14px;padding:9px;background:#16130e;color:#f3ecdd;font:inherit;cursor:pointer}
.pm-sumber-aset:hover{border-color:#c9a45c}
.pm-sumber-aset img,.pm-sumber-aset video{width:58px;height:44px;object-fit:cover;border-radius:9px;flex:none;background:#201b13}
.pm-sumber-aset small{color:#a89e8a;display:block;line-height:1.45}
@media(max-width:980px){.pm-studio-dua{grid-template-columns:1fr}}
@media(max-width:640px){.pm-hasil-panel,.pm-riwayat-render{padding:13px;border-radius:17px}.pm-model-list{grid-template-columns:1fr 1fr}.pm-thumb-grid{grid-template-columns:repeat(auto-fill,minmax(92px,1fr))}}

@media(max-width:640px){
 .pm-simple-panel{padding:13px;border-radius:17px}
 .pm-simple-opsi{grid-template-columns:1fr 1fr}
 #pmPrompt{min-height:92px}
 .pm-simple-panel .pm-slot{height:82px}
 #pmGen{flex:1 1 100%;min-width:0!important}
 .pm-simple-generate{gap:10px}
}

/* ===== Sistem tipografi & warna final: kecil, bersih, nyaman mata =====
   Sans-serif ringkas untuk seluruh UI seperti studio modern; serif
   hanya aksen logo/brand. Hitam hangat tidak pekat, ivory tidak
   menyilaukan, emas dipakai sebagai aksen—bukan untuk semua teks.
   Kontras teks utama >13:1, teks sekunder >8:1, emas >8:1 pada
   permukaan gelap, dan teks gelap di atas emas >8:1. */
.pm-wrap{
 --pm-bg:#100e0b;--pm-surface:#171410;--pm-surface-2:#1e1a15;
 --pm-surface-3:#292219;--pm-line:#403627;--pm-line-soft:#2e2820;
 --pm-text:#f4eee1;--pm-text-2:#e2d7c1;--pm-muted:#c6b99f;
 --pm-gold:#dab96f;--pm-gold-bright:#eed49c;--pm-on-gold:#211806;
 --pm-danger:#f2b49d;--pm-success:#aad7ae;
 background:var(--pm-bg);color:var(--pm-text);
 font-family:"Plus Jakarta Sans",Inter,system-ui,-apple-system,"Segoe UI",sans-serif;
 font-size:14px;font-weight:400;line-height:1.55;letter-spacing:-.003em;
 text-rendering:optimizeLegibility;-webkit-font-smoothing:antialiased;
 font-optical-sizing:auto;color-scheme:dark}
.pm-wrap ::selection{background:var(--pm-gold);color:var(--pm-on-gold)}
.pm-wrap :where(h3,h4,h5,b,strong){color:var(--pm-text)}
.pm-wrap .pm-main h3,.pm-wrap .pm-main h4,.pm-wrap .pm-auth h3,
.pm-wrap .pm-dash-hero h3,.pm-wrap .pm-studio-head h3,
.pm-wrap .pm-kar-hero h3,.pm-wrap .pm-simple-head h3,
.pm-wrap .pm-mg-hero h3,.pm-wrap .pm-tool h3,
.pm-wrap .pm-model-sheet-head h4,.pm-wrap .pm-prof-head h3,
.pm-wrap .pm-section-head h4{
 font-family:"Plus Jakarta Sans",Inter,system-ui,sans-serif!important;
 font-weight:750;letter-spacing:-.022em}
.pm-main h3{font-size:1.28rem;line-height:1.25}
.pm-main h4{font-size:1rem;line-height:1.35}
.pm-dash-hero h3,.pm-studio-head h3,.pm-kar-hero h3{
 font-size:clamp(1.35rem,3vw,1.6rem)!important;line-height:1.22}
.pm-wrap [style*="color:#a89e8a"]{color:var(--pm-muted)!important}
.pm-wrap [style*="color:#c9a45c"]{color:var(--pm-gold-bright)!important}
.pm-wrap [style*="color:#e6c887"]{color:var(--pm-gold-bright)!important}
.pm-wrap small{font-size:.75rem;line-height:1.45}
.pm-sub,.pm-section-head p,.pm-studio-head p,.pm-simple-head p,
.pm-guest-banner p,.pm-prof-bio,.pm-hasil-meta{color:var(--pm-muted)}
.pm-sub{font-size:.9rem;line-height:1.6}
.pm-brand b{font-family:"Plus Jakarta Sans",Inter,system-ui,sans-serif;
 font-size:.98rem;font-weight:800;letter-spacing:-.015em}
.pm-brand small,.pm-side h5,.pm-opsi label,.pm-kar-form label,
.pm-simple-harga small{color:var(--pm-muted);font-size:.75rem;
 font-weight:700;letter-spacing:.09em}
.pm-side h5{font-size:.6875rem;letter-spacing:.13em}
.pm-page-title{font-size:.92rem;font-weight:750;letter-spacing:-.01em}
.pm-menu{font-size:.875rem;font-weight:600;line-height:1.35;min-height:40px;color:var(--pm-text)}
.pm-main h3,.pm-main h4{color:var(--pm-text)}
.pm-menu:hover{background:var(--pm-surface-2)}
.pm-menu.aktif{background:var(--pm-surface-3);box-shadow:inset 0 0 0 1px var(--pm-line)}
.pm-badge{font-size:.625rem;color:var(--pm-gold-bright);border-color:rgba(218,185,111,.62)}
.pm-menu.aktif .pm-badge{background:rgba(238,212,156,.14);color:var(--pm-gold-bright)}
.pm-top,.pm-side,.pm-bottom{background:rgba(16,14,11,.96);border-color:var(--pm-line-soft)}
.pm-card,.pm-studio-card,.pm-simple-panel,.pm-hasil-panel,.pm-riwayat-render,
.pm-katalog-card,.pm-order-card,.pm-social-card,.pm-karya,.pm-dash-karya,
.pm-kar-card,.pm-kar-aset article,.pm-admin-toolbar,.pm-admin-aman,
.pm-gudang-kartu,.pm-pt-kat,.pm-pt-simpan-kartu{
 background:var(--pm-surface);border-color:var(--pm-line-soft)}
.pm-dash-hero,.pm-kar-hero,.pm-guest-banner,.pm-promo{
 background:radial-gradient(520px 220px at 88% -30%,rgba(218,185,111,.20),transparent 62%),
 linear-gradient(145deg,#211b13,#14110d 62%,var(--pm-bg));
 border-color:var(--pm-line)}
.pm-quick button,.pm-dash-model,.pm-model-picker,.pm-model-row,.pm-model,
.pm-chip,.pm-filter-tabs button,.pm-prof-filter button,.pm-kar-kat,
.pm-kar-aksi button,.pm-kar-model button,.pm-kar-tools button,
.pm-pt-tab,.pm-admin-chip,.pm-thumb,.pm-sumber-aset{
 background:var(--pm-surface);border-color:var(--pm-line-soft);color:var(--pm-text)}
.pm-quick button:hover,.pm-dash-model:hover,.pm-model-picker:hover,
.pm-model-row:hover,.pm-kar-kat:hover,.pm-thumb:hover{
 border-color:rgba(218,185,111,.58);background:var(--pm-surface-2)}
.pm-input,.pm-dd-btn{background:#12100d;color:var(--pm-text);
 border-color:var(--pm-line);font-size:.9375rem;line-height:1.5}
.pm-input::placeholder{color:#aa9d84;opacity:1}
.pm-input:focus,.pm-dd-btn:focus-visible{
 outline:2px solid rgba(238,212,156,.78);outline-offset:1px;
 border-color:var(--pm-gold)}
.pm-wrap :where(button,a,input,textarea,select,summary,[tabindex]):focus-visible{
 outline:2px solid var(--pm-gold-bright);outline-offset:2px}
.pm-btn,.pm-guest-masuk,.pm-mode button.aktif,.pm-chip.aktif,
.pm-studio-tabs button.aktif,.pm-filter-tabs button.aktif,
.pm-prof-filter button.aktif,.pm-kar-tools button.aktif,
.pm-kar-rasio button.aktif,.pm-pt-tab.aktif,.pm-admin-chip.aktif,
.pm-bottom button.aktif{
 background:linear-gradient(160deg,var(--pm-gold-bright),var(--pm-gold));
 color:var(--pm-on-gold);border-color:var(--pm-gold)}
.pm-btn,.pm-btn2{min-height:40px;font-size:.875rem;font-weight:750;line-height:1.35}
.pm-btn2{background:var(--pm-surface-2);border-color:var(--pm-line);color:var(--pm-text)}
.pm-btn2:hover{border-color:rgba(218,185,111,.62);background:var(--pm-surface-3)}
.pm-btn:disabled,.pm-btn2:disabled,.pm-dd-btn:disabled{opacity:.68;cursor:not-allowed}
.pm-link{color:var(--pm-gold-bright);text-underline-offset:3px}
.pm-ic{color:var(--pm-gold)}
.pm-menu:hover .pm-ic,.pm-menu.aktif .pm-ic{color:var(--pm-gold-bright)}
.pm-credit-pill,.pm-studio-saldo,.pm-prof-id,.pm-admin-chip-stat,
.pm-kar-ringkasan span{color:var(--pm-text-2);border-color:var(--pm-line);
 background:var(--pm-surface)}
.pm-credit-pill b,.pm-studio-saldo,.pm-simple-harga b,.pm-estimasi b,
#pmBiaya{color:var(--pm-gold-bright)}
.pm-angka,.pm-paket b,.pm-simple-harga b{
 font-family:"Plus Jakarta Sans",Inter,system-ui,sans-serif;
 font-weight:800;letter-spacing:-.025em}
.pm-model-picker small,.pm-model-row small,.pm-quick small,
.pm-katalog-card p,.pm-order-body p,.pm-kar-card small,
.pm-kar-aksi small,.pm-kar-model small,.pm-kar-aset small,
.pm-gudang-isi,.pm-pt-kat small,.pm-pt-simpan-kartu p,
.pm-admin-toolbar small,.pm-admin-kpi small,.pm-admin-cari-info,
.pm-thumb small,.pm-sumber-aset small,.pm-mg-hero p,
.pm-mg-gaya button span,.pm-mg-news small,.pm-rm-order p{
 color:var(--pm-muted);font-size:.8125rem;line-height:1.5}
.pm-dd-list{background:#1b1712;border-color:var(--pm-line)}
.pm-dd-opsi{color:var(--pm-text-2);font-size:.875rem;min-height:40px}
.pm-dd-opsi:hover,.pm-dd-opsi:focus-visible{background:var(--pm-surface-3);color:var(--pm-text)}
.pm-dd-opsi.pilih{background:rgba(218,185,111,.18);color:var(--pm-text)}
.pm-model-sheet{background:linear-gradient(170deg,#1d1913,#12100d);border-color:var(--pm-line)}
.pm-code,.pm-mg-caption,.pm-tool-out{background:#0d0b09;border-color:var(--pm-line);color:var(--pm-text-2)}
.pm-status,.pm-tier-badge,.pm-model-jenis{color:var(--pm-gold-bright);
 border-color:rgba(218,185,111,.5);font-size:.6875rem}
.pm-bottom button{color:var(--pm-muted);font-size:.6875rem;min-height:48px}
.pm-bottom button.aktif{color:var(--pm-on-gold)}
.pm-prof-stats small{font-size:.625rem;color:var(--pm-muted)}
.pm-slot,.pm-upload{background:#12100d;border-color:var(--pm-line);color:var(--pm-muted)}
.pm-slot b{color:var(--pm-text);font-size:.8125rem}
.pm-slot small{font-size:.75rem;line-height:1.4}
.pm-simple-label b,.pm-simple-ref-head b{font-size:.875rem}
.pm-simple-label span,.pm-simple-ref-head span{color:var(--pm-muted);font-size:.75rem}
#pmPrompt{background:#0d0b09;border-color:var(--pm-line);font-size:1rem;line-height:1.6}
.pm-tool label,.pm-mg-grid label{color:var(--pm-text-2);font-size:.8125rem}
.pm-mg-label,.pm-admin-seksi{color:var(--pm-gold-bright);font-size:.75rem}
.pm-admin-alert{background:rgba(218,185,111,.10);border-color:rgba(218,185,111,.48)}
.pm-admin-empty{color:var(--pm-muted);border-color:var(--pm-line)}
@media(max-width:760px){
 .pm-wrap{font-size:13.5px;line-height:1.55}
 .pm-main h3{font-size:1.22rem}
 .pm-menu,.pm-btn,.pm-btn2,.pm-chip,.pm-filter-tabs button,
 .pm-studio-tabs button,.pm-pt-tab,.pm-admin-chip{min-height:44px}
 .pm-input,.pm-dd-btn,.pm-dd-opsi{font-size:1rem}
 .pm-sub{font-size:.9rem}
 .pm-quick b{font-size:.78rem}
 .pm-bottom button{font-size:.6875rem}
}
@media(prefers-reduced-motion:reduce){
 .pm-wrap *,.pm-wrap *::before,.pm-wrap *::after{
  animation-duration:.01ms!important;animation-iteration-count:1!important;
  scroll-behavior:auto!important;transition-duration:.01ms!important}
}
@media(forced-colors:active){
 .pm-wrap :where(button,a,input,textarea,select,summary):focus-visible{
  outline:2px solid Highlight}
}

/* ===== Form mobile: stack 100%, tanpa overflow kanan =====
   Posting Karya dan semua form lain di HP satu kolom penuh.
   Grid kartu/galeri/filter tidak diubah; yang distack hanya form. */
.pm-wrap label{min-width:0;max-width:100%}
.pm-wrap :where(.pm-input,.pm-textarea,.pm-select,.pm-dd){max-width:100%;min-width:0}
.pm-wrap :where(input,textarea,select){min-width:0}
.pm-card,.pm-tool .pm-card,.pm-simple-panel{min-width:0;max-width:100%}
.pm-card :where(p,small,label){overflow-wrap:anywhere}
@media(max-width:640px){
 .pm-main{overflow-x:clip;width:100%!important;max-width:100%;margin-inline:0!important;align-self:stretch;flex:1 1 auto;min-width:0}
 .pm-layout{width:100%;max-width:100%;min-width:0}
 [data-panel],[data-admin-panel]{width:100%;max-width:100%;min-width:0}
 .pm-card,.pm-tool .pm-card,.pm-simple-panel{width:100%;padding-inline:13px}
 .pm-tool-grid,.pm-opsi-grid,.pm-mg-grid,.pm-buyer-grid,
 .pm-simple-opsi,.pm-kar-form .pm-opsi-grid{
  grid-template-columns:minmax(0,1fr)!important;width:100%;max-width:100%}
 .pm-tool-grid>*,.pm-opsi-grid>*,.pm-mg-grid>*,.pm-buyer-grid>*,
 .pm-simple-opsi>*{grid-column:1/-1!important;min-width:0;max-width:100%}
 .pm-wrap label{display:flex;flex-direction:column;gap:6px;width:100%;min-width:0}
 .pm-wrap label.pm-rm-hak,.pm-wrap label.pm-galeri-ikuti{flex-direction:row;width:auto}
 .pm-wrap label.pm-switch{display:inline-flex;flex-direction:row;width:auto;flex:none}
 .pm-wrap :where(.pm-input,.pm-textarea,.pm-select,.pm-dd,.pm-dd-btn){
  width:100%!important;max-width:100%!important;min-width:0!important;box-sizing:border-box}
 .pm-wrap :where(input[type="datetime-local"],input[type="date"],
  input[type="time"],input[type="number"],select[multiple]){
  width:100%;max-width:100%;min-width:0}
 .pm-row>.pm-input,.pm-row>.pm-dd,.pm-row>label{flex:1 1 100%;width:100%}
 .pm-ref-link input,.pm-ref-link .pm-btn{flex:1 1 100%;width:100%}
 [data-panel="posting"] .pm-row>.pm-btn,
 [data-panel="posting"] .pm-row>.pm-btn2,
 [data-panel="autopost"] .pm-btn{flex:1 1 100%;width:100%}
 #pmKode{width:100%!important}
 .pm-dd-list{max-width:calc(100vw - 32px)}
}
</style>
<div class="pm-top">
<button type="button" class="pm-app-burger" id="pmAppBurger" aria-label="Buka menu" aria-expanded="false"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
<span class="pm-page-title" id="pmPageTitle">Dashboard</span>
<span class="pm-logo">PM</span>
<span class="pm-brand"><b>PIN MEDIA</b><small class="pm-sub-tamu">Studio AI</small><small class="pm-sub-masuk">Studio AI · dashboard</small></span>
<span class="pm-mode" id="pmModeSwitch" role="group" aria-label="Mode tampilan">
<button type="button" id="pmModeUser" class="aktif">Pengguna</button>
<button type="button" id="pmModeAdmin">Admin</button></span>
<span class="pm-saldo">Saldo <b id="pmSaldo">-</b> kredit<br><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> <b id="pmPoin">-</b> poin</span>
<button type="button" class="pm-guest-masuk pm-guest-only pm-guest-flex" data-guest-masuk>Masuk / Daftar</button>
<button type="button" class="pm-credit-pill" id="pmCreditPill" title="Top up kredit"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> <b id="pmTopKredit">-</b> Kredit</button>
<button type="button" class="pm-top-avatar" id="pmTopAvatar" title="Profil Saya" aria-label="Buka Profil Saya">P</button>
</div>
<div class="pm-side-scrim" id="pmSideScrim" aria-hidden="true"></div>

<div id="pmLogin">
<div class="pm-auth">
<button type="button" id="pmAuthTutup" class="pm-btn2" style="margin:0 0 16px;padding:8px 14px;border-radius:999px;font-size:.85rem">← Kembali lihat-lihat (Guest)</button>
<p style="font-family:monospace;font-size:.66rem;letter-spacing:.26em;color:#c9a45c;margin:0 0 8px">MASUK ATAU DAFTAR</p>
<h3>Selamat datang di studio.</h3>
<p class="pm-sub">Masuk pakai akun Google, atau kode OTP yang dikirim ke email kamu. Akun baru otomatis dibuat saat pertama masuk. Email sementara (temp mail) tidak diterima — pakai email permanen kamu.</p>
<a id="pmGoogle" class="pm-google" href="/auth/google" style="display:__PM_GOOGLE_DISPLAY__"><svg width="20" height="20" viewBox="0 0 48 48" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.1H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 8 3l5.7-5.7C34.3 6.1 29.3 4 24 4 13 4 4 13 4 24s9 20 20 20 20-9 20-20c0-1.3-.1-2.7-.4-3.9z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 8 3l5.7-5.7C34.3 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.1H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C36.9 39.2 44 34 44 24c0-1.3-.1-2.7-.4-3.9z"/></svg> Lanjutkan dengan Google</a>
<p id="pmGoogleOff" class="pm-sub" style="display:__PM_GOOGLE_OFF_DISPLAY__">Login Google sedang disiapkan — pakai OTP email atau kode bot di bawah.</p>
<div class="pm-divider">atau</div>
<p id="pmAuthError" role="alert" style="display:none;color:#ffb4a2;line-height:1.6"></p>
<button type="button" id="pmOtpToggle" class="pm-btn2" style="width:100%" aria-expanded="false" aria-controls="pmOtpBox">Pakai email / OTP</button>
<script>document.getElementById('pmOtpToggle').addEventListener('click',function(){var b=document.getElementById('pmOtpBox');var buka=b.style.display==='none'||!b.style.display;b.style.display=buka?'block':'none';this.setAttribute('aria-expanded',buka?'true':'false');if(buka){var e=document.getElementById('pmEmail');if(e)e.focus({preventScroll:true});}});</script>
<div id="pmOtpBox" style="display:none">
<div class="pm-tabs">
<button id="pmTabMasuk" class="pm-btn">Masuk</button>
<button id="pmTabDaftar" class="pm-btn2">Daftar Akun</button></div>
<p id="pmAuthJudul" class="pm-sub">Masuk: isi email terdaftar, kami kirim kode OTP 6 angka.</p>
<div style="display:flex;flex-direction:column;gap:10px">
<input id="pmNama" class="pm-input" type="text" autocomplete="name" maxlength="120" placeholder="Nama kamu" style="display:none">
<input id="pmEmail" class="pm-input" type="email" autocomplete="email" maxlength="254" placeholder="nama@domain.com">
<input id="pmWebsite" type="text" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">
<div id="pmTurnstile" style="display:none"></div>
<button id="pmOtpKirim" class="pm-btn">Kirim Kode OTP</button>
<div id="pmOtpKodeBox" style="display:none;flex-direction:column;gap:10px">
<input id="pmOtpKode" class="pm-input" inputmode="numeric" maxlength="6" autocomplete="one-time-code" placeholder="Kode OTP 6 angka" style="text-align:center;letter-spacing:.4em;font-size:1.2rem">
<button id="pmOtpVerifikasi" class="pm-btn">Verifikasi &amp; Masuk Studio</button>
<button id="pmOtpUlang" class="pm-btn2">Kirim ulang kode</button></div>
</div>
<p class="pm-sub" style="margin-top:14px;font-size:.88rem">Kode dikirim dari email resmi <b>noreply@pinmedia.biz.id</b>, berlaku 10 menit, sekali pakai. Email sementara (temp mail) ditolak otomatis.</p>
</div>
<p class="pm-sub" style="margin-top:20px;font-size:.9rem">Sudah punya saldo di bot? Masuk pakai kode dari <a class="pm-link" href="https://t.me/pinmediaai_bot" target="_blank" rel="noopener">@pinmediaai_bot</a> (ketik <b>/web</b>) agar saldo bot terbawa.</p>
<div class="pm-row">
<input id="pmKode" class="pm-input" style="width:200px" inputmode="numeric" maxlength="12" autocomplete="one-time-code" placeholder="Kode bot 6 angka">
<button id="pmMasuk" class="pm-btn2">Masuk dengan Kode Bot</button></div>
<p class="pm-sub" style="font-size:.82rem">Dengan masuk kamu menyetujui syarat &amp; ketentuan dan kebijakan privasi PIN MEDIA AI. Koneksi terenkripsi (HTTPS).</p>
</div>
</div>

<div id="pmStudio">
<div class="pm-layout">
<nav class="pm-side" aria-label="Menu dashboard">
<div style="display:flex;align-items:center;gap:12px;padding:4px 8px 14px"><span class="pm-logo">PM</span><span><b style="font-size:1rem;font-weight:800;letter-spacing:-.015em">PIN MEDIA</b><small style="display:block;color:#c6b99f;font-size:.75rem">Studio AI · dashboard</small></span></div>
<div class="pm-card pm-saldo-card" style="background:#201b13;margin:0 0 6px">
<p style="margin:0;font-size:.75rem;color:#a89e8a"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Saldo kredit</p>
<p style="margin:4px 0 0;font-family:Fraunces,Georgia,serif;font-size:1.5rem"><span id="pmSideKredit">-</span> <small style="font-family:inherit;font-size:.9rem;color:#a89e8a">kredit</small></p>
<p style="margin:2px 0 0;font-size:.75rem;color:#a89e8a"><span id="pmSidePoin">-</span> poin</p>
<button class="pm-btn" data-goto="topup" style="width:100%;margin-top:12px;padding:9px 16px;border-radius:999px;font-size:.9rem">+ Top up kredit</button>
</div>
<div class="pm-guest-banner pm-guest-only"><b>Mode Guest</b><p>Lihat dashboard, studio, katalog, dan galeri dulu. Generate, top up, posting, dan profil pribadi perlu login.</p><button type="button" class="pm-btn" data-guest-masuk style="width:100%;margin-top:12px;padding:9px 16px;border-radius:999px;font-size:.9rem">Masuk / Daftar gratis</button></div>
<h5>Workspace</h5>
<button class="pm-menu aktif" data-view="dashboard"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg> Dashboard</button>
<button class="pm-menu" data-view="studio"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/></svg> Studio Kreasi</button>
<button class="pm-menu" data-view="karakter"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M3.5 20c.6-3.2 2.8-5 5.5-5 1.1 0 2.1.3 3 1"/><path d="m14.5 13.5 5-5 2 2-5 5-2.6.6z"/></svg> Studio Karakter <span class="pm-badge">Baru</span></button>
<button class="pm-menu" data-view="riwayat"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg> Riwayat</button>
<button class="pm-menu" data-view="aset"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg> Aset Saya</button>
<button class="pm-menu" data-view="posting"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg> Posting Karya</button>
<button class="pm-menu" data-view="autopost"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m17 3 3 3-3 3"/><path d="M20 6H8a4 4 0 0 0-4 4v1"/><path d="m7 21-3-3 3-3"/><path d="M4 18h12a4 4 0 0 0 4-4v-1"/></svg> Auto Post <span class="pm-badge">Galeri</span></button>
<button class="pm-menu" data-view="editing"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M8.2 7.6 20 19M8.2 16.4 20 5"/></svg> AI Editing</button>
<button class="pm-menu" data-view="prompt"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg> Buat Prompt AI</button>
<button class="pm-menu" data-view="faceless"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16v6c0 5-3.6 8.5-8 8.5S4 16 4 11z"/><circle cx="8.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><circle cx="15.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><path d="M9.5 15.5c.8.7 4.2.7 5 0"/></svg> Video Faceless</button>
<button class="pm-menu" data-view="remake"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 3v5h-5"/></svg> Remake Video</button>
<button class="pm-menu" data-view="motion"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 9c3-5 6 5 9 0s6 5 9 0"/><path d="M3 16c3-5 6 5 9 0s6 5 9 0"/></svg> Motion Grafis</button>
<button class="pm-menu" data-view="gudang"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 4a2 2 0 0 1 2-2h13v18H7a2 2 0 0 0-2 2z"/><path d="M5 20a2 2 0 0 1 2-2h13"/></svg> Prompt Tool <span class="pm-badge">Gratis</span></button>
<button class="pm-menu" data-view="gudangpribadi"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 8.5A2.5 2.5 0 0 1 5.5 6h13A2.5 2.5 0 0 1 21 8.5v8A2.5 2.5 0 0 1 18.5 19h-13A2.5 2.5 0 0 1 3 16.5z"/><path d="M3 8.5 12 13l9-4.5"/><rect x="9.5" y="14.5" width="5" height="4" rx="1"/></svg> Gudang Prompt Pribadi <span class="pm-badge">Akun</span></button>
<button class="pm-menu" data-view="galeri"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg> Galeri Kreator</button>
<h5>Akun</h5>
<button class="pm-menu" data-view="profil"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c1-4 4-6 7.5-6s6.5 2 7.5 6"/></svg> Profil Saya</button>
<button class="pm-menu" data-view="afiliasi"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Kreator &amp; Afiliasi</button>
<button class="pm-menu" data-view="topup"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg> Top up &amp; Langganan</button>
<button class="pm-menu" data-view="harga"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.1" fill="currentColor" stroke="none"/></svg> Daftar Harga Model</button>
<button class="pm-menu" data-view="downloader"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 4v11"/><path d="m6.5 10.5 5.5 5.5 5.5-5.5"/><path d="M4 21h16"/></svg> Video Downloader</button>
<button class="pm-menu" data-view="kalodata"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 4h2l2.4 12.2A2 2 0 0 0 9.4 18h8.9a2 2 0 0 0 2-1.6L22 8H6"/><circle cx="10" cy="21" r="1"/><circle cx="18" cy="21" r="1"/></svg> Kalodata <span class="pm-badge">Coming Soon</span></button>
<button class="pm-menu" data-view="support"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 13a8 8 0 0 1 16 0"/><path d="M3 16a2 2 0 0 1 2-2h1v6H5a2 2 0 0 1-2-2zM21 16a2 2 0 0 0-2-2h-1v6h1a2 2 0 0 0 2-2z"/><path d="M18 20a3 3 0 0 1-3 2h-2"/></svg> Bantuan &amp; Tiket</button>
<button class="pm-menu" data-view="devapi"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m8 6-5 6 5 6M16 6l5 6-5 6"/></svg> Developer API</button>
<div class="pm-profil" id="pmSideProfil" role="button" tabindex="0" title="Buka halaman Profil Saya" style="cursor:pointer"><span class="pm-avatar" id="pmSideAvatar">P</span><span style="min-width:0"><b id="pmProfilNama">Kreator PIN MEDIA</b><br><span id="pmProfilEmail" style="font-size:.75rem"></span></span></div>
<a class="pm-menu" href="#beranda" data-ke-landing style="text-decoration:none"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 12H5"/><path d="m11 6-6 6 6 6"/></svg> Kembali ke landing</a>
<button class="pm-menu" id="pmKeluar"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 21H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/></svg> Log out</button>
</nav>

<div class="pm-main">
<div data-panel="dashboard" data-page="dashboard" role="region" aria-label="Halaman Dashboard">
<div class="pm-dash-hero"><div style="display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start;justify-content:space-between">
<div><p class="pm-dash-kicker">Dashboard Kreator</p><h3>Selamat datang kembali<span id="pmSapaNama"></span></h3>
<p class="pm-sub" style="max-width:36em">Semua alat kreasi dan katalog model ada di sini. Kredit khusus generate, poin hanya dari referral &amp; royalti marketplace; generate tidak memberi poin — 1 kredit = Rp1, 1 poin = Rp1.</p></div>
<span id="pmDashBadge" style="border:1px solid #2c2619;background:#16130e;border-radius:999px;padding:6px 14px;font-size:.75rem;font-weight:600;color:#a89e8a">Katalog model · diperbarui otomatis</span>
</div>
<div class="pm-grid pm-dash-stats">
<div class="pm-card"><small style="color:#a89e8a;font-weight:600"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Saldo kredit</small><div class="pm-angka" id="pmDashKredit">-</div><small style="color:#a89e8a">kredit · khusus generate</small><br><button class="pm-link" data-goto="topup" style="background:none;border:0;cursor:pointer;font:inherit;padding:6px 0 0">Top up kredit</button></div>
<div class="pm-card"><small style="color:#a89e8a;font-weight:600"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Saldo poin</small><div class="pm-angka" id="pmDashPoin">-</div><small style="color:#a89e8a">poin · 1 poin = Rp1</small><br><button class="pm-link" data-goto="afiliasi" style="background:none;border:0;cursor:pointer;font:inherit;padding:6px 0 0">Tukar / cairkan</button></div>
<div class="pm-card"><small style="color:#a89e8a;font-weight:600"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg> Total karya</small><div class="pm-angka" id="pmDashKarya">-</div><small style="color:#a89e8a">karya berhasil web + bot</small></div>
<div class="pm-card"><small style="color:#a89e8a;font-weight:600"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="4" y="9" width="16" height="11" rx="3"/><path d="M12 9V5"/><circle cx="12" cy="3.8" r="1.2"/><circle cx="9" cy="14" r="1" fill="currentColor" stroke="none"/><circle cx="15" cy="14" r="1" fill="currentColor" stroke="none"/><path d="M2.5 13v3M21.5 13v3"/></svg> Jumlah model</small><div class="pm-angka" id="pmDashModel">-</div><small style="color:#a89e8a">model · katalog PIN MEDIA</small></div>
</div>
</div>
<div class="pm-section-head"><div><h4><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg> Aksi cepat</h4><p>Mulai dari alat yang paling sering dipakai.</p></div></div>
<div class="pm-quick" aria-label="Aksi cepat dashboard"><button type="button" data-studio-jenis="video"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/><path d="m10.5 13.2 4 2.3-4 2.3z"/></svg></span><span><b>Buat Video</b><br><small>Video AI dari prompt</small></span></button><button type="button" data-studio-jenis="gambar"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg></span><span><b>Buat Gambar</b><br><small>Gambar AI berkualitas</small></span></button><button type="button" data-goto="karakter"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M3.5 20c.6-3.2 2.8-5 5.5-5 1.1 0 2.1.3 3 1"/><path d="m14.5 13.5 5-5 2 2-5 5-2.6.6z"/></svg></span><span><b>Karakter AI</b><br><small>Wajah konsisten</small></span></button><button type="button" data-goto="prompt"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg></span><span><b>Prompt AI</b><br><small>Ide jadi prompt siap</small></span></button><button type="button" data-goto="faceless"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16v6c0 5-3.6 8.5-8 8.5S4 16 4 11z"/><circle cx="8.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><circle cx="15.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><path d="M9.5 15.5c.8.7 4.2.7 5 0"/></svg></span><span><b>Video Faceless</b><br><small>Konten tanpa wajah</small></span></button><button type="button" data-goto="motion"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 9c3-5 6 5 9 0s6 5 9 0"/><path d="M3 16c3-5 6 5 9 0s6 5 9 0"/></svg></span><span><b>Motion Grafis</b><br><small>Gerak & animasi teks</small></span></button><button type="button" data-goto="aset"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg></span><span><b>Aset Saya</b><br><small>Hasil siap unduh</small></span></button><button type="button" data-goto="topup"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg></span><span><b>Top Up</b><br><small>Isi kredit studio</small></span></button></div>
<div class="pm-card">
<h4 style="margin:0 0 12px"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg> Buat karya baru</h4>
<textarea id="pmCepatPrompt" class="pm-input" rows="2" placeholder="Jelaskan karya yang mau dibuat…" aria-label="Tulis prompt untuk karya baru"></textarea>
<div class="pm-row" style="margin-bottom:0"><button class="pm-btn" id="pmCepatBuat">Buat sekarang</button><span style="color:#a89e8a;font-size:.9rem">Prompt terbawa ke Studio Kreasi, harga model terlihat sebelum generate.</span></div>
</div>
<div class="pm-section-head"><div><h4><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/></svg> Model populer</h4><p>Model pilihan dengan ikon brand asli dan harga kredit transparan.</p></div><button class="pm-link" data-goto="harga" style="background:none;border:0;cursor:pointer;font:inherit">Semua model</button></div>
<div class="pm-grid" id="pmDashPopuler" style="margin-top:12px"><p class="pm-sub">Memuat model…</p></div>
<div class="pm-section-head"><div><h4><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg> Semua alat</h4><p>Fitur kreasi, akun, dan katalog dalam satu studio.</p></div></div>
<div class="pm-grid"><button class="pm-model" data-goto="studio" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/></svg></span><br><b>Studio Kreasi</b><br><small style="color:#a89e8a">Generate video & gambar</small></button><button class="pm-model" data-goto="karakter" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M3.5 20c.6-3.2 2.8-5 5.5-5 1.1 0 2.1.3 3 1"/><path d="m14.5 13.5 5-5 2 2-5 5-2.6.6z"/></svg></span><br><b>Studio Karakter</b><br><small style="color:#a89e8a">Karakter konsisten</small></button><button class="pm-model" data-goto="prompt" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg></span><br><b>Buat Prompt AI</b><br><small style="color:#a89e8a">Ide jadi prompt siap</small></button><button class="pm-model" data-goto="faceless" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16v6c0 5-3.6 8.5-8 8.5S4 16 4 11z"/><circle cx="8.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><circle cx="15.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><path d="M9.5 15.5c.8.7 4.2.7 5 0"/></svg></span><br><b>Video Faceless</b><br><small style="color:#a89e8a">Konten tanpa wajah</small></button><button class="pm-model" data-goto="gudang" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 4a2 2 0 0 1 2-2h13v18H7a2 2 0 0 0-2 2z"/><path d="M5 20a2 2 0 0 1 2-2h13"/></svg></span><br><b>Prompt Tool</b><br><small style="color:#a89e8a">Prompt gambar, video &amp; naskah gratis</small></button><button class="pm-model" data-goto="riwayat" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg></span><br><b>Riwayat</b><br><small style="color:#a89e8a">Semua generate kamu</small></button><button class="pm-model" data-goto="aset" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg></span><br><b>Aset Saya</b><br><small style="color:#a89e8a">Hasil siap unduh</small></button><button class="pm-model" data-goto="afiliasi" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg></span><br><b>Kreator & Afiliasi</b><br><small style="color:#a89e8a">Poin & referral</small></button><button class="pm-model" data-goto="topup" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg></span><br><b>Top up & Langganan</b><br><small style="color:#a89e8a">Isi kredit & paket</small></button><button class="pm-model" data-goto="harga" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.1" fill="currentColor" stroke="none"/></svg></span><br><b>Daftar Harga Model</b><br><small style="color:#a89e8a">Harga semua model</small></button><button class="pm-model" data-goto="galeri" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg></span><br><b>Galeri Kreator</b><br><small style="color:#a89e8a">Karya kreator PIN MEDIA</small></button><button class="pm-model" data-goto="devapi" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m8 6-5 6 5 6M16 6l5 6-5 6"/></svg></span><br><b>Developer API</b><br><small style="color:#a89e8a">API key, model, saldo, generate, status</small></button></div>

<div class="pm-promo">
<p class="pm-dash-kicker">Promo Paket Bulanan</p>
<h4>Kredit lebih banyak untuk kreator aktif</h4>
<p>Paket bulanan aktif lewat invoice manual terverifikasi. Top up kredit tetap bisa dipakai tanpa langganan wajib — 1 kredit = Rp1.</p>
<div class="pm-paket">
<button type="button" data-goto="topup"><span><small>Standar</small><b>Rp75.000</b><span>75.750 kredit / bulan</span></span><span>›</span></button>
<button type="button" class="populer" data-goto="topup"><span><small>Pro · Populer</small><b>Rp299.000</b><span>308.000 kredit / bulan</span></span><span>›</span></button>
<button type="button" data-goto="topup"><span><small>Ultra</small><b>Rp500.000</b><span>530.000 kredit / bulan</span></span><span>›</span></button>
</div>
<div class="pm-row" style="margin-bottom:0"><button type="button" class="pm-btn" data-goto="topup">Lihat Top Up &amp; Paket</button><span style="color:#a89e8a;font-size:.88rem">Invoice manual jelas; QRIS otomatis belum aktif.</span></div>
</div>
<div class="pm-dash-bawah">
<div><div style="display:flex;align-items:center;justify-content:space-between"><h4 style="margin:0"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg> Karya terbarumu</h4><button class="pm-link" data-goto="aset" style="background:none;border:0;cursor:pointer;font:inherit">Lihat semua aset</button></div><div id="pmDashKaryaList" style="margin-top:12px">Memuat...</div></div>
<div><div style="display:flex;align-items:center;justify-content:space-between"><h4 style="margin:0"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg> Aktivitas terakhir</h4><button class="pm-link" data-goto="riwayat" style="background:none;border:0;cursor:pointer;font:inherit">Lihat riwayat</button></div><div id="pmDashAktivitas" class="pm-dash-aktivitas" style="margin-top:12px">Memuat...</div></div>
</div>
</div>

<div data-panel="studio" data-page="studio-kreasi" role="region" aria-label="Halaman Studio Kreasi" style="display:none">
<div class="pm-simple-head">
<div><h3>Studio Kreasi</h3><p>Tulis prompt, pilih model, generate. Harga terlihat sebelum mulai.</p></div>
<span class="pm-studio-saldo"><span id="pmStudioSaldo">-</span> kredit</span>
</div>
<div class="pm-studio-tabs" role="tablist" aria-label="Jenis kreasi">
<button type="button" class="aktif" data-studio-tab="gambar" role="tab">Gambar<small id="pmJumlahGambar">… model</small></button>
<button type="button" data-studio-tab="video" role="tab">Video<small id="pmJumlahVideo">… model</small></button>
<button type="button" data-studio-tab="motion" role="tab">Motion<small id="pmJumlahMotion">… model</small></button>
<button type="button" data-studio-tab="musik" role="tab">Audio<small id="pmJumlahAudio">… model</small></button>
</div>
<div class="pm-studio-dua">
<div class="pm-simple-panel">
<div class="pm-simple-seksi">
<div class="pm-simple-label"><b>Prompt</b><span><button type="button" class="pm-link" data-goto="gudang" style="background:none;border:0;cursor:pointer;font:inherit;padding:0">Prompt Tool</button> · <span id="pmPromptHitung">0 / 5.000</span></span></div>
<textarea id="pmPrompt" class="pm-input" rows="4" maxlength="5000" placeholder="Deskripsikan hasil yang ingin dibuat…"></textarea>
</div>
<div class="pm-simple-seksi" id="pmAudioExtra" style="display:none">
<div class="pm-simple-label"><b>Musik</b><span>Judul, gaya &amp; vokal ikut disusun ke prompt</span></div>
<div class="pm-audio-extra">
<div class="pm-chip-row" role="group" aria-label="Mode musik">
<button type="button" class="pm-chip aktif" data-audio-mode="simple">Simple</button>
<button type="button" class="pm-chip" data-audio-mode="custom">Custom (lirik di prompt)</button></div>
<div class="pm-simple-opsi" style="grid-template-columns:1fr 1fr">
<div class="pm-opsi"><label for="pmAudioJudul">Judul lagu</label><input id="pmAudioJudul" class="pm-input" maxlength="120" placeholder="mis. Senja di Kudus"></div>
<div class="pm-opsi"><label for="pmAudioGaya">Gaya musik</label><input id="pmAudioGaya" class="pm-input" maxlength="160" placeholder="mis. pop akustik hangat"></div></div>
<div class="pm-chip-row" role="group" aria-label="Jenis vokal">
<button type="button" class="pm-chip aktif" data-audio-vokal="Wanita">Vokal Wanita</button>
<button type="button" class="pm-chip" data-audio-vokal="Pria">Vokal Pria</button>
<button type="button" class="pm-chip" data-audio-vokal="Instrumental">Instrumental</button>
<button type="button" class="pm-chip" data-audio-acak>Acak ide</button></div>
</div></div>
<div class="pm-simple-seksi">
<div class="pm-simple-label"><b>Model</b><span>Ketuk untuk ganti</span></div>
<div class="pm-filter-model" role="group" aria-label="Filter kelas model">
<button type="button" class="pm-chip aktif" data-studio-tier="semua">Semua</button>
<button type="button" class="pm-chip" data-studio-tier="standar">Ekonomis</button>
<button type="button" class="pm-chip" data-studio-tier="premium">Premium</button>
<input id="pmModelCariForm" class="pm-input" type="search" placeholder="Cari model AI…" aria-label="Cari model">
<button type="button" class="pm-btn2 pm-galeri-model-btn" id="pmGaleriModelBtn">Galeri Model</button></div>
<button type="button" class="pm-model-picker" id="pmModelPicker" aria-haspopup="dialog" aria-controls="pmModelPopup">
<span id="pmPickerIkon"></span>
<span><b><span id="pmPickerNama">Memuat model…</span><span class="pm-tier-badge" id="pmPickerTier">Ekonomis</span></b>
<small id="pmPickerMeta">Ketuk untuk memilih model</small></span>
<span class="pm-picker-kanan"><span class="pm-picker-harga" id="pmPickerHarga">-</span><span class="pm-picker-ubah">Ganti ›</span></span>
</button>
<p id="pmModelDeskripsi" class="pm-sub"></p>
</div>
<div class="pm-simple-seksi">
<div class="pm-simple-label"><b>Mode</b></div>
<div id="pmModePilihan" class="pm-chip-row"></div>
<div id="pmUploadBox" class="pm-simple-ref">
<div id="pmDropFoto">
<div class="pm-simple-ref-head"><b>Referensi foto</b><span id="pmFotoAturan"></span></div>
<div id="pmFotoList" class="pm-slot-grid"></div>
<div class="pm-sumber-baris"><button type="button" data-sumber="image">Upload foto</button><button type="button" data-sumber-aset="image">Dari Aset Saya</button><button type="button" data-sumber-url="image">Dari URL</button></div>
<input id="pmFileFoto" type="file" accept="image/jpeg,image/png,image/webp" style="display:none">
</div>
<div id="pmDropVideo" style="display:none">
<div class="pm-simple-ref-head"><b>Referensi video</b><span>MP4/MOV/WEBM maks 100 MB</span></div>
<div id="pmVideoList" class="pm-media-slot" style="margin-top:0"></div><div id="pmStudioUploadVideoAnim"></div>
<div class="pm-sumber-baris"><button type="button" data-sumber="video">Upload video</button><button type="button" data-sumber-aset="video">Dari Aset Saya</button><button type="button" data-sumber-url="video">URL / link TikTok</button></div>
<label style="display:block;margin-top:8px">Potong video — mulai dari detik<input id="pmVideoStart" class="pm-input" type="number" min="0" max="3600" step="1" placeholder="0 = dari awal"></label>
<input id="pmFileVideo" type="file" accept="video/mp4,video/quicktime,video/webm" style="display:none">
</div>
<div id="pmDropAudio" style="display:none">
<div class="pm-simple-ref-head"><b>Referensi audio</b><span>MP3/WAV/M4A/OGG maks 30 MB</span></div>
<div id="pmAudioList" class="pm-media-slot" style="margin-top:0"></div>
<div class="pm-sumber-baris"><button type="button" data-sumber="audio">Upload audio</button><button type="button" data-sumber-aset="audio">Dari Aset Saya</button><button type="button" data-sumber-url="audio">Dari URL</button></div>
<label style="display:block;margin-top:8px">Potong audio — mulai dari detik<input id="pmAudioStart" class="pm-input" type="number" min="0" max="3600" step="1" placeholder="0 = dari awal"></label>
<input id="pmFileAudio" type="file" accept="audio/mpeg,audio/wav,audio/mp4,audio/ogg" style="display:none">
</div>
</div>
</div>
<div class="pm-simple-seksi">
<div class="pm-simple-label"><b>Pengaturan</b></div>
<div class="pm-simple-opsi">
<div class="pm-opsi"><label for="pmRasio">Rasio</label><select id="pmRasio" class="pm-input"></select></div>
<div class="pm-opsi" id="pmDurasiBox"><label for="pmDurasi">Durasi</label><select id="pmDurasi" class="pm-input"></select></div>
<div class="pm-opsi" id="pmResolusiBox"><label for="pmResolusi">Resolusi</label><select id="pmResolusi" class="pm-input"></select></div>
<div class="pm-opsi"><label for="pmJumlah">Jumlah</label><select id="pmJumlah" class="pm-input"><option value="1">1 hasil</option><option value="2">2 hasil</option><option value="3">3 hasil</option><option value="4">4 hasil</option></select></div>
</div>
<div class="pm-simple-telegram">
<span><b>Kirim hasil ke Telegram</b><small id="pmTelegramStatus">Hasil selesai dikirim ke bot PIN MEDIA AI.</small></span>
<label class="pm-switch" aria-label="Kirim hasil ke Telegram"><input type="checkbox" id="pmKirimTelegram"><i></i></label>
</div>
</div>
<div class="pm-simple-seksi">
<div class="pm-simple-generate">
<div class="pm-simple-harga"><small>Biaya Render</small><b id="pmBiaya">-</b> <span>kredit</span></div>
<button id="pmGen" class="pm-btn">Generate</button>
</div>
<p id="pmBiayaRinci" style="color:#a89e8a"></p>
<p id="pmStatus"></p>
</div>
</div>
<div class="pm-studio-kanan">
<div class="pm-hasil-panel">
<div class="pm-simple-label" style="margin-bottom:12px"><b>Hasil Render</b><span>Masuk Riwayat &amp; Aset Saya</span></div>
<div id="pmHasil" class="pm-hasil">Hasil generate tampil di sini. Kredit kembali otomatis bila gagal.</div>
<div id="pmHasilMeta"></div>
<div id="pmHasilAksi" class="pm-aksi-hasil"></div>
</div>
<div class="pm-riwayat-render">
<div class="pm-riwayat-head"><h4>Riwayat Hasil Render <small id="pmRiwayatRenderJumlah" style="color:#a89e8a"></small></h4>
<span style="display:flex;gap:8px"><button type="button" class="pm-btn2" id="pmRiwayatRenderSegarkan" style="padding:7px 12px;font-size:.8rem">Segarkan</button>
<button type="button" class="pm-btn2" data-goto="aset" style="padding:7px 12px;font-size:.8rem">Buka Aset Saya</button></span></div>
<div class="pm-riwayat-filter" role="group" aria-label="Filter riwayat render">
<button type="button" class="pm-chip aktif" data-render-filter="semua">Semua</button>
<button type="button" class="pm-chip" data-render-filter="video">Video</button>
<button type="button" class="pm-chip" data-render-filter="gambar">Gambar</button>
<button type="button" class="pm-chip" data-render-filter="musik">Audio</button></div>
<div id="pmRiwayatRender">Memuat…</div>
</div>
</div>
</div>
<div class="pm-model-popup" id="pmModelPopup" role="dialog" aria-modal="true" aria-labelledby="pmPopupJudul" aria-hidden="true">
<div class="pm-model-sheet">
<div class="pm-model-sheet-head"><div><h4 id="pmPopupJudul">Pilih Model AI</h4><p id="pmPopupSub">Model katalog PIN MEDIA yang benar-benar bisa digenerate.</p></div>
<button type="button" class="pm-popup-tutup" id="pmPopupTutup" aria-label="Tutup pilihan model">×</button></div>
<div class="pm-tier-tabs" role="tablist" aria-label="Kelas model" style="grid-template-columns:1fr 1fr 1fr">
<button type="button" data-studio-tier="semua" role="tab">Semua<small id="pmJumlahSemua">… model</small></button>
<button type="button" data-studio-tier="standar" role="tab">Ekonomis<small id="pmJumlahEkonomis">… model</small></button>
<button type="button" data-studio-tier="premium" role="tab">Premium<small id="pmJumlahPremium">… model</small></button>
</div>
<input id="pmModelCari" class="pm-input" type="search" placeholder="Cari model…" aria-label="Cari model" style="margin-bottom:12px">
<div id="pmModels" class="pm-model-list"></div>
</div>
</div>
<div class="pm-model-popup" id="pmSumberPopup" role="dialog" aria-modal="true" aria-labelledby="pmSumberJudul" aria-hidden="true">
<div class="pm-model-sheet">
<div class="pm-model-sheet-head"><div><h4 id="pmSumberJudul">Pilih Referensi</h4><p id="pmSumberSub">Upload lokal, ambil dari Aset Saya, atau tempel URL milikmu/berizin.</p></div>
<button type="button" class="pm-popup-tutup" id="pmSumberTutup" aria-label="Tutup pilihan referensi">×</button></div>
<div class="pm-sumber-baris" style="margin:14px 0">
<button type="button" id="pmSumberUpload">Upload lokal</button>
<button type="button" id="pmSumberAsetBtn">Dari Aset Saya</button>
<button type="button" id="pmSumberUrlBtn">Dari URL</button></div>
<div id="pmSumberAset" class="pm-sumber-list"></div>
<div id="pmSumberUrlBox" style="display:none">
<input id="pmSumberUrl" class="pm-input" type="url" maxlength="2048" placeholder="https://… link media / TikTok / Reels" title="File media langsung atau link TikTok/Reels publik. YouTube sementara tidak tersedia.">
<label style="display:flex;gap:9px;align-items:flex-start;margin:12px 0;font-size:.84rem;line-height:1.5"><input type="checkbox" id="pmSumberHak" style="margin-top:3px"> <span>Ini konten milik saya atau saya punya izin/hak memakainya sebagai referensi. Konten privat, DRM, dan paywall tidak dilewati.</span></label>
<button type="button" class="pm-btn" id="pmSumberUrlAmbil" style="width:100%">Ambil dari URL</button>
</div>
<div id="pmSumberUploadVideoAnim"></div><p id="pmSumberStatus" class="pm-sub" style="margin:12px 0 0"></p>
</div>
</div>
</div>
<div data-panel="karakter" data-page="studio-karakter" role="region" aria-label="Halaman Studio Karakter" style="display:none">
<div class="pm-kar-hero">
<p class="pm-dash-kicker">Studio Karakter</p>
<h3>Karakter yang sama, di setiap karya.</h3>
</div>
<div class="pm-kar-tools" role="tablist" aria-label="Alat Studio Karakter">
<button type="button" data-kar-tool="pembuat">Pembuat Karakter</button>
<button type="button" data-kar-tool="face_swap">Face Swap</button>
<button type="button" data-kar-tool="outfit_swap">Ganti Busana (Outfit)</button>
<button type="button" data-kar-tool="background_swap">Ganti Latar</button>
<button type="button" data-kar-tool="pose_swap">Pose Frame Swap</button>
</div>
<div class="pm-studio-card" id="pmKarPembuat">
<div class="pm-row" style="margin:0 0 4px;align-items:center">
<h4 style="margin:0">Pembuat Karakter</h4>
<span id="pmKarGembokInfo" style="color:#a89e8a;font-weight:700;font-size:.82rem"></span>
</div>
<p class="pm-sub" style="margin:0 0 12px">Ketuk kategori, pilih dari popup atau tulis custom. Gembok = tidak ikut acak.</p>
<div id="pmKarKategori" class="pm-kar-kat-grid">Memuat kategori…</div>
<div id="pmKarRingkasan" class="pm-kar-ringkasan" aria-label="Ringkasan pilihan"></div>
<div class="pm-row" style="margin-top:10px;align-items:center">
<div class="pm-kar-rasio" id="pmKarRasioCepat" aria-label="Rasio gambar">
<button type="button" data-kar-rasio="9:16">9:16</button>
<button type="button" data-kar-rasio="3:4">3:4</button>
<button type="button" data-kar-rasio="1:1">1:1</button>
<button type="button" data-kar-rasio="16:9">16:9</button>
</div>
<button class="pm-btn2" id="pmKarRemix" type="button">Auto-Remix</button>
<button class="pm-btn2" id="pmKarReset" type="button">Reset</button>
</div>
<p id="pmKarStatus" style="line-height:1.6;margin:8px 0 0"></p>
</div>
<details class="pm-kar-lipat" id="pmKarSayaDetails">
<summary><span>Karakter Saya<small>Pilih karakter tersimpan untuk sheet, variasi &amp; swap</small></span></summary>
<div class="pm-kar-lipat-isi"><div id="pmKarList" class="pm-kar-grid">Memuat…</div></div>
</details>
<div class="pm-studio-card" id="pmKarDetail">
<div id="pmKarDetailIsi"></div>
<div class="pm-upload" id="pmKarDropKedua" style="margin-top:12px;display:none">
<b style="color:#f3ecdd" id="pmKarLabelKedua">Foto kedua</b><br>
<span id="pmKarAturanKedua">Upload foto kedua untuk aksi swap.</span><br>
<label class="pm-btn2" for="pmKarFileKedua" style="display:inline-block;margin-top:12px;cursor:pointer">Pilih foto kedua</label>
<input id="pmKarFileKedua" type="file" accept="image/jpeg,image/png,image/webp">
<div id="pmKarFotoKeduaList" class="pm-upload-list"></div>
</div>
<h4 style="margin:16px 0 10px">Model gambar</h4>
<div id="pmKarModel" class="pm-kar-model"></div>
<div class="pm-opsi-grid" style="margin-top:12px">
<div class="pm-opsi"><label for="pmKarRasio">Rasio</label><select id="pmKarRasio" class="pm-input">
<option>3:4</option><option>9:16</option><option>1:1</option><option>16:9</option><option>4:3</option>
</select></div>
<div class="pm-opsi"><label for="pmKarResolusi">Resolusi</label><select id="pmKarResolusi" class="pm-input"></select></div>
<div class="pm-opsi"><label for="pmKarJumlah">Jumlah hasil</label><select id="pmKarJumlah" class="pm-input">
<option value="1">1 hasil</option><option value="2">2 hasil</option><option value="3">3 hasil</option><option value="4">4 hasil</option>
</select></div>
</div>
<div class="pm-estimasi" style="margin-top:14px">
<small style="color:#a89e8a;font-weight:800;letter-spacing:.1em;text-transform:uppercase">Estimasi biaya</small><br>
<b id="pmKarBiaya">-</b> <span style="color:#a89e8a">kredit</span>
<p id="pmKarBiayaRinci" style="color:#a89e8a;line-height:1.55;margin:6px 0 0"></p>
<p style="color:#a89e8a;line-height:1.55;margin:6px 0 0">Saldo kamu <b id="pmKarSaldo" style="font-family:inherit;font-size:1rem;color:#f3ecdd">-</b> kredit.</p>
</div>
<button class="pm-btn" id="pmKarGenerate" type="button" style="width:100%;margin-top:12px">Generate Karakter</button>
<p id="pmKarGenStatus" style="line-height:1.6"></p><div id="pmKarProses"></div>
<div class="pm-row" id="pmKarPakaiRow">
<button class="pm-btn2" id="pmKarPakaiGambar" type="button">Pakai ke Studio Gambar</button>
<button class="pm-btn2" id="pmKarPakaiVideo" type="button">Pakai ke Studio Video</button>
<button class="pm-btn2" id="pmKarPakaiMotion" type="button">Pakai ke Motion</button>
</div>
</div>
<details class="pm-kar-lipat" id="pmKarFormDetails">
<summary><span>Simpan sebagai karakter<small>Opsional: upload foto &amp; identitas agar bisa dipakai ulang</small></span></summary>
<div class="pm-kar-lipat-isi">
<div class="pm-upload" id="pmKarDrop">
<b style="color:#f3ecdd">Upload foto karakter</b><br>
<span>Foto wajah/badan jelas, JPG/PNG/WEBP maks 20 MB. Pakai foto milikmu atau yang kamu punya izinnya.</span><br>
<label class="pm-btn2" for="pmKarFile" style="display:inline-block;margin-top:12px;cursor:pointer">Pilih foto karakter</label>
<input id="pmKarFile" type="file" accept="image/jpeg,image/png,image/webp">
<div id="pmKarFotoList" class="pm-upload-list"></div>
</div>
<div class="pm-kar-form" style="margin-top:14px">
<label>Nama karakter<input id="pmKarNama" class="pm-input" maxlength="80" placeholder="Mis. Nara, barista muda"></label>
<label>Peran / profesi<input id="pmKarPeran" class="pm-input" maxlength="160" placeholder="Mis. barista, presenter, model hijab"></label>
<label>Ciri identitas (wajib konsisten)<textarea id="pmKarCiri" class="pm-input" rows="3" maxlength="600" placeholder="Wajah, kulit, hijab, ciri khas…"></textarea></label>
<div class="pm-opsi-grid">
<label>Gaya visual<input id="pmKarGaya" class="pm-input" maxlength="240" placeholder="Fotorealistik, editorial, anime…"></label>
<label>Outfit khas<input id="pmKarOutfitAwal" class="pm-input" maxlength="300" placeholder="Blazer krem, kemeja putih…"></label>
</div>
<label>Latar khas<input id="pmKarSuasana" class="pm-input" maxlength="300" placeholder="Kafe hangat, cahaya sore"></label>
<label>Prompt identitas (opsional, kosong = disusun otomatis)<textarea id="pmKarPrompt" class="pm-input" rows="3" maxlength="2000" placeholder="Identitas lengkap untuk generate…"></textarea></label>
</div>
<div class="pm-row" style="margin-top:14px">
<button class="pm-btn" id="pmKarSimpan" type="button">Simpan Karakter</button>
<button class="pm-btn2" id="pmKarBaru" type="button">Karakter Baru</button>
</div>
</div>
</details>
<details class="pm-kar-lipat" id="pmKarLanjutanDetails">
<summary><span>Sheet, variasi &amp; swap lanjutan<small>Character sheet, pose, ekspresi, outfit, latar</small></span></summary>
<div class="pm-kar-lipat-isi">
<div id="pmKarAksi" class="pm-kar-aksi"></div>
<div class="pm-kar-form" style="margin-top:14px">
<div class="pm-opsi-grid">
<label>Pose<select id="pmKarPose" class="pm-input">
<option>Berdiri percaya diri, satu tangan di pinggang</option>
<option>Duduk santai menatap kamera</option>
<option>Berjalan ke arah kamera</option>
<option>Memegang produk dengan dua tangan</option>
<option>Pose editorial fashion</option>
<option>Melambai ramah ke kamera</option>
</select></label>
<label>Ekspresi<select id="pmKarEkspresi" class="pm-input">
<option>Senyum hangat percaya diri</option>
<option>Tertawa lepas ceria</option>
<option>Tenang berwibawa</option>
<option>Terkejut kagum</option>
<option>Serius fokus</option>
<option>Senyum tipis manis</option>
</select></label>
</div>
<label>Outfit variasi<input id="pmKarOutfit" class="pm-input" maxlength="300" placeholder="Mis. dress sage / blazer navy…"></label>
<label>Latar variasi<input id="pmKarLatar" class="pm-input" maxlength="300" placeholder="Mis. rooftop senja, studio putih, pantai…"></label>
<label>Prompt tambahan<input id="pmKarTambahan" class="pm-input" maxlength="1000" placeholder="Detail tambahan hasil ini…"></label>
</div>
</div>
</details>
<div class="pm-studio-card">
<h4>Hasil karakter</h4>
<div id="pmKarHasil" class="pm-kar-aset"><p class="pm-sub">Belum ada hasil karakter.</p></div>
</div>
</div>


<div class="pm-model-popup" id="pmKarPopup" role="dialog" aria-modal="true" aria-labelledby="pmKarPopupJudul">
<div class="pm-model-sheet">
<div class="pm-model-sheet-head"><div><h4 id="pmKarPopupJudul">Pilih kategori</h4><p id="pmKarPopupSub">Pilih satu, atau tulis custom di bawah.</p></div>
<button type="button" class="pm-popup-tutup" id="pmKarPopupTutup" aria-label="Tutup popup kategori">×</button></div>
<div id="pmKarPopupOpsi" class="pm-kar-popup-opsi" style="margin-top:16px"></div>
<div class="pm-kar-form" style="margin-top:14px">
<label>Custom (menggantikan pilihan)<input id="pmKarPopupCustom" class="pm-input" maxlength="120" placeholder="Tulis sendiri untuk kategori ini…"></label>
</div>
<div class="pm-row" style="margin-top:14px">
<button class="pm-btn" id="pmKarPopupPakai" type="button">Pakai Custom</button>
<button class="pm-btn2" id="pmKarPopupReset" type="button">Reset Kategori Ini</button>
<button class="pm-btn2" id="pmKarPopupGembok" type="button">Gembok Anti-Acak</button>
</div>
</div>
</div>
<div data-panel="riwayat" data-page="riwayat" role="region" aria-label="Halaman Riwayat" style="display:none">
<h3>Riwayat</h3><p class="pm-sub">Semua generate web + bot, terbaru di atas. Hasil yang sudah tersalin memakai storage PIN MEDIA.</p>
<div class="pm-toolbar">
<input id="pmRiwayatCari" class="pm-input" type="search" placeholder="Cari model atau prompt…">
<select id="pmRiwayatJenis" class="pm-input"><option value="semua">Semua jenis</option><option value="video">Video</option><option value="gambar">Gambar</option><option value="musik">Musik</option></select>
<select id="pmRiwayatStatus" class="pm-input"><option value="semua">Semua status</option><option value="succeeded">Berhasil</option><option value="processing">Proses</option><option value="dibuat">Antre</option><option value="failed">Gagal</option></select>
<select id="pmRiwayatUrut" class="pm-input"><option value="baru">Terbaru</option><option value="lama">Terlama</option><option value="mahal">Kredit terbesar</option><option value="murah">Kredit terkecil</option></select>
</div>
<div id="pmRiwayat">Memuat...</div>
</div>

<div data-panel="aset" data-page="aset-saya" role="region" aria-label="Halaman Aset Saya" style="display:none">
<h3>Aset Saya</h3><p class="pm-sub">Hasil berhasil, unduhan langsung, simpan favorit, posting ke galeri, dan salinan storage PIN MEDIA sesuai kuota paket.</p>
<div class="pm-toolbar">
<input id="pmAsetCari" class="pm-input" type="search" placeholder="Cari model atau prompt…">
<select id="pmAsetJenis" class="pm-input"><option value="semua">Semua jenis</option><option value="video">Video</option><option value="gambar">Gambar</option><option value="musik">Musik</option></select>
<select id="pmAsetFilter" class="pm-input"><option value="semua">Semua aset</option><option value="disimpan">Disimpan</option></select>
<select id="pmAsetUrut" class="pm-input"><option value="baru">Terbaru</option><option value="lama">Terlama</option><option value="mahal">Kredit terbesar</option><option value="murah">Kredit terkecil</option></select>
</div>
<div id="pmAset">Memuat...</div>
</div>

<div data-panel="posting" data-page="posting-karya" role="region" aria-label="Halaman Posting Karya" style="display:none">
<h3>Posting Karya</h3><p class="pm-sub">Publikasikan karya berhasil ke Galeri Kreator. Kamu bisa menjadwalkan posting galeri sampai 30 hari.</p>
<div class="pm-card"><label>Pilih karya<select id="pmPostingPilih" class="pm-input"></select></label>
<input id="pmPostingJudul" class="pm-input" maxlength="120" placeholder="Judul karya">
<textarea id="pmPostingCaption" class="pm-input" rows="3" maxlength="1000" placeholder="Caption, cerita proses, hashtag…"></textarea>
<div class="pm-tool-grid"><label>Akses formula<select id="pmPostingAkses" class="pm-input"><option value="0">Gratis — prompt terbuka</option><option value="berbayar">Berbayar — prompt terkunci</option></select></label>
<label>Harga formula (kredit)<input id="pmPostingHarga" class="pm-input" type="number" min="100" max="1000000" step="10" value="1000" disabled></label>
<label>Kategori formula<select id="pmPostingKategori" class="pm-input"><option value="affiliate">Affiliate Produk</option><option value="reguler">Konten Reguler</option><option value="karakter">Karakter</option><option value="motion">Motion Control</option><option value="produk">Produk</option><option value="edukasi">Edukasi</option><option value="lainnya">Lainnya</option></select></label></div>
<p class="pm-sub" id="pmPostingRoyalty">Formula gratis: prompt dan panduan terbuka untuk semua. Formula berbayar: pembeli membayar kredit untuk unlock; kreator menerima <b>80% sebagai poin</b>, PIN MEDIA 20%.</p>
<textarea id="pmPostingFormula" class="pm-input" rows="4" maxlength="5000" placeholder="Prompt/formula (kosong = prompt karya ini)"></textarea>
<label>Bahan media asli template (maks 5, Ctrl/⌘+klik untuk banyak)<select id="pmPostingBahan" class="pm-input" multiple size="5"></select></label>
<p class="pm-sub">Bahan media (foto/video/audio asli template) hanya terbuka untuk formula gratis atau pembeli yang sudah unlock. Formula berbayar yang terkunci hanya menampilkan jumlah bahan.</p>
<textarea id="pmPostingGuide" class="pm-input" rows="3" maxlength="2000" placeholder="Bahan, cara remix, tips (opsional)"></textarea>
<label>Jadwalkan (kosong = sekarang)<input id="pmPostingJadwal" class="pm-input" type="datetime-local"></label>
<div class="pm-row"><button class="pm-btn" id="pmPostingBtn">Posting ke Galeri</button><button class="pm-btn2" data-goto="galeri">Lihat Galeri</button></div>
<p id="pmPostingStatus"></p></div>
<h4>Posting & jadwal saya</h4><div id="pmPostingSaya">Memuat…</div></div>
<div data-panel="autopost" data-page="auto-post" role="region" aria-label="Halaman Auto Post" style="display:none">
<h3>Auto Post</h3><p class="pm-sub">Penjadwalan otomatis ke <b>Galeri Kreator PIN MEDIA</b> aktif. Posting otomatis ke TikTok/Instagram/YouTube belum diaktifkan karena membutuhkan OAuth/API resmi akun masing-masing; kami tidak memakai login atau otomasi tidak resmi.</p>
<div class="pm-card"><label>Pilih karya<select id="pmAutoPilih" class="pm-input"></select></label>
<input id="pmAutoJudul" class="pm-input" maxlength="120" placeholder="Judul karya">
<textarea id="pmAutoCaption" class="pm-input" rows="3" maxlength="1000" placeholder="Caption galeri…"></textarea>
<label>Waktu terbit<input id="pmAutoJadwal" class="pm-input" type="datetime-local"></label>
<button class="pm-btn" id="pmAutoBtn">Jadwalkan Auto Post Galeri</button><p id="pmAutoStatus"></p></div>
<h4>Jadwal saya</h4><div id="pmAutoSaya">Memuat…</div></div>
<div data-panel="editing" data-page="ai-editing" role="region" aria-label="Halaman AI Editing" style="display:none">
<h3>AI Editing</h3><p class="pm-sub">Pilih operasi, lalu upload media dan atur prompt di Studio. Harga model terlihat sebelum generate.</p>
<div class="pm-grid" id="pmEditingGrid"></div></div>
<div data-panel="prompt" data-page="buat-prompt-ai" role="region" aria-label="Halaman Buat Prompt Ai" style="display:none">
<div class="pm-tool">
<div class="pm-card pm-mg-hero"><h3>Buat Prompt AI</h3>
<p>Susun prompt siap pakai untuk video, gambar, motion, atau musik. Gratis dan lokal di browser — Guest boleh menyusun dan menyalin, generate-nya di Studio Kreasi setelah masuk.</p>
<div class="pm-mg-steps"><span><b>1</b> Jenis &amp; rasio</span><span><b>2</b> Subjek &amp; gaya</span><span><b>3</b> Salin / pakai di Studio</span></div></div>
<div class="pm-card"><p class="pm-mg-label">1 · Jenis output &amp; rasio</p>
<div class="pm-tool-grid">
<label>Jenis output<select id="pmPrJenis" class="pm-input"><option value="video">Video</option><option value="gambar">Gambar</option><option value="motion">Motion</option><option value="musik">Musik</option></select></label>
<label>Rasio<select id="pmPrRasio" class="pm-input"><option value="9:16">9:16 vertikal</option><option value="16:9">16:9 landscape</option><option value="1:1">1:1 persegi</option><option value="4:5">4:5 potret</option><option value="3:4">3:4 potret</option></select></label>
<label>Gaya<select id="pmPrGaya" class="pm-input"><option value="sinematik">Sinematik</option><option value="foto realistis">Foto realistis</option><option value="anime">Anime</option><option value="3D render">3D render</option><option value="foto produk premium">Foto produk premium</option><option value="ilustrasi flat">Ilustrasi flat</option><option value="dokumenter">Dokumenter</option><option value="pop / lo-fi">Pop / lo-fi (musik)</option></select></label>
<label style="grid-column:1/-1">Subjek / ide utama<input id="pmPrSubjek" class="pm-input" maxlength="200" placeholder="mis. kucing oren memakai jas di kafe Jakarta"></label>
<label>Suasana / detail<input id="pmPrSuasana" class="pm-input" maxlength="200" placeholder="cahaya emas, latar kota, hujan rintik"></label>
<label>Negative prompt<input id="pmPrNegative" class="pm-input" maxlength="200" placeholder="mis. buram, teks acak, watermark"></label>
</div>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPrBuat">Susun Prompt</button></div></div>
<div class="pm-card" id="pmPrHasilBox" style="display:none"><p class="pm-mg-label">2 · Hasil prompt</p>
<label>Prompt<textarea id="pmPrHasil" class="pm-input pm-tool-out" rows="5"></textarea></label>
<label style="margin-top:10px">Negative prompt<textarea id="pmPrHasilNegative" class="pm-input pm-tool-out" rows="2"></textarea></label>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPrPakai">Pakai di Studio</button><button type="button" class="pm-btn2" id="pmPrSalin">Salin prompt</button></div>
<p class="pm-tool-status" id="pmPrStatus" role="status"></p></div>
</div>
</div>

<div data-panel="faceless" data-page="video-faceless" role="region" aria-label="Halaman Video Faceless" style="display:none">
<div class="pm-mg">
<div class="pm-card pm-mg-hero">
<h3>Video Faceless</h3>
<p>Tulis satu tema, AI menyusun naskah lalu merender video tanpa wajah: gambar &amp; video stok yang nyambung tiap kalimat, suara narasi, teks muncul per kata, dan musik latar. Cocok untuk TikTok, Reels, dan Shorts. Topik faktual/terbaru diriset dulu dari internet.</p>
<div class="pm-mg-steps"><span><b>1</b> Pilih jenis &amp; tema</span><span><b>2</b> Naskah dibuat gratis</span><span><b>3</b> Revisi bila perlu</span><span><b>4</b> Setujui render</span></div>
</div>
<div class="pm-card">
<p class="pm-mg-label">1 · Jenis konten</p>
<div class="pm-mg-gaya" id="pmFlJenis"><p class="pm-sub">Memuat jenis konten…</p></div>
<div class="pm-mg-contoh-box" id="pmFlContohBox" style="display:none">
<button type="button" class="pm-btn2" id="pmFlContohBtn">Lihat contoh jenis ini</button>
<video id="pmFlContohVideo" controls playsinline preload="none" style="display:none"></video>
</div>
<div id="pmFlDraftTerakhir" style="display:none">
<p class="pm-mg-label" style="margin-top:13px">Draft / render terakhir</p>
<div class="pm-mg-draft-list" id="pmFlDraftList"></div>
</div>
</div>
<div class="pm-card">
<p class="pm-mg-label">2 · Tema video</p>
<textarea id="pmFlTema" class="pm-textarea" maxlength="500" rows="3" placeholder="Contoh: 5 kebiasaan pagi orang produktif"></textarea>
<div class="pm-mg-contoh">
<button type="button" data-fl-contoh="5 kebiasaan pagi orang produktif">Kebiasaan produktif</button>
<button type="button" data-fl-contoh="Kenapa madu tidak pernah basi">Fakta madu</button>
<button type="button" data-fl-contoh="Cara hemat belanja dapur untuk keluarga kecil">Hemat belanja</button>
<button type="button" data-fl-contoh="Sejarah singkat kopi sampai mendunia">Sejarah kopi</button>
</div>
</div>
<div class="pm-card">
<p class="pm-mg-label">3 · Durasi, suara, penulis &amp; visual</p>
<div class="pm-mg-grid">
<label>Durasi hasil<select id="pmFlDurasi" class="pm-select"></select></label>
<label>Suara narasi<select id="pmFlSuara" class="pm-select"></select></label>
<label>Penulis naskah<select id="pmFlPenulis" class="pm-select"></select></label>
<label>Visual<select id="pmFlMode" class="pm-select"></select></label>
</div>
<div class="pm-mg-suara-contoh" id="pmFlSuaraContoh" style="display:none">
<button type="button" class="pm-btn2" id="pmFlSuaraBtn">Dengarkan contoh suara</button>
<audio id="pmFlSuaraAudio" controls preload="none" style="display:none"></audio>
</div>
<p class="pm-sub" id="pmFlModeInfo" style="margin:11px 0 0"></p>
</div>
<div class="pm-card" id="pmFlMediaCard">
<p class="pm-mg-label">4 · Foto / video sendiri (opsional)</p>
<p class="pm-sub" id="pmFlMediaInfo">Tanpa upload pun aman: visual stok dipilihkan tiap kalimat. Upload foto/video produkmu bila ingin ikut tampil, atau pilih Hanya Media Saya.</p>
<input id="pmFlFile" type="file" accept="image/png,image/jpeg,image/webp,video/mp4,video/webm,video/quicktime" multiple style="display:none">
<button type="button" class="pm-btn2" id="pmFlUpload">Upload media</button><div id="pmFlUploadVideoAnim"></div>
<div class="pm-mg-media-list" id="pmFlMediaList"></div>
</div>
<div class="pm-mg-estimasi">
<div><b id="pmFlHarga">Menghitung harga…</b><small id="pmFlSaldo">Naskah gratis · kredit baru dipotong saat render disetujui · render gagal = kredit kembali</small></div>
<button type="button" class="pm-btn" id="pmFlBuat">Buat Naskah Gratis</button>
</div>
<p class="pm-mg-status" id="pmFlStatus" role="status"></p>
<div class="pm-mg-naskah" id="pmFlDraft" style="display:none">
<p class="pm-mg-label">Preview naskah</p>
<h4 id="pmFlJudul"></h4>
<p class="pm-sub" id="pmFlMeta"></p>
<ol id="pmFlScript"></ol>
<div class="pm-row">
<input id="pmFlRevisi" class="pm-input" maxlength="500" placeholder="Minta revisi naskah…">
<button type="button" class="pm-btn2" id="pmFlRevisiBtn">Revisi Naskah</button>
</div>
<label class="pm-mg-news" style="margin-top:11px"><input type="checkbox" id="pmFlTelegram"><span><b>Kirim hasil ke Telegram</b><small id="pmFlTelegramInfo">Hasil render juga dikirim ke bot Telegram yang terhubung.</small></span></label>
<div class="pm-mg-estimasi" style="margin-top:11px">
<div><b id="pmFlRenderHarga"></b><small>Waktu mengikuti antrean sistem render PIN MEDIA · MP4 stok visual + narasi + musik + teks per kata · caption &amp; hashtag disertakan</small></div>
<button type="button" class="pm-btn" id="pmFlRender">Setujui &amp; Render</button>
</div>
</div>
<div class="pm-card pm-mg-hasil" id="pmFlHasil" style="display:none">
<p class="pm-mg-label">Hasil render</p>
<p class="pm-mg-status" id="pmFlHasilStatus"></p><div id="pmFlProses"></div>
<video id="pmFlVideo" controls playsinline style="display:none"></video>
<div id="pmFlCaptionBox" style="display:none">
<p class="pm-mg-label" style="margin-top:13px">Caption &amp; hashtag</p>
<div class="pm-mg-caption" id="pmFlCaption"></div>
<div class="pm-row" style="margin-top:9px">
<button type="button" class="pm-btn2" id="pmFlCopyCaption">Salin caption</button>
<a class="pm-btn2" id="pmFlDownload" href="#" download target="_blank" rel="noopener" style="text-decoration:none">Download MP4</a>
<button type="button" class="pm-btn2" data-goto="aset">Lihat di Aset Saya</button>
<button type="button" class="pm-btn2" data-goto="posting">Posting Karya</button>
</div>
</div>
</div>
</div>
</div>


<div data-panel="remake" data-page="remake-video" role="region" aria-label="Halaman Remake Video" style="display:none">
<div class="pm-tool">
<div class="pm-card pm-mg-hero"><h3>Remake Video</h3>
<p>Upload video acuan, pilih model, atur prompt, lalu generate langsung di halaman ini. Hasil, riwayat, dan refund gagal juga tampil di sini — tidak perlu pindah ke Studio.</p>
<div class="pm-mg-steps"><span><b>1</b> Upload acuan</span><span><b>2</b> Model &amp; prompt</span><span><b>3</b> Generate di sini</span><span><b>4</b> Hasil &amp; riwayat</span></div></div>
<div class="pm-card"><p class="pm-mg-label">1 · Video acuan &amp; foto target</p>
<p class="pm-sub" id="pmRmMediaInfo">Video acuan wajib. Foto karakter/produk mengikuti batas model yang dipilih.</p>
<input id="pmRmFileVideo" type="file" accept="video/mp4,video/webm,video/quicktime" style="display:none">
<input id="pmRmFileFoto" type="file" accept="image/png,image/jpeg,image/webp" multiple style="display:none">
<div class="pm-row"><button type="button" class="pm-btn" id="pmRmUploadVideo">Upload video acuan</button><button type="button" class="pm-btn2" id="pmRmUploadFoto">Upload foto target</button></div><div id="pmRmUploadVideoAnim"></div>
<div class="pm-rm-media" id="pmRmMediaList"></div>
<label class="pm-rm-hak" style="margin-top:12px"><input type="checkbox" id="pmRmHak"><span>Saya pemilik video/foto acuan ini atau sudah berizin memakainya untuk remake.</span></label>
</div>
<div class="pm-card"><p class="pm-mg-label">2 · Jenis, model &amp; hasil</p>
<div class="pm-tool-grid">
<label>Potong video acuan — mulai detik<input id="pmRmVideoStart" class="pm-input" type="number" min="0" max="3600" step="1" placeholder="0 = dari awal"></label>
<label>Jenis remake<select id="pmRmJenis" class="pm-input"><option value="karakter">Ganti karakter</option><option value="gaya">Ganti gaya visual</option><option value="latar">Ganti latar</option><option value="gerakan">Ikuti gerakan acuan</option></select></label>
<label>Model AI<select id="pmRmModel" class="pm-input"></select></label>
<label>Mode model<select id="pmRmMode" class="pm-input"></select></label>
<label>Rasio<select id="pmRmRasio" class="pm-input"></select></label>
<label id="pmRmDurasiBox">Durasi hasil<select id="pmRmDurasi" class="pm-input"></select></label>
<label id="pmRmResolusiBox">Resolusi<select id="pmRmResolusi" class="pm-input"></select></label>
<label>Jumlah hasil<select id="pmRmJumlah" class="pm-input"><option value="1">1 hasil</option><option value="2">2 hasil</option><option value="3">3 hasil</option><option value="4">4 hasil</option></select></label>
</div>
<p class="pm-sub" id="pmRmModelInfo" style="margin:11px 0 0">Memuat model yang menerima video acuan…</p></div>
<div class="pm-card"><p class="pm-mg-label">3 · Prompt remake</p>
<div class="pm-tool-grid">
<label style="grid-column:1/-1">Deskripsi video acuan<textarea id="pmRmAcuan" class="pm-input" rows="3" maxlength="500" placeholder="mis. perempuan menari di kota…"></textarea></label>
<label>Target baru<input id="pmRmTarget" class="pm-input" maxlength="200" placeholder="mis. robot lucu / gaya anime / pantai Bali"></label>
<label>Negative prompt<input id="pmRmNegative" class="pm-input" maxlength="200" placeholder="mis. wajah berubah, gerakan patah"></label>
<label style="grid-column:1/-1">Prompt final yang dikirim<textarea id="pmRmHasil" class="pm-input pm-tool-out" rows="5" maxlength="5000"></textarea></label>
<label style="grid-column:1/-1">Negative prompt final<textarea id="pmRmHasilNegative" class="pm-input pm-tool-out" rows="2" maxlength="500"></textarea></label>
</div>
<div class="pm-row"><button type="button" class="pm-btn2" id="pmRmBuat">Susun ulang prompt</button><button type="button" class="pm-btn2" id="pmRmSalin">Salin prompt</button></div>
<label class="pm-mg-news" style="margin-top:11px"><input type="checkbox" id="pmRmTelegram"><span><b>Kirim hasil ke Telegram</b><small id="pmRmTelegramInfo">Sambungkan akun bot di Profil Saya untuk mengaktifkan.</small></span></label>
</div>
<div class="pm-mg-estimasi">
<div><b id="pmRmHarga">Menghitung harga…</b><small id="pmRmSaldo">Saldo dan harga tampil sebelum generate · gagal = kredit kembali</small></div>
<button type="button" class="pm-btn" id="pmRmGenerate">Generate Remake</button>
</div>
<p class="pm-tool-status" id="pmRmStatus" role="status"></p>
<div class="pm-card pm-rm-hasil" id="pmRmHasilBox" style="display:none"><p class="pm-mg-label">Hasil remake</p>
<div id="pmRmHasilList"></div>
<div class="pm-row"><button type="button" class="pm-btn2" data-goto="aset">Lihat di Aset Saya</button><button type="button" class="pm-btn2" data-goto="posting">Posting Karya</button></div></div>
<div class="pm-card"><p class="pm-mg-label">Riwayat Remake</p>
<p class="pm-sub">Order dari halaman ini saja. Status gagal berarti kredit order itu sudah dikembalikan otomatis.</p>
<div class="pm-rm-riwayat" id="pmRmRiwayat"><p class="pm-sub">Memuat riwayat remake…</p></div></div>
</div>
</div>
<div data-panel="motion" data-page="motion-grafis" role="region" aria-label="Halaman Motion Grafis" style="display:none">
<div class="pm-mg">
<div class="pm-card pm-mg-hero">
<h3>Motion Grafis</h3>
<p>Tulis satu tema, AI menyusun naskah lalu merender video animasi: tulisan bergerak, kartu perbandingan, grafik &amp; angka, ikon 3D, logo aplikasi, jendela aplikasi + kursor, suara narasi, dan teks muncul per kata. Topik faktual/terbaru diriset dulu dari internet.</p>
<div class="pm-mg-steps"><span><b>1</b> Pilih template &amp; tema</span><span><b>2</b> Naskah dibuat gratis</span><span><b>3</b> Revisi bila perlu</span><span><b>4</b> Setujui render</span></div>
</div>
<div class="pm-card">
<p class="pm-mg-label">1 · Template / gaya animasi</p>
<div class="pm-mg-gaya" id="pmMgGaya"><p class="pm-sub">Memuat template…</p></div>
<div class="pm-mg-contoh-box" id="pmMgContohBox" style="display:none">
<button type="button" class="pm-btn2" id="pmMgContohBtn">Lihat contoh gaya ini</button>
<video id="pmMgContohVideo" controls playsinline preload="none" style="display:none"></video>
</div>
<div id="pmMgDraftTerakhir" style="display:none">
<p class="pm-mg-label" style="margin-top:13px">Draft / render terakhir</p>
<div class="pm-mg-draft-list" id="pmMgDraftList"></div>
</div>
</div>
<div class="pm-card">
<p class="pm-mg-label">2 · Tema video</p>
<textarea id="pmMgTema" class="pm-textarea" maxlength="500" rows="3" placeholder="Contoh: bandingkan AI populer"></textarea>
<div class="pm-mg-contoh">
<button type="button" data-mg-contoh="Perbandingan Gemini, ChatGPT, dan Claude untuk kerja harian">Bandingkan AI populer</button>
<button type="button" data-mg-contoh="Cara kerja QRIS untuk pembayaran UMKM">Cara kerja QRIS</button>
<button type="button" data-mg-contoh="5 tips hemat listrik di rumah kos">Tips hemat listrik</button>
<button type="button" data-mg-contoh="Sejarah singkat internet sampai jadi AI">Sejarah internet</button>
</div>
</div>
<div class="pm-card">
<p class="pm-mg-label">3 · Durasi, suara &amp; penulis naskah</p>
<div class="pm-mg-grid">
<label>Durasi hasil<select id="pmMgDurasi" class="pm-select"></select></label>
<label>Suara narasi<select id="pmMgSuara" class="pm-select"></select></label>
<label>Penulis naskah<select id="pmMgPenulis" class="pm-select"></select></label>
</div>
<div class="pm-mg-suara-contoh" id="pmMgSuaraContoh" style="display:none">
<button type="button" class="pm-btn2" id="pmMgSuaraBtn">Dengarkan contoh suara</button>
<audio id="pmMgSuaraAudio" controls preload="none" style="display:none"></audio>
</div>
<label class="pm-mg-news" style="margin-top:11px"><input type="checkbox" id="pmMgNews"><span><b>Konteks Terbaru</b><small>Untuk berita/peristiwa terkini: dicari dari media tepercaya, foto asli berlisensi bila ada, kartu sumber tampil di video, dan tiap kalimat dicek faktanya. <span id="pmMgNewsHarga"></span></small></span></label>
</div>
<div class="pm-card" id="pmMgMediaCard">
<p class="pm-mg-label">4 · Logo / foto / video sendiri (opsional)</p>
<p class="pm-sub" id="pmMgMediaInfo">Upload logo, screenshot, atau foto produkmu. AI memilahnya otomatis: logo tampil utuh di judul/penutup, screenshot masuk bingkai HP/browser, foto masuk bingkai atau latar. Tanpa logo pun aman — judul memakai ikon yang nyambung dengan tema.</p>
<input id="pmMgFile" type="file" accept="image/png,image/jpeg,image/webp,video/mp4,video/webm,video/quicktime" multiple style="display:none">
<button type="button" class="pm-btn2" id="pmMgUpload">Upload media</button><div id="pmMgUploadVideoAnim"></div>
<div class="pm-mg-media-list" id="pmMgMediaList"></div>
</div>
<div class="pm-mg-estimasi">
<div><b id="pmMgHarga">Menghitung harga…</b><small id="pmMgSaldo">Naskah gratis · kredit baru dipotong saat render disetujui · render gagal = kredit kembali</small></div>
<button type="button" class="pm-btn" id="pmMgBuat">Buat Naskah Gratis</button>
</div>
<p class="pm-mg-status" id="pmMgStatus" role="status"></p>
<div class="pm-mg-naskah" id="pmMgDraft" style="display:none">
<p class="pm-mg-label">Preview naskah</p>
<h4 id="pmMgJudul"></h4>
<p class="pm-sub" id="pmMgMeta"></p>
<ol id="pmMgScript"></ol>
<div class="pm-row">
<input id="pmMgRevisi" class="pm-input" maxlength="500" placeholder="Minta revisi naskah…">
<button type="button" class="pm-btn2" id="pmMgRevisiBtn">Revisi Naskah</button>
</div>
<label class="pm-mg-news" style="margin-top:11px"><input type="checkbox" id="pmMgTelegram"><span><b>Kirim hasil ke Telegram</b><small id="pmMgTelegramInfo">Hasil render juga dikirim ke bot Telegram yang terhubung.</small></span></label>
<div class="pm-mg-estimasi" style="margin-top:11px">
<div><b id="pmMgRenderHarga"></b><small>Waktu mengikuti antrean sistem render PIN MEDIA · MP4 siap posting · caption &amp; hashtag disertakan</small></div>
<button type="button" class="pm-btn" id="pmMgRender">Setujui &amp; Render</button>
</div>
</div>
<div class="pm-card pm-mg-hasil" id="pmMgHasil" style="display:none">
<p class="pm-mg-label">Hasil render</p>
<p class="pm-mg-status" id="pmMgHasilStatus"></p><div id="pmMgProses"></div>
<video id="pmMgVideo" controls playsinline style="display:none"></video>
<div id="pmMgCaptionBox" style="display:none">
<p class="pm-mg-label" style="margin-top:13px">Caption &amp; hashtag</p>
<div class="pm-mg-caption" id="pmMgCaption"></div>
<div class="pm-row" style="margin-top:9px">
<button type="button" class="pm-btn2" id="pmMgCopyCaption">Salin caption</button>
<a class="pm-btn2" id="pmMgDownload" href="#" download target="_blank" rel="noopener" style="text-decoration:none">Download MP4</a>
<button type="button" class="pm-btn2" data-goto="aset">Lihat di Aset Saya</button>
<button type="button" class="pm-btn2" data-goto="posting">Posting Karya</button>
</div>
</div>
</div>
</div>
</div>

<div data-panel="gudang" data-page="prompt-tool" role="region" aria-label="Halaman Prompt Tool" style="display:none">
<div class="pm-tool">
<div class="pm-card pm-mg-hero"><h3>Prompt Tool <span class="pm-badge">Gratis</span></h3>
<p>Susun prompt gambar &amp; video plus naskah video dari satu ide, memakai daftar model katalog PIN MEDIA. <b>100% gratis dan lokal di browser</b> — tidak memotong kredit, tidak memakai stok render PIN MEDIA, Guest boleh memakai dan menyalin. Kredit hanya terpakai nanti bila kamu generate di Studio Kreasi.</p>
<div class="pm-mg-steps"><span><b>1</b> Pilih model &amp; framework</span><span><b>2</b> Isi ide</span><span><b>3</b> Prompt + naskah jadi</span><span><b>4</b> Pakai di Studio</span></div>
<div class="pm-row" style="margin:12px 0 0"><button type="button" class="pm-btn2" data-goto="gudangpribadi">Buka Gudang Prompt Pribadi (simpanan akun)</button></div></div>
<div class="pm-pt-tabs" role="tablist" aria-label="Bagian Prompt Tool">
<button type="button" class="pm-pt-tab aktif" data-pt-tab="builder">Builder</button>
<button type="button" class="pm-pt-tab" data-pt-tab="alur">Alur Lengkap</button>
<button type="button" class="pm-pt-tab" data-pt-tab="template">Template 320</button>
<button type="button" class="pm-pt-tab" data-pt-tab="katalog">Katalog Model</button>
<button type="button" class="pm-pt-tab" data-pt-tab="improve">Improve &amp; Cek</button>
<button type="button" class="pm-pt-tab" data-pt-tab="karakter">Karakter</button>
<button type="button" class="pm-pt-tab" data-pt-tab="tersimpan">Tersimpan</button>
</div>

<div data-pt-panel="builder">
<div class="pm-card"><p class="pm-mg-label">Preset cepat</p>
<div class="pm-chip-row">
<button type="button" class="pm-chip" data-pt-preset="produk">Foto Produk</button>
<button type="button" class="pm-chip" data-pt-preset="thumbnail">Thumbnail</button>
<button type="button" class="pm-chip" data-pt-preset="karakter">Karakter Serial</button>
<button type="button" class="pm-chip" data-pt-preset="faceless">Faceless</button>
<button type="button" class="pm-chip" data-pt-preset="sinematik">Sinematik</button>
<button type="button" class="pm-chip" data-pt-preset="iklan">Iklan</button>
</div>
<p class="pm-mg-label" style="margin-top:14px">Mode</p>
<div class="pm-chip-row">
<button type="button" class="pm-chip aktif" data-pt-mode="gambar">Gambar</button>
<button type="button" class="pm-chip" data-pt-mode="video">Video</button>
</div>
<div class="pm-tool-grid" style="margin-top:12px">
<label>Model tujuan<select id="pmPtModel" class="pm-input"></select></label>
<label>Framework<select id="pmPtFramework" class="pm-input"></select></label>
<label>Rasio<select id="pmPtRasio" class="pm-input"><option value="9:16">9:16 vertikal</option><option value="16:9">16:9 landscape</option><option value="1:1">1:1 persegi</option><option value="4:5">4:5 potret</option><option value="3:4">3:4 potret</option></select></label>
<label id="pmPtDurasiBox" style="display:none">Durasi<select id="pmPtDurasi" class="pm-input"></select></label>
<label>Gaya visual<select id="pmPtGaya" class="pm-input"><option value="sinematik">Sinematik</option><option value="foto realistis">Foto realistis</option><option value="anime">Anime</option><option value="3D render">3D render</option><option value="foto produk premium">Foto produk premium</option><option value="ilustrasi flat">Ilustrasi flat</option><option value="dokumenter">Dokumenter</option><option value="kartun">Kartun</option></select></label>
<label>Pencahayaan<select id="pmPtCahaya" class="pm-input"><option value="cahaya alami lembut">Cahaya alami lembut</option><option value="golden hour hangat">Golden hour hangat</option><option value="studio terang bersih">Studio terang bersih</option><option value="neon malam kontras">Neon malam kontras</option><option value="mendung difus">Mendung difus</option><option value="dramatis chiaroscuro">Dramatis chiaroscuro</option></select></label>
<label>Kamera / lensa<select id="pmPtKamera" class="pm-input"><option value="eye-level, lensa 35mm">Eye-level 35mm</option><option value="close-up, lensa 85mm, bokeh lembut">Close-up 85mm bokeh</option><option value="wide shot, lensa 24mm">Wide 24mm</option><option value="drone aerial perlahan">Drone aerial</option><option value="dolly-in perlahan">Dolly-in perlahan</option><option value="handheld natural">Handheld natural</option><option value="statis tripod">Statis tripod</option></select></label>
<label style="grid-column:1/-1">Subjek / ide utama<input id="pmPtSubjek" class="pm-input" maxlength="240" placeholder="mis. barista menyeduh kopi…"></label>
<label>Aksi / gerakan<input id="pmPtAksi" class="pm-input" maxlength="200" placeholder="mis. menuang air perlahan, uap naik"></label>
<label>Lokasi / latar<input id="pmPtLokasi" class="pm-input" maxlength="200" placeholder="mis. dekat jendela pagi hari"></label>
<label>Mood / warna<input id="pmPtMood" class="pm-input" maxlength="160" placeholder="mis. hangat, palet cokelat-emas"></label>
<label>Detail tambahan<input id="pmPtDetail" class="pm-input" maxlength="240" placeholder="mis. tekstur kayu jelas, tanpa teks"></label>
<label style="grid-column:1/-1">Negative prompt<input id="pmPtNegative" class="pm-input" maxlength="240" placeholder="mis. buram, watermark, teks acak"></label>
</div>
<p class="pm-mg-label" style="margin-top:12px">Negative cepat</p>
<div class="pm-chip-row">
<button type="button" class="pm-chip" data-pt-neg="buram">buram</button>
<button type="button" class="pm-chip" data-pt-neg="watermark">watermark</button>
<button type="button" class="pm-chip" data-pt-neg="teks acak">teks acak</button>
<button type="button" class="pm-chip" data-pt-neg="tangan cacat">tangan cacat</button>
<button type="button" class="pm-chip" data-pt-neg="wajah berubah">wajah berubah</button>
<button type="button" class="pm-chip" data-pt-neg="distorsi">distorsi</button>
<button type="button" class="pm-chip" data-pt-neg="kualitas rendah">kualitas rendah</button>
</div>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPtBuat">Buat Prompt Gratis</button></div>
<p class="pm-tool-status" id="pmPtModelInfo" role="status"></p></div>
<div class="pm-card" id="pmPtHasilBox" style="display:none"><p class="pm-mg-label">Hasil prompt</p>
<div class="pm-pt-skor"><b id="pmPtSkor">Skor 0/100</b><span class="pm-pt-skorbar"><i id="pmPtSkorBar" style="width:0%"></i></span></div>
<label style="margin-top:10px">Prompt (Indonesia)<textarea id="pmPtHasilId" class="pm-input pm-tool-out" rows="5"></textarea></label>
<label style="margin-top:10px">Prompt (English)<textarea id="pmPtHasilEn" class="pm-input pm-tool-out" rows="5"></textarea></label>
<label style="margin-top:10px">Negative prompt<textarea id="pmPtHasilNeg" class="pm-input pm-tool-out" rows="2"></textarea></label>
<label style="margin-top:10px">3 variasi<textarea id="pmPtVariasi" class="pm-input pm-tool-out" rows="5" readonly></textarea></label>
<p class="pm-tool-status" id="pmPtTips"></p>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPtPakai">Pakai di Studio</button><button type="button" class="pm-btn2" id="pmPtSalin">Salin ID</button><button type="button" class="pm-btn2" id="pmPtSalinEn">Salin EN</button><button type="button" class="pm-btn2" id="pmPtSimpan">Simpan</button><button type="button" class="pm-btn2" id="pmPtUnduh">Unduh .txt</button></div>
<p class="pm-tool-status" id="pmPtStatus" role="status"></p></div>
</div>

<div data-pt-panel="alur" style="display:none">
<div class="pm-card"><p class="pm-mg-label">Satu ide jadi paket produksi: prompt gambar, prompt video, naskah</p>
<div class="pm-tool-grid">
<label style="grid-column:1/-1">Ide / topik video<input id="pmPtAlurIde" class="pm-input" maxlength="240" placeholder="mis. kesalahan pemula menyeduh kopi"></label>
<label>Jenis konten<select id="pmPtAlurJenis" class="pm-input"><option value="edukasi">Edukasi / fakta</option><option value="tips">Tips &amp; cara</option><option value="motivasi">Motivasi</option><option value="cerita">Cerita singkat</option><option value="produk">Produk / jualan</option><option value="sejarah">Sejarah / tokoh</option><option value="horor">Horor &amp; misteri</option></select></label>
<label>Durasi total<select id="pmPtAlurDurasi" class="pm-input"><option value="15">15 detik</option><option value="30" selected>30 detik</option><option value="45">45 detik</option><option value="60">60 detik</option></select></label>
<label>Model gambar<select id="pmPtAlurModelGambar" class="pm-input"></select></label>
<label>Model video<select id="pmPtAlurModelVideo" class="pm-input"></select></label>
<label>Gaya visual<select id="pmPtAlurGaya" class="pm-input"><option value="sinematik">Sinematik</option><option value="foto realistis">Foto realistis</option><option value="anime">Anime</option><option value="3D render">3D render</option><option value="kartun">Kartun</option><option value="dokumenter">Dokumenter</option></select></label>
<label>CTA penutup<input id="pmPtAlurCta" class="pm-input" maxlength="160" placeholder="mis. Simpan video ini dan ikuti lanjutannya"></label>
</div>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPtAlurBuat">Buat Paket Lengkap Gratis</button></div></div>
<div class="pm-card" id="pmPtAlurBox" style="display:none"><p class="pm-mg-label">Paket produksi</p>
<label>3 pilihan judul<textarea id="pmPtAlurJudul" class="pm-input pm-tool-out" rows="3" readonly></textarea></label>
<label style="margin-top:10px">3 pilihan hook<textarea id="pmPtAlurHook" class="pm-input pm-tool-out" rows="3" readonly></textarea></label>
<label style="margin-top:10px">Langkah 1 · Prompt gambar<textarea id="pmPtAlurPromptGambar" class="pm-input pm-tool-out" rows="4"></textarea></label>
<label style="margin-top:10px">Langkah 2 · Prompt video (dari gambar langkah 1)<textarea id="pmPtAlurPromptVideo" class="pm-input pm-tool-out" rows="4"></textarea></label>
<label style="margin-top:10px">Langkah 3 · Naskah per adegan<textarea id="pmPtAlurNaskah" class="pm-input pm-tool-out" rows="10" readonly></textarea></label>
<label style="margin-top:10px">Caption posting + hashtag + CTA<textarea id="pmPtAlurCaption" class="pm-input pm-tool-out" rows="4" readonly></textarea></label>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPtAlurPakaiGambar">Prompt Gambar ke Studio</button><button type="button" class="pm-btn" id="pmPtAlurPakaiVideo">Prompt Video ke Studio</button><button type="button" class="pm-btn2" id="pmPtAlurSalin">Salin Paket</button><button type="button" class="pm-btn2" id="pmPtAlurSimpan">Simpan</button><button type="button" class="pm-btn2" id="pmPtAlurUnduh">Unduh Paket .txt</button><button type="button" class="pm-btn2" id="pmPtAlurSrt">Unduh Subtitle .srt</button></div>
<p class="pm-tool-status" id="pmPtAlurStatus" role="status"></p></div>
</div>

<div data-pt-panel="template" style="display:none">
<div class="pm-card"><p class="pm-sub" style="margin:0 0 10px">320 template siap pakai bahasa Indonesia &amp; Inggris dari koleksi PIN MEDIA. Salin, pakai di Studio, atau muat ke Builder untuk diubah.</p>
<div class="pm-tool-grid">
<label>Cari prompt<input id="pmGudangCari" class="pm-input" type="search" placeholder="Cari judul, kategori, isi prompt…"></label>
<label>Kategori<select id="pmGudangKategori" class="pm-input"><option value="semua">Kategori</option><option value="Gambar">Gambar</option><option value="Video">Video</option><option value="Motion">Motion</option><option value="Karakter">Karakter</option><option value="Produk">Produk</option><option value="Iklan">Iklan</option><option value="Faceless">Faceless</option><option value="Musik">Musik</option></select></label>
<label>Jenis studio<select id="pmGudangJenis" class="pm-input"><option value="semua">Semua jenis</option><option value="gambar">Gambar</option><option value="video">Video</option><option value="motion">Motion</option><option value="musik">Musik</option></select></label>
<label>Bahasa prompt<select id="pmGudangBahasa" class="pm-input"><option value="id">Bahasa Indonesia</option><option value="en">English</option></select></label>
</div><p class="pm-tool-status" id="pmGudangJumlah" role="status"></p></div>
<div id="pmGudang" class="pm-gudang-grid"></div>
<button type="button" class="pm-btn2 pm-gudang-lebih" id="pmGudangLebih" style="display:none">Tampilkan lebih banyak</button>
</div>

<div data-pt-panel="katalog" style="display:none">
<div class="pm-card"><p class="pm-sub" style="margin:0 0 10px">Model dari katalog web PIN MEDIA. Prompt Tool-nya gratis; harga di kartu adalah biaya generate di Studio bila kamu lanjut generate.</p>
<div class="pm-tool-grid">
<label>Cari model<input id="pmPtKatCari" class="pm-input" type="search" placeholder="Cari nama model…"></label>
<label>Jenis<select id="pmPtKatJenis" class="pm-input"><option value="semua">Semua jenis</option><option value="gambar">Gambar</option><option value="video">Video</option><option value="motion">Motion Control</option><option value="musik">Musik</option></select></label>
<label>Kelas<select id="pmPtKatTier" class="pm-input"><option value="semua">Semua kelas</option><option value="standar">Ekonomis</option><option value="premium">Premium</option></select></label>
</div><p class="pm-tool-status" id="pmPtKatJumlah" role="status"></p></div>
<div id="pmPtKatGrid" class="pm-pt-kat-grid"></div>
</div>

<div data-pt-panel="improve" style="display:none">
<div class="pm-card"><p class="pm-mg-label">Tempel prompt, cek kelengkapan, lengkapi otomatis</p>
<label>Prompt kamu<textarea id="pmPtImpInput" class="pm-input" rows="5" placeholder="mis. kucing di kafe"></textarea></label>
<div class="pm-tool-grid" style="margin-top:10px">
<label>Mode tujuan<select id="pmPtImpMode" class="pm-input"><option value="gambar">Gambar</option><option value="video">Video</option></select></label>
<label>Model tujuan<select id="pmPtImpModel" class="pm-input"></select></label>
</div>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPtImpCek">Cek Prompt</button><button type="button" class="pm-btn2" id="pmPtImpLengkapi">Lengkapi Otomatis</button></div>
<div class="pm-pt-skor" style="margin-top:10px"><b id="pmPtImpSkor">Skor -/100</b><span class="pm-pt-skorbar"><i id="pmPtImpSkorBar" style="width:0%"></i></span></div>
<ul class="pm-pt-saran" id="pmPtImpSaran"></ul>
<label>Hasil improve<textarea id="pmPtImpHasil" class="pm-input pm-tool-out" rows="5"></textarea></label>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPtImpPakai">Pakai di Studio</button><button type="button" class="pm-btn2" id="pmPtImpSalin">Salin</button><button type="button" class="pm-btn2" id="pmPtImpSimpan">Simpan</button></div>
<p class="pm-tool-status" id="pmPtImpStatus" role="status"></p></div>
</div>

<div data-pt-panel="karakter" style="display:none">
<div class="pm-card"><p class="pm-mg-label">Definisikan karakter sekali, pakai konsisten di gambar &amp; video</p>
<div class="pm-tool-grid">
<label>Nama karakter<input id="pmPtKarNama" class="pm-input" maxlength="80" placeholder="mis. Nara"></label>
<label>Wajah<input id="pmPtKarWajah" class="pm-input" maxlength="200" placeholder="mis. perempuan, wajah oval…"></label>
<label>Rambut / hijab<input id="pmPtKarRambut" class="pm-input" maxlength="160" placeholder="mis. hijab krem rapi"></label>
<label>Outfit<input id="pmPtKarOutfit" class="pm-input" maxlength="200" placeholder="mis. blazer cokelat, kaos ivory"></label>
<label>Ciri khas<input id="pmPtKarCiri" class="pm-input" maxlength="200" placeholder="mis. kacamata bulat emas…"></label>
<label>Gaya visual<select id="pmPtKarGaya" class="pm-input"><option value="foto realistis">Foto realistis</option><option value="sinematik">Sinematik</option><option value="anime">Anime</option><option value="3D render">3D render</option><option value="kartun">Kartun</option></select></label>
<label>Model gambar<select id="pmPtKarModelGambar" class="pm-input"></select></label>
<label>Model video<select id="pmPtKarModelVideo" class="pm-input"></select></label>
</div>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPtKarBuat">Buat Kartu Karakter Gratis</button></div></div>
<div class="pm-card" id="pmPtKarBox" style="display:none"><p class="pm-mg-label">Kartu karakter + prompt pose &amp; adegan</p>
<label>Hasil<textarea id="pmPtKarHasil" class="pm-input pm-tool-out" rows="14" readonly></textarea></label>
<div class="pm-row"><button type="button" class="pm-btn" id="pmPtKarMuat">Muat ke Builder</button><button type="button" class="pm-btn2" id="pmPtKarSalin">Salin</button><button type="button" class="pm-btn2" id="pmPtKarSimpan">Simpan</button><button type="button" class="pm-btn2" id="pmPtKarUnduh">Unduh .txt</button></div>
<p class="pm-tool-status" id="pmPtKarStatus" role="status"></p></div>
</div>

<div data-pt-panel="tersimpan" style="display:none">
<div class="pm-card"><p class="pm-sub" style="margin:0">Simpanan perangkat ini (Guest). Bila kamu login, tombol Simpan masuk ke <b>Gudang Prompt Pribadi</b> akunmu dan bisa dibuka dari perangkat lain.</p>
<div class="pm-row" style="margin:10px 0 0"><button type="button" class="pm-btn2" data-goto="gudangpribadi">Buka Gudang Prompt Pribadi</button></div>
<p class="pm-tool-status" id="pmPtSimpanStatus" role="status"></p></div>
<div id="pmPtSimpanList" class="pm-pt-simpan"></div>
</div>

</div>
</div>

<div data-panel="gudangpribadi" data-page="gudang-prompt-pribadi" role="region" aria-label="Halaman Gudang Prompt Pribadi" style="display:none">
<div class="pm-tool">
<div class="pm-card pm-mg-hero"><h3>Gudang Prompt Pribadi <span class="pm-badge">Akun</span></h3>
<p>Simpanan prompt <b>milik akunmu sendiri</b> — hanya kamu yang bisa melihat dan mengubahnya, tersimpan di server PIN MEDIA dan bisa dibuka dari perangkat lain. Terpisah dari <b>Prompt Tool</b> (template 320 gratis untuk semua orang). Menyimpan, mencari, dan menandai favorit gratis tanpa kredit; kredit hanya terpakai bila kamu generate di Studio.</p></div>
<div class="pm-card"><p class="pm-mg-label" id="pmGpFormJudul">Simpan prompt baru</p>
<label>Judul<input id="pmGpJudul" class="pm-input" type="text" maxlength="120" placeholder="mis. Produk kopi sinematik"></label>
<div class="pm-grid" style="margin-top:10px">
<label>Jenis<select id="pmGpJenis" class="pm-input"><option value="gambar">Gambar</option><option value="video">Video</option><option value="musik">Musik</option><option value="motion">Motion</option><option value="naskah">Naskah</option><option value="lainnya">Lainnya</option></select></label>
<label>Model tujuan (opsional)<select id="pmGpModel" class="pm-input"><option value="">Tanpa model khusus</option></select></label>
<label>Rasio (opsional)<select id="pmGpRasio" class="pm-input"><option value="">Ikut Studio</option><option value="9:16">9:16</option><option value="16:9">16:9</option><option value="1:1">1:1</option><option value="4:5">4:5</option><option value="3:4">3:4</option></select></label>
</div>
<label style="display:block;margin-top:10px">Isi prompt<textarea id="pmGpIsi" class="pm-input pm-tool-out" rows="6" maxlength="10000" placeholder="Tempel atau tulis prompt kamu di sini…"></textarea></label>
<div class="pm-row" style="margin:12px 0 0"><label class="pm-btn2"><input id="pmGpFavorit" type="checkbox"> Favorit</label><button type="button" class="pm-btn" id="pmGpSimpan">Simpan ke Gudang</button><button type="button" class="pm-btn2" id="pmGpBaru">Form baru</button></div>
<p class="pm-tool-status" id="pmGpStatus" role="status"></p></div>
<div class="pm-toolbar"><input id="pmGpCari" class="pm-input" type="search" placeholder="Cari judul / isi prompt…">
<select id="pmGpFilterJenis" class="pm-input"><option value="semua">Semua jenis</option><option value="gambar">Gambar</option><option value="video">Video</option><option value="musik">Musik</option><option value="motion">Motion</option><option value="naskah">Naskah</option><option value="lainnya">Lainnya</option></select>
<select id="pmGpUrut" class="pm-input"><option value="favorit">Favorit dulu</option><option value="baru">Terbaru</option><option value="judul">Judul A–Z</option></select>
<label class="pm-btn2"><input id="pmGpHanyaFavorit" type="checkbox"> Favorit saja</label></div>
<p class="pm-tool-status" id="pmGpJumlah" role="status"></p>
<div id="pmGpList" class="pm-pt-simpan"></div>
</div>
</div>

<div data-panel="galeri" data-page="galeri-kreator" role="region" aria-label="Halaman Galeri Kreator" style="display:none">
<h3>Galeri Kreator</h3><p class="pm-sub">Karya dan formula kreator PIN MEDIA. Formula gratis terbuka; formula berbayar terkunci sampai dibeli dengan kredit. Kreator menerima royalti 80% poin, PIN MEDIA 20%.</p>
<div class="pm-toolbar pm-galeri-toolbar" id="pmGaleriToolbar"><input id="pmGaleriCari" class="pm-input" type="search" placeholder="Cari judul / kreator…">
<select id="pmGaleriJenis" class="pm-input"><option value="semua">Semua</option><option value="video">Video</option><option value="gambar">Gambar</option><option value="musik">Musik</option></select>
<select id="pmGaleriUrut" class="pm-input"><option value="baru">Terbaru</option><option value="populer">Terpopuler</option><option value="terlaris">Terlaris</option><option value="murah">Harga termurah</option><option value="mahal">Harga termahal</option></select>
<select id="pmGaleriAkses" class="pm-input"><option value="semua">Semua akses</option><option value="gratis">Gratis</option><option value="berbayar">Berbayar</option></select>
<select id="pmGaleriKategori" class="pm-input"><option value="semua">Semua kategori</option><option value="affiliate">Affiliate Produk</option><option value="reguler">Konten Reguler</option><option value="karakter">Karakter</option><option value="motion">Motion Control</option><option value="produk">Produk</option><option value="edukasi">Edukasi</option><option value="lainnya">Lainnya</option></select>
<label class="pm-btn2 pm-galeri-ikuti"><input id="pmGaleriMengikuti" type="checkbox"> Diikuti</label><button type="button" class="pm-btn2" id="pmGaleriReset">Reset</button></div>
<div id="pmGaleriKreator"></div><div id="pmGaleri">Memuat…</div></div>
<div data-panel="afiliasi" data-page="kreator-afiliasi" role="region" aria-label="Halaman Kreator Afiliasi" style="display:none">
<h3>Kreator &amp; Afiliasi</h3>
<p class="pm-sub"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Saldo poin <b id="pmPoinSaldo">-</b> (1 poin = Rp1) • <svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="7" width="18" height="10" rx="2"/><circle cx="12" cy="12" r="2.6"/></svg> Kredit <b id="pmPoinKredit">-</b><br>
Poin hanya dari referral 10% top up rujukan &amp; royalti marketplace formula 80%. Generate tidak memberi poin; saldo poin lama tetap berlaku. Tukar ke kredit 1:1, atau cairkan ke rupiah mulai Rp50.000. Link afiliasi pribadi bisa dibagikan lewat web maupun bot Telegram — keduanya masuk ke akun yang sama.</p>
<div class="pm-card" style="padding:16px"><p class="pm-mg-label">Link referral web</p>
<p class="pm-sub" style="font-size:.86rem;margin-bottom:10px">Bagikan link ini: teman yang daftar lewat web dari link kamu tercatat sebagai bawaanmu, dan kamu dapat poin referral dari top up mereka. Generate tidak memberi poin. Link lewat bot Telegram tetap bisa dipakai juga.</p>
<div class="pm-ref-link"><input id="pmRefLink" class="pm-input" type="text" readonly placeholder="Memuat link referral…"><button type="button" class="pm-btn" id="pmRefSalin">Salin link</button></div>
<div class="pm-ref-stat"><span>Total bawaan: <b id="pmRefTotal">-</b> orang</span><span id="pmRefBotBox" style="display:none">Link bot: <b id="pmRefBot"></b></span></div>
<p class="pm-tool-status" id="pmRefStatus" role="status"></p></div>
<div class="pm-row">
<input id="pmTukarJumlah" class="pm-input" style="width:160px" type="number" min="1" placeholder="Jumlah poin">
<button id="pmTukar" class="pm-btn">Tukar ke Kredit</button>
<button id="pmTukarSemua" class="pm-btn2">Tukar Semua</button></div>
<div class="pm-row">
<input id="pmCairJumlah" class="pm-input" style="width:190px" type="number" min="50000" step="1000" placeholder="Cair Rp (min 50.000)">
<button id="pmCair" class="pm-btn">Ajukan Cair</button></div>
<p id="pmPoinStatus" style="line-height:1.6"></p>
<h4><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/></svg> Riwayat Poin</h4><div id="pmRiwayatPoin">Memuat...</div>
<h4><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="7" width="18" height="10" rx="2"/><circle cx="12" cy="12" r="2.6"/></svg> Pencairan</h4><div id="pmPencairan">-</div>
</div>

<div data-panel="topup" data-page="top-up-langganan" role="region" aria-label="Halaman Top Up Langganan" style="display:none">
<h3>Top up &amp; Langganan</h3>
<p class="pm-sub">1 kredit = Rp1, tanpa langganan wajib. Invoice manual jelas: buat invoice, transfer, kirim bukti ke admin, kredit/paket aktif setelah verifikasi.</p>
<p id="pmQrisInfo" style="line-height:1.65"></p>
<div id="pmBuyerBox" style="display:none">
<div class="pm-buyer-grid">
<label>Email pembeli<input id="pmBuyerEmail" class="pm-input" type="email" autocomplete="email" placeholder="email@contoh.com"></label>
<label>Nomor HP pembeli<input id="pmBuyerPhone" class="pm-input" type="tel" autocomplete="tel" inputmode="tel" placeholder="08xxxxxxxxxx"></label>
</div>
<p class="pm-sub">Email dan nomor HP dikirim ke gateway pembayaran untuk membuat invoice QRIS. Nomor HP disimpan di akunmu untuk checkout berikutnya.</p>
</div>
<h4 id="pmTopupQrisJudul" style="display:none">Top up QRIS otomatis</h4><div id="pmTopupQrisBtns" style="display:none;gap:10px;flex-wrap:wrap"></div>
<h4>Top up manual (fallback)</h4><div id="pmTopupBtns" style="display:flex;gap:10px;flex-wrap:wrap"></div>
<h4>Paket bulanan 30 hari</h4><div id="pmPaketBtns" class="pm-paket"></div>
<p id="pmTopupStatus" style="line-height:1.6"></p>
<h4>Invoice saya</h4><div id="pmInvoiceSaya">Memuat…</div></div>
<div data-panel="harga" data-page="daftar-harga-model" role="region" aria-label="Halaman Daftar Harga Model" style="display:none">
<h3>Daftar Harga Model</h3>
<p class="pm-sub">Semua model katalog bisa digenerate di web. Harga mengikuti mode, durasi, dan resolusi; estimasi final terlihat di Studio sebelum generate. 1 kredit = Rp1.</p>
<div class="pm-toolbar">
<input id="pmHargaCari" class="pm-input" type="search" placeholder="Cari model…">
<select id="pmHargaJenis" class="pm-input"><option value="semua">Semua jenis</option><option value="video">Video</option><option value="gambar">Gambar</option><option value="motion">Motion Control</option><option value="musik">Musik</option></select>
<select id="pmHargaTier" class="pm-input"><option value="semua">Semua tier</option><option value="standar">Standar</option><option value="premium">Premium</option></select>
<select id="pmHargaUrut" class="pm-input"><option value="murah">Termurah</option><option value="mahal">Termahal</option><option value="nama">Nama A-Z</option></select>
</div>
<div id="pmHarga">Memuat...</div>
</div>

<div data-panel="downloader" data-page="video-downloader" role="region" aria-label="Halaman Video Downloader" style="display:none">
<h3>Video Downloader <span class="pm-badge">YouTube sementara tidak tersedia</span></h3><p class="pm-sub">Unduh video <b>TikTok, Instagram Reels, Facebook Reels</b> publik atau tautan file media langsung, lalu simpan ke <b>Riwayat &amp; Aset Saya</b>. Hanya konten milikmu atau yang kamu punya izin/hak mengunduhnya.</p>
<p class="pm-sub"><b>YouTube/Shorts sementara tidak tersedia</b> karena YouTube menolak alamat server PIN MEDIA dan meminta verifikasi login khusus. Kami tidak memakai cookies atau akun login untuk melewatinya. Untuk video YouTube milikmu, unduh dari YouTube Studio lalu unggah file-nya.</p>
<div class="pm-card"><input id="pmDownloadUrl" class="pm-input" type="url" placeholder="Tempel link TikTok / Reels…">
<input id="pmDownloadJudul" class="pm-input" maxlength="160" placeholder="Judul aset (opsional)">
<p class="pm-sub" style="margin:12px 0">Batas aman: 1 video, maks 20 menit, maks 1080p, maks 100 MB, maks 10 video platform/jam. Konten privat, login, DRM/paywall, live, playlist, dan penghapusan watermark <b>tidak didukung</b>.</p>
<label style="display:block;line-height:1.6;margin:12px 0"><input id="pmDownloadHak" type="checkbox"> Saya menyatakan konten ini milik saya atau saya punya izin/hak untuk mengunduh dan menyimpannya.</label>
<button class="pm-btn" id="pmDownloadBtn">Unduh ke Aset Saya</button><p id="pmDownloadStatus"></p></div></div>
<div data-panel="kalodata" data-page="integrasi-kalodata" role="region" aria-label="Halaman Kalodata" style="display:none">
<h3>Kalodata <span class="pm-badge">Coming Soon</span></h3><p class="pm-sub">Integrasi riset produk Kalodata sedang disiapkan dan <b>belum aktif</b>.</p>
<div class="pm-card" style="max-width:720px"><h4>Sedang disiapkan</h4>
<p class="pm-sub">Nanti halaman ini membantu membaca peluang produk lalu mengubahnya menjadi ide konten jualan PIN MEDIA.</p>
<ul class="pm-sub" style="margin:12px 0;padding-left:20px;line-height:1.7"><li>Riset produk dan kategori yang sedang naik</li><li>Prompt video/gambar produk siap pakai</li><li>Caption dan sudut jualan untuk kreator</li></ul>
<p class="pm-sub"><b>API dan impor data Kalodata belum dibuka</b>, jadi belum ada data yang diambil dan tidak ada kredit yang dipotong dari halaman ini.</p>
<div class="pm-row" style="margin-bottom:0"><button type="button" class="pm-btn" data-goto="gudang">Buka Prompt Tool Gratis</button><button type="button" class="pm-btn2" data-goto="prompt">Buat Prompt Produk</button></div></div></div>
<div data-panel="devapi" data-page="developer-api" role="region" aria-label="Halaman Developer Api" style="display:none">
<h3>Developer API</h3><p class="pm-sub">API key memakai saldo kredit yang sama. Kunci penuh hanya tampil sekali; server menyimpan hash saja.</p>
<div class="pm-card"><h4>Buat API key</h4><div class="pm-row"><input id="pmApiNama" class="pm-input" maxlength="80" placeholder="Nama key, mis. Production" style="max-width:320px"><input id="pmApiAllowlist" class="pm-input" maxlength="500" placeholder="IP/CIDR opsional, pisah koma" style="max-width:380px"><button class="pm-btn" id="pmApiBuat">Buat Key</button></div>
<div id="pmApiBaru"></div><h4>API key saya</h4><div id="pmApiKeys">Memuat…</div></div>
<div class="pm-card"><h4>Endpoint</h4><p class="pm-sub">Base URL <b>https://pinmedia.biz.id</b> · OpenAPI <a class="pm-link" href="/api/v1/openapi.json" target="_blank" rel="noopener">/api/v1/openapi.json</a></p>
<pre class="pm-code">curl https://pinmedia.biz.id/api/v1/models \
  -H "Authorization: Bearer pm_live_…"

curl https://pinmedia.biz.id/api/v1/generate \
  -H "Authorization: Bearer pm_live_…" \
  -H "Content-Type: application/json" \
  -d '{"model":"m_muse","prompt":"Video produk sinematik","aspect_ratio":"9:16","idempotency_key":"order-001"}'

curl https://pinmedia.biz.id/api/v1/status/ORDER_ID \
  -H "Authorization: Bearer pm_live_…"</pre>
<p class="pm-sub">Model key dan varian mode/durasi/resolusi sama seperti katalog web. Kredit dipotong dari saldo akun pemilik key; gagal generate dikembalikan. Generate mendukung <b>video_start</b>/<b>audio_start</b> (potong media referensi mulai detik itu); status order memuat <b>queue_ahead</b>, <b>progress</b>, dan <b>deadline</b>.</p></div>
<div class="pm-card"><h4>Ledger kredit &amp; poin</h4><div class="pm-row"><select id="pmLedgerJenis" class="pm-input" style="max-width:180px"><option value="kredit">Kredit</option><option value="poin">Poin</option></select><button class="pm-btn2" id="pmLedgerMuat">Muat Ledger</button></div><div id="pmLedgerList"><p class="pm-sub">Mutasi terbaru, jumlah, keterangan, ref, dan saldo sesudah mutasi. API: GET /api/v1/ledger?jenis=kredit&amp;limit=50&amp;before_id=…</p></div></div>
<div class="pm-card"><h4>Webhook order</h4><p class="pm-sub">Event <b>order.succeeded</b> / <b>order.failed</b> dikirim POST JSON ke URL HTTPS publikmu dengan retry. Verifikasi header <b>X-Pinmedia-Signature: sha256=HMAC_SHA256(secret, timestamp + "." + body)</b> memakai X-Pinmedia-Timestamp. Secret hanya tampil sekali.</p>
<div class="pm-row"><input id="pmWebhookUrl" class="pm-input" maxlength="500" placeholder="https://servermu.example/webhook" style="flex:1 1 300px;width:auto"><button class="pm-btn" id="pmWebhookBuat">Buat Webhook</button></div>
<div id="pmWebhookBaru"></div><div id="pmWebhookList">Memuat…</div></div>
<div class="pm-card"><h4>Upload link sekali pakai</h4><p class="pm-sub">Buat link upload media (5–60 menit, sekali pakai) untuk dibagikan ke alat/klien tanpa API key. File di-PUT mentah ke upload_url atau dibuka lewat halaman upload; hasil akhir berupa media_id untuk generate.</p>
<div class="pm-row"><select id="pmUploadKind" class="pm-input" style="max-width:160px"><option value="image">Foto</option><option value="video">Video</option><option value="audio">Audio</option></select><input id="pmUploadMenit" class="pm-input" type="number" min="5" max="60" value="15" style="max-width:130px" aria-label="Berlaku menit"><button class="pm-btn" id="pmUploadLinkBuat">Buat Upload Link</button></div>
<div id="pmUploadLinkHasil"></div></div>
<div class="pm-card"><h4>MCP dasar</h4><p class="pm-sub">Endpoint <b>POST https://pinmedia.biz.id/mcp</b> (JSON-RPC 2.0, Bearer API key yang sama, IP allowlist berlaku). Tool: list_models, get_balance, generate, get_order_status, get_ledger, create_upload_link.</p>
<pre class="pm-code">curl https://pinmedia.biz.id/mcp \
  -H "Authorization: Bearer pm_live_…" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'</pre></div></div>
<div data-panel="support" data-page="bantuan-tiket" role="region" aria-label="Halaman Bantuan dan Tiket Support" style="display:none">
<h3>Bantuan &amp; Tiket</h3><p class="pm-sub">Laporkan bug, kendala generate, pembayaran, akun, atau poin. Tiket tercatat di akunmu dan diperiksa admin dari antrean PIN MEDIA. Untuk hal mendesak, WhatsApp resmi <a class="pm-link" href="https://wa.me/6285640300109" target="_blank" rel="noopener">0856-4030-0109</a>.</p>
<div class="pm-card" style="max-width:820px"><h4>Buat tiket support</h4>
<div class="pm-row" style="align-items:flex-start"><label style="flex:1 1 220px">Kategori<select id="pmTiketKategori" class="pm-input"><option value="bug">Bug / error web</option><option value="generate">Generate / hasil AI</option><option value="pembayaran">Top up / pembayaran</option><option value="akun">Akun / login</option><option value="poin">Poin / pencairan</option><option value="lainnya">Lainnya</option></select></label>
<label style="flex:2 1 320px">Judul singkat<input id="pmTiketJudul" class="pm-input" maxlength="120" placeholder="Mis. generate gagal…"></label></div>
<label style="display:block">Ceritakan kendalanya<textarea id="pmTiketPesan" class="pm-input" rows="5" maxlength="4000" placeholder="Ceritakan kendalanya…"></textarea></label>
<div class="pm-row" style="align-items:flex-start"><label style="flex:1 1 260px">ID order / invoice (opsional)<input id="pmTiketReferensi" class="pm-input" maxlength="80" placeholder="Kosongkan bila tidak yakin"></label>
<label style="flex:1 1 220px">Halaman terkait<input id="pmTiketHalaman" class="pm-input" maxlength="120" placeholder="/studio-kreasi"></label></div>
<input id="pmTiketWebsite" type="text" tabindex="-1" autocomplete="off" aria-hidden="true" style="position:absolute;left:-9999px;width:1px;height:1px;opacity:0">
<p class="pm-sub"><b>Jangan kirim password, kode OTP, PIN, atau API key.</b> Admin tidak pernah memintanya.</p>
<div class="pm-row" style="margin-bottom:0"><button type="button" class="pm-btn" id="pmTiketKirim">Kirim Tiket</button><span id="pmTiketStatus" class="pm-sub" aria-live="polite"></span></div></div>
<div class="pm-card" style="max-width:820px"><h4>Tiket saya</h4><div id="pmTiketSaya">Memuat tiket…</div></div>
</div>
<div data-panel="profil" data-page="profil" role="region" aria-label="Halaman Profil Saya" style="display:none">
<div class="pm-prof">
<div class="pm-prof-cover"><img id="pmProfilCover" src="/hero-cine.webp" alt="" aria-hidden="true"><b>PIN MEDIA AI STUDIO</b><span>PIN MEDIA AI</span></div>
<div class="pm-prof-head">
<div class="pm-prof-avatar"><span id="pmProfilPageAvatar">P</span><img id="pmProfilAvatarImg" alt="" style="display:none"><span class="pm-prof-cam" aria-hidden="true"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg></span></div>
<h3><span id="pmProfilPageNama">Kreator PIN MEDIA</span> <button type="button" id="pmProfilEditNama" title="Profil" style="background:none;border:0;color:#a89e8a;cursor:pointer;font:inherit;font-size:1rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L8 18l-4 1 1-4z"/></svg></button></h3>
<span class="pm-prof-id"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M5.8 17c.6-1.7 1.8-2.6 3.2-2.6s2.6.9 3.2 2.6M15 9.5h4M15 13.5h4"/></svg> <span id="pmProfilPageUid">PM-</span></span>
<p class="pm-prof-bio"><span id="pmProfilBio">+ Tambah deskripsi bio singkat…</span> <button type="button" id="pmProfilEditBio">Edit bio</button></p>
<p style="color:#a89e8a;font-size:.88rem;margin-top:8px"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 7 8.5 6 8.5-6"/></svg> <span id="pmProfilPageEmail"></span> · <svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> <b id="pmProfilKredit">-</b> kredit · <b id="pmProfilPoin">-</b> poin</p>
</div>
<div class="pm-prof-stats">
<div><b id="pmStatPengikut">0</b><small>Pengikut</small></div>
<div><b id="pmStatMengikuti">0</b><small>Mengikuti</small></div>
<div><b id="pmStatLikes">0</b><small>Likes</small></div>
<div><b id="pmProfilKarya">0</b><small>Karya</small></div>
</div>
<button type="button" class="pm-prof-row" data-goto="topup"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 3h10l4 6-9 12L3 9z"/><path d="M3 9h18M8.5 9 12 3l3.5 6L12 21"/></svg></span><span><b>Upgrade Kredit Bulanan</b><small>Paket · <svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg> Top Up</small></span><span class="kanan">›</span></button>
<button type="button" class="pm-prof-row" data-goto="topup"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg></span><span><b>Status Langganan</b><small><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c1-4 4-6 7.5-6s6.5 2 7.5 6"/></svg> <span id="pmProfilPaket">Basic</span></small></span><span class="pm-upgrade">Upgrade</span></button>
<div class="pm-prof-row" id="pmAdminStatusRow" role="status" aria-live="polite" style="cursor:default;display:none"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 3l7 3v5c0 4.6-3 8.4-7 10-4-1.6-7-5.4-7-10V6z"/><path d="m9 12 2 2 4-4"/></svg></span><span><b>Status Admin</b><small id="pmAdminStatus">Memeriksa status admin…</small></span><span class="pm-upgrade" id="pmAdminStatusBadge">…</span></div>
<button type="button" class="pm-prof-row" id="pmRiwayatKreditToggle" aria-expanded="false"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 20v-9M10 20V4M16 20v-7M3 21h18"/></svg></span><span><b>Riwayat Kredit</b><small>Pemakaian &amp; Top Up</small></span><span class="kanan">›</span></button>
<div id="pmRiwayatKredit" class="pm-card" style="display:none">Memuat riwayat kredit…</div>
<div class="pm-prof-tabs" role="tablist" aria-label="Karya profil">
<button type="button" class="aktif" data-prof-tab="diposting" role="tab" aria-selected="true"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg> Diposting</button>
<button type="button" data-prof-tab="disimpan" role="tab" aria-selected="false"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 3h12v18l-6-4.5L6 21z"/></svg> Disimpan</button>
<button type="button" data-prof-tab="dibeli" role="tab" aria-selected="false"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 8h14l-1.2 13H6.2z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg> Dibeli</button>
</div>
<div class="pm-prof-filter" role="group" aria-label="Filter karya">
<button type="button" class="aktif" data-prof-filter="semua"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg> Semua</button>
<button type="button" data-prof-filter="video"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/></svg> Video</button>
<button type="button" data-prof-filter="gambar"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg> Gambar</button><button type="button" data-prof-filter="musik">Musik</button>
</div>
<div class="pm-row"><label class="pm-btn2" for="pmAvatarFile" style="cursor:pointer">Ganti foto profil</label><input id="pmAvatarFile" type="file" accept="image/jpeg,image/png,image/webp,image/gif" style="display:none"><label class="pm-btn2" for="pmCoverFile" style="cursor:pointer">Ganti cover</label><input id="pmCoverFile" type="file" accept="image/jpeg,image/png,image/webp,image/gif" style="display:none"><span id="pmProfilStorage" style="color:#a89e8a"></span></div>
<div id="pmProfilKaryaList"></div>
<div class="pm-card" style="margin-top:22px">
<h4 style="margin:0 0 10px">Akun</h4>
<p class="pm-baris"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 7 8.5 6 8.5-6"/></svg> Email: <b id="pmProfilAkunEmail">-</b></p>
<p class="pm-baris"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c1-4 4-6 7.5-6s6.5 2 7.5 6"/></svg> Nama: <b id="pmProfilAkunNama">-</b></p>
<p class="pm-baris"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Kredit buat generate, poin buat cuan — 1 kredit = Rp1, 1 poin = Rp1.</p>
<div class="pm-row" style="margin-bottom:0">
<button class="pm-btn2" data-goto="riwayat"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg> Riwayat</button>
<button class="pm-btn2" data-goto="aset"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg> Aset Saya</button>
<button class="pm-btn2" data-goto="afiliasi"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Kreator &amp; Afiliasi</button>
<button class="pm-btn2" data-goto="topup"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg> Top up &amp; Langganan</button>
<button class="pm-btn2" type="button" data-logout><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 21H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/></svg> Log out</button>
</div></div>
<div class="pm-card" id="pmSambungBotCard">
<h4 style="margin:0 0 10px">Sambungkan akun bot Telegram</h4>
<p class="pm-sub">Saldo atau riwayat lama ada di bot? Minta kode di bot Telegram PIN MEDIA (ketik <b>/web</b>), lalu masukkan di sini. Akun web ini digabung ke akun bot: saldo, poin, dan riwayat lama tampil di sini, tidak ada yang dihapus.</p>
<div class="pm-row" style="margin-bottom:0">
<input id="pmKodeBot" class="pm-input" inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="Kode 6 angka dari bot" aria-label="Kode 6 angka dari bot" style="max-width:220px">
<button class="pm-btn" type="button" id="pmSambungBot">Sambungkan</button>
</div>
<p id="pmSambungBotStatus" style="line-height:1.6;margin:10px 0 0"></p>
</div>
</div>
</div>
</div></div></div>
<nav class="pm-bottom" id="pmBottom" aria-label="Menu bawah dashboard">
<button type="button" data-bottom="dashboard" class="aktif"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg></span>Beranda</button>
<button type="button" data-bottom="studio"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg></span>Studio</button>
<button type="button" data-bottom="galeri"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg></span>Galeri</button>
<button type="button" data-bottom="aset"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg></span>Aset</button>
<button type="button" data-bottom="profil"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c1-4 4-6 7.5-6s6.5 2 7.5 6"/></svg></span>Profil</button>
<button type="button" id="pmBottomMenu"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16"/></svg></span>Menu</button></nav>
<div id="pmAdminConsole">
<div class="pm-layout">
<nav class="pm-side" aria-label="Menu admin">
<h5>KONSOL ADMIN</h5>
<h5>Operasional</h5>
<button class="pm-menu aktif" data-admin-view="ringkasan"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 20v-9M10 20V4M16 20v-7M3 21h18"/></svg> Ringkasan</button>
<button class="pm-menu" data-admin-view="stok"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 3 4 7v10l8 4 8-4V7z"/><path d="m4 7 8 4 8-4M12 11v10"/></svg> Stok Render <span class="pm-badge" data-admin-badge="stok"></span></button>
<button class="pm-menu" data-admin-view="order"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 3h12v18l-2-1.5L14 21l-2-1.5L10 21l-2-1.5L6 21z"/><path d="M9 8h6M9 12h6"/></svg> Order &amp; Pembayaran <span class="pm-badge" data-admin-badge="order"></span></button>
<button class="pm-menu" data-admin-view="pengguna"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.7-3.4 3.2-5 6.5-5s5.8 1.6 6.5 5"/><path d="M16 4.7a3.5 3.5 0 0 1 0 6.6M18.5 15.3c1.7.7 2.7 2.2 3 4.7"/></svg> Pengguna</button>
<button class="pm-menu" data-admin-view="tiket"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 13a8 8 0 0 1 16 0"/><path d="M3 16a2 2 0 0 1 2-2h1v6H5a2 2 0 0 1-2-2zM21 16a2 2 0 0 0-2-2h-1v6h1a2 2 0 0 0 2-2z"/><path d="M18 20a3 3 0 0 1-3 2h-2"/></svg> Tiket Support <span class="pm-badge" data-admin-badge="tiket"></span></button>
<h5>Keuangan</h5>
<button class="pm-menu" data-admin-view="harga"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.1" fill="currentColor" stroke="none"/></svg> Harga &amp; Margin <span class="pm-badge" data-admin-badge="harga"></span></button>
<button class="pm-menu" data-admin-view="pencairan"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="7" width="18" height="10" rx="2"/><circle cx="12" cy="12" r="2.6"/></svg> Pencairan Poin <span class="pm-badge" data-admin-badge="cair"></span></button>
<div class="pm-profil"><b>Konsol admin</b><br>PIN MEDIA AI</div>
</nav>
<div class="pm-main">
<div class="pm-admin-toolbar"><b>Panel Admin</b><small id="pmAdminDimuat">Data operasional PIN MEDIA AI</small><button type="button" class="pm-btn2" id="pmAdminRefresh">Muat ulang data</button></div>
<nav class="pm-admin-nav-mobile" aria-label="Menu admin (geser)"><button type="button" class="pm-admin-chip" data-admin-view="ringkasan">Ringkasan</button><button type="button" class="pm-admin-chip" data-admin-view="stok">Stok Render <span class="pm-badge" data-admin-badge="stok"></span></button><button type="button" class="pm-admin-chip" data-admin-view="order">Order &amp; Pembayaran <span class="pm-badge" data-admin-badge="order"></span></button><button type="button" class="pm-admin-chip" data-admin-view="pengguna">Pengguna</button><button type="button" class="pm-admin-chip" data-admin-view="tiket">Tiket Support <span class="pm-badge" data-admin-badge="tiket"></span></button><button type="button" class="pm-admin-chip" data-admin-view="harga">Harga &amp; Margin <span class="pm-badge" data-admin-badge="harga"></span></button><button type="button" class="pm-admin-chip" data-admin-view="pencairan">Pencairan Poin <span class="pm-badge" data-admin-badge="cair"></span></button></nav>
<div class="pm-admin-panel" data-admin-panel="ringkasan" data-page="admin/ringkasan" role="region" aria-label="Halaman Admin Ringkasan"><h3>Ringkasan</h3><p class="pm-sub">Yang perlu tindakan dulu, lalu angka utama dari data asli web + bot. Kartu bisa diklik untuk membuka menunya.</p><div id="pmAdminRingkasan">Memuat...</div></div>
<div class="pm-admin-panel" data-admin-panel="order" data-page="admin/order-pembayaran" role="region" aria-label="Halaman Admin Order Pembayaran" style="display:none"><h3>Order &amp; Pembayaran</h3><p class="pm-sub">Verifikasi invoice manual, cek gateway QRIS, moderasi, dan order generate terbaru.</p><div id="pmAdminOrder">Memuat...</div></div>
<div class="pm-admin-panel" data-admin-panel="pencairan" data-page="admin/pencairan-poin" role="region" aria-label="Halaman Admin Pencairan Poin" style="display:none"><h3>Pencairan Poin</h3><p class="pm-sub">Putuskan pengajuan cair: dibayar atau ditolak (poin kembali).</p><div id="pmAdminPencairan">Memuat...</div></div>
<div class="pm-admin-panel" data-admin-panel="harga" data-page="admin/harga-margin" role="region" aria-label="Halaman Admin Harga Margin" style="display:none"><h3>Harga &amp; Margin</h3><p class="pm-sub">Biaya sistem render internal + margin layanan, diperbarui otomatis. Hanya tampil di konsol admin.</p><div id="pmAdminHarga">Memuat...</div></div>
<div class="pm-admin-panel" data-admin-panel="stok" data-page="admin/stok-render" role="region" aria-label="Halaman Admin Stok Render" style="display:none"><h3>Stok Render</h3><p class="pm-sub">Modal kredit generate internal, hanya untuk admin. Saldo user terpisah: generate memotong kredit user (harga jual) dan stok ini (biaya sistem render), selisihnya margin.</p><div id="pmAdminStok">Memuat...</div></div>
<div class="pm-admin-panel" data-admin-panel="tiket" data-page="admin/tiket-support" role="region" aria-label="Halaman Admin Tiket Support" style="display:none"><h3>Tiket Support</h3><p class="pm-sub">Antrean lokal PIN MEDIA adalah sumber utama. Jira hanya sinkronisasi internal opsional bila diaktifkan pemilik.</p><div id="pmAdminTiket">Memuat...</div></div>
<div class="pm-admin-panel" data-admin-panel="pengguna" data-page="admin/pengguna" role="region" aria-label="Halaman Admin Pengguna" style="display:none"><h3>Pengguna</h3><p class="pm-sub">Cari akun, tambah/kurangi kredit, dan gabung akun yang terbelah.</p><div id="pmAdminPengguna">Memuat...</div></div>
</div></div></div>
<p id="pmPesan" style="padding:0 20px 16px;line-height:1.6;margin:0"></p></section>
<script>
(function(){var H={'Content-Type':'application/json','X-Pinmedia-Web':'1'},modelPilih=null,hargaPilih=0,modelsWeb=[],katalogWeb=[],studioJenis='gambar',studioTier='semua',modePilih='default',telegramTerhubung=false,slotFotoTarget=0,saldoWeb=0,ordersCache=[],hargaCache=[],mediaFoto=[],mediaVideo=null,mediaAudio=null,renderFilter='semua',hasilOrderAktif=null,sumberTarget={jenis:'image',slot:0},audioMode='simple',audioVokal='Wanita';
function el(id){return document.getElementById(id)}
var pesanTimer=null,pesanTerakhir='';
function pesan(t,detik){var box=el('pmPesan');clearTimeout(pesanTimer);
if(!t){pesanTerakhir='';box.textContent='';return}
if(t===pesanTerakhir&&box.textContent===t){/* pesan sama: cukup perpanjang, jangan tampil ulang */}
else{pesanTerakhir=t;box.textContent=t}
pesanTimer=setTimeout(function(){pesanTerakhir='';box.textContent=''},(detik||5)*1000)}
var sudahMasuk=false;
var uidWeb=null,refKlaimSelesai=false,refKlaimBerjalan=false;
function refValid(v){return typeof v==='string'&&(/^-?[0-9]{1,19}$/.test(v)||/^PMW?[0-9]{1,19}$/i.test(v))&&v!=='0'&&v!=='-0'&&!/^PMW?0+$/i.test(v)}
(function tangkapRef(){try{var q=new URLSearchParams(location.search);if(!q.has('ref'))return;var v=q.get('ref')||'';
if(refValid(v)){try{localStorage.setItem('pm_ref',v)}catch(e){}}
q.delete('ref');history.replaceState(null,'',location.pathname+(q.toString()?'?'+q.toString():'')+location.hash)}catch(e){}})();
async function klaimReferral(){if(refKlaimSelesai||refKlaimBerjalan||!sudahMasuk)return;
var ref=null;try{ref=localStorage.getItem('pm_ref')}catch(e){}
if(!refValid(ref||'')){if(ref){try{localStorage.removeItem('pm_ref')}catch(e){}}return}
refKlaimBerjalan=true;
try{var r=await fetch('/api/web/referral/claim',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({ref:ref})});
refKlaimSelesai=true;try{localStorage.removeItem('pm_ref')}catch(e){}
var d={};try{d=await r.json()}catch(e){}
if(r.ok&&d&&(d.pesan||d.message))pesan(d.pesan||d.message,6);
}catch(e){/* error jaringan: pm_ref disimpan, dicoba lagi saat sesi dimuat ulang */}
refKlaimBerjalan=false}
function salinTeks(teks,statusEl,okPesan){function gagal(){var t='Gagal menyalin otomatis — salin manual dari kolom hasil ya.';if(statusEl)statusEl.textContent=t;pesan(t,5)}
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(teks).then(function(){var t=okPesan||'Tersalin.';if(statusEl)statusEl.textContent=t;pesan(t,3)},gagal)}else gagal()}
var MENU_PRIBADI={riwayat:1,aset:1,posting:1,autopost:1,afiliasi:1,topup:1,devapi:1,support:1,profil:1,gudangpribadi:1};
function authTerbuka(){return el('studio-web').classList.contains('pm-login-buka')}
function wajibMasuk(aksi){if(sudahMasuk)return false;
if(!authTerbuka()){window.pmOpenAuth('masuk');
pesan('Masuk dulu untuk '+(aksi||'melanjutkan')+'. Mode Guest hanya untuk melihat-lihat.')}
return true}
function fmt(n){return Number(n).toLocaleString('id-ID')}
function esc(t){return String(t==null?'':t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function labelStatusOrder(st){return {succeeded:'Berhasil',success:'Berhasil',failed:'Gagal',failure:'Gagal',pending:'Menunggu',menunggu:'Menunggu',processing:'Diproses',dibuat:'Dibuat',queued:'Antre',refunded:'Dana kembali',cancelled:'Dibatalkan',canceled:'Dibatalkan',expired:'Kedaluwarsa',published:'Terbit',scheduled:'Terjadwal',draft:'Draf',paid:'Lunas',unpaid:'Belum lunas',perlu_cek:'Perlu dicek',kedaluwarsa:'Kedaluwarsa',gagal:'Gagal',lunas:'Lunas'}[String(st||'').toLowerCase()]||String(st||'').replace(/_/g,' ')}
function labelJenisKarya(j){return {video:'Video',gambar:'Gambar',image:'Gambar',musik:'Musik',audio:'Audio',motion:'Motion Control',karakter:'Karakter'}[String(j||'').toLowerCase()]||String(j||'').replace(/_/g,' ')}
function labelKategoriFormula(k){return {reguler:'Konten Reguler',affiliate:'Affiliate Produk',karakter:'Karakter',motion:'Motion Control',produk:'Produk',edukasi:'Edukasi',lainnya:'Lainnya'}[String(k||'reguler').toLowerCase()]||String(k||'').replace(/_/g,' ')}
window.pmSesuaikanMedia=function(v){if(!v||!v.videoWidth||!v.videoHeight)return;var r=v.videoWidth/v.videoHeight;[v,v.parentElement].forEach(function(x){if(!x||!x.classList)return;x.classList.toggle('pm-media-potret',r<0.82);x.classList.toggle('pm-media-persegi',r>=0.82&&r<=1.22);x.classList.toggle('pm-media-lanskap',r>1.22)})};
function ikonModel(nama){var n=String(nama||'').toLowerCase(),d='pinmedia.biz.id';
if(n.indexOf('kling')>=0||n.indexOf('motion')>=0)d='klingai.com';
else if(n.indexOf('wan')>=0||n.indexOf('happy')>=0)d='aliyun.com';
else if(n.indexOf('veo')>=0||n.indexOf('omni')>=0||n.indexOf('lyria')>=0)d='deepmind.google';
else if(n.indexOf('nano')>=0||n.indexOf('banana')>=0)d='gemini.google.com';
else if(n.indexOf('seedance')>=0||n.indexOf('seedream')>=0)d='bytedance.com';
else if(n.indexOf('suno')>=0)d='suno.com';
else if(n.indexOf('grok')>=0)d='grok.com';
else if(n.indexOf('gpt')>=0)d='openai.com';
else if(n.indexOf('qwen')>=0)d='qwen.ai';
return '<img class="pm-ikon-brand" alt="" loading="lazy" src="https://www.google.com/s2/favicons?domain='+d+'&sz=128" onerror="this.remove()">'}

function modelAktif(){return modelsWeb.filter(function(m){return m.key===modelPilih})[0]||null}
function aturanAktif(){var m=modelAktif();if(!m)return null;return (m.modes||[]).filter(function(x){return x.mode===modePilih})[0]||(m.modes||[])[0]||null}
function varianAktif(){var m=modelAktif();if(!m)return null;var dur=el('pmDurasi').value?+el('pmDurasi').value:null,res=el('pmResolusi').value||null;
var cocok=(m.varian||[]).filter(function(v){return (v.modes||[v.mode]).indexOf(modePilih)>=0&&(!dur||!v.durasi||v.durasi===dur)&&(!res||!v.resolusi||v.resolusi===res)});
cocok.sort(function(a,b){return (b.tersedia-a.tersedia)||((b.durasi===dur)-(a.durasi===dur))||((b.resolusi===res)-(a.resolusi===res))||a.harga-b.harga});
return cocok[0]||(m.varian||[])[0]||{harga:0,tersedia:false}}
function hargaVideoAcuan(m,v,media,mulaiDetik){
if(m&&v&&(m.per_detik||v.per_detik)){
if(!media)return {harga:v.harga,detikAcuan:0,perluAcuan:true,perDetik:true,durasiTidakTercatat:false};
var durasiPd=+media.duration_seconds||0;
if(!durasiPd)return {harga:v.harga,detikAcuan:0,perluAcuan:true,perDetik:true,durasiTidakTercatat:true};
var efektifPd=durasiPd-(+mulaiDetik||0);
if(efektifPd<=0)return {harga:v.harga,detikAcuan:0,perluAcuan:true,perDetik:true,durasiTidakTercatat:false,lewatAkhir:true};
var detikPd=Math.max(1,Math.ceil(efektifPd));
return {harga:v.harga*detikPd,detikAcuan:detikPd,perluAcuan:true,perDetik:true,durasiTidakTercatat:false}}
if(!m||!v||!(m.harga_video_acuan||v.harga_video_acuan))return {harga:v?v.harga:0,detikAcuan:0,perluAcuan:false,durasiTidakTercatat:false};
if(!media)return {harga:v.harga,detikAcuan:0,perluAcuan:true,durasiTidakTercatat:false};
var durasiRef=+media.duration_seconds||0;
if(!durasiRef)return {harga:v.harga,detikAcuan:0,perluAcuan:true,durasiTidakTercatat:true};
var efektif=durasiRef-(+mulaiDetik||0);
if(efektif<=0)return {harga:v.harga,detikAcuan:0,perluAcuan:true,durasiTidakTercatat:false,lewatAkhir:true};
var detikAcuan=Math.ceil(efektif),durasiHasil=+v.durasi||0;
if(!durasiHasil)return {harga:v.harga,detikAcuan:detikAcuan,perluAcuan:true,durasiTidakTercatat:true};
return {harga:Math.ceil(v.harga*(durasiHasil+detikAcuan)/durasiHasil/10)*10,detikAcuan:detikAcuan,durasiHasil:durasiHasil,perluAcuan:true,durasiTidakTercatat:false}}
function perbaruiEstimasi(){var v=varianAktif(),m=modelAktif();if(!v||!m)return;var a=aturanAktif();
var hitung=hargaVideoAcuan(m,v,(a&&a.video)?mediaVideo:null,el('pmVideoStart')?el('pmVideoStart').value:0);
hargaPilih=hitung.harga;var jumlah=+el('pmJumlah').value||1,total=hargaPilih*jumlah;
el('pmBiaya').textContent=v.tersedia?fmt(total):'—';
var rincian=[];
if(hitung.perDetik&&mediaVideo&&hitung.detikAcuan)rincian.push(fmt(hargaPilih)+' kredit/hasil = '+fmt(v.harga)+' kredit/detik × '+hitung.detikAcuan+' detik video');
else if(hitung.perDetik)rincian.push(fmt(v.harga)+' kredit/detik; total dihitung dari durasi video setelah upload (maks 60 detik)');
else if(hitung.perluAcuan&&mediaVideo&&hitung.detikAcuan)rincian.push(fmt(hargaPilih)+' kredit/hasil = tarif × ('+hitung.durasiHasil+' detik hasil + '+hitung.detikAcuan+' detik video acuan)');
else if(hitung.perluAcuan&&!mediaVideo)rincian.push(fmt(v.harga)+' kredit harga dasar detik hasil; total = tarif × (detik hasil + detik video acuan) setelah upload');
else if(jumlah>1)rincian.push(fmt(hargaPilih)+' kredit/hasil × '+jumlah+' hasil');
if(hitung.durasiTidakTercatat&&mediaVideo)rincian.push('Durasi video acuan belum tercatat, upload ulang video itu');
if(hitung.lewatAkhir)rincian.push('Potong mulai detik melewati akhir video acuan');
if(v.perkiraan)rincian.push('Harga perkiraan, selisih akhir mengikuti pemakaian nyata');
el('pmBiayaRinci').textContent=v.tersedia?rincian.join(' · '):'Varian sedang tidak tersedia, pilih mode/durasi/resolusi lain atau model lain.';
el('pmStudioSaldo').textContent=sudahMasuk?fmt(saldoWeb):'Guest';
var terhalangAcuan=!!(hitung.perluAcuan&&mediaVideo&&(hitung.durasiTidakTercatat||hitung.lewatAkhir));
el('pmGen').disabled=!v.tersedia||terhalangAcuan||(sudahMasuk&&total>saldoWeb);
el('pmGen').textContent=!v.tersedia?'Model tidak tersedia':terhalangAcuan?'Upload ulang video acuan':(!sudahMasuk?'Masuk untuk Generate · '+fmt(total)+' kredit':(total>saldoWeb?'Saldo tidak cukup':'Generate Sekarang · '+fmt(total)+' kredit'));}
function isiPilihan(id,nilai,terpilih,label){var box=el(id);box.innerHTML=nilai.map(function(x){return '<option value="'+esc(x)+'"'+(String(x)===String(terpilih)?' selected':'')+'>'+esc(label?label(x):x)+'</option>'}).join('');box.disabled=!nilai.length}
function renderMode(){var m=modelAktif();if(!m)return;var modes=m.modes&&m.modes.length?m.modes:[{mode:'default',label:'Generate',prompt:'required',images:{min:0,max:3}}];
if(!modes.some(function(x){return x.mode===modePilih}))modePilih=modes[0].mode;
el('pmModePilihan').innerHTML=modes.map(function(x){return '<button type="button" class="pm-chip'+(x.mode===modePilih?' aktif':'')+'" data-mode="'+esc(x.mode)+'">'+esc(x.label||x.mode)+'</button>'}).join('');
document.querySelectorAll('[data-mode]').forEach(function(b){b.onclick=function(){modePilih=b.dataset.mode;renderMode();perbaruiOpsi()}});
var a=aturanAktif(),img=(a&&a.images)||{min:0,max:0};
el('pmFotoAturan').textContent=modePilih==='f2f'?'Slot 1 = Start Frame (pembuka), slot 2 = End Frame (penutup) · JPG/PNG/WEBP maks 20 MB':modePilih==='start_frame'?'Slot 1 = Start Frame (frame pembuka) · JPG/PNG/WEBP maks 20 MB':modePilih==='end_frame'?'Slot 1 = End Frame (frame penutup) · JPG/PNG/WEBP maks 20 MB':(img.max?('Mode ini memakai '+img.min+'-'+img.max+' dari 3 slot · JPG/PNG/WEBP maks 20 MB'):'Mode ini tidak memakai foto referensi.');
el('pmDropFoto').style.display='block';renderMedia();
el('pmDropVideo').style.display=a&&a.video?'block':'none';
el('pmDropAudio').style.display=a&&a.audio?'block':'none';
el('pmPrompt').placeholder=studioJenis==='musik'?(audioMode==='custom'?'Tulis lirik lagu di sini…':'Deskripsikan lagu yang ingin dibuat…'):(a&&a.prompt==='not_used'?'Tanpa prompt — isi & gerakan video dipertahankan':(a&&a.prompt==='required'?'Deskripsikan hasil yang ingin dibuat…':'Prompt tambahan (opsional)…'));
var ae=el('pmAudioExtra');if(ae)ae.style.display=studioJenis==='musik'?'block':'none';}
function perbaruiOpsi(){var m=modelAktif();if(!m)return;
var varian=(m.varian||[]).filter(function(v){return (v.modes||[v.mode]).indexOf(modePilih)>=0});
if(!varian.length)varian=m.varian||[];
var durasi=[...new Set(varian.map(function(v){return v.durasi}).filter(Boolean))].sort(function(a,b){return a-b});
var resolusi=[...new Set(varian.map(function(v){return v.resolusi}).filter(Boolean))];
var durKini=el('pmDurasi').value,resKini=el('pmResolusi').value;
isiPilihan('pmDurasi',durasi,durasi.indexOf(+durKini)>=0?durKini:(durasi.indexOf(m.durasi)>=0?m.durasi:durasi[0]),function(x){return x+' detik'});
isiPilihan('pmResolusi',resolusi,resolusi.indexOf(resKini)>=0?resKini:(m.resolusi_bawaan&&resolusi.indexOf(m.resolusi_bawaan)>=0?m.resolusi_bawaan:resolusi[0]),function(x){return String(x).toUpperCase()});
el('pmDurasiBox').style.display=(durasi.length&&!m.per_detik)?'block':'none';
el('pmResolusiBox').style.display=resolusi.length?'block':'none';
var aspek=m.aspek&&m.aspek.length?m.aspek:[];var aspekKini=el('pmRasio').value;
isiPilihan('pmRasio',aspek,aspek.indexOf(aspekKini)>=0?aspekKini:(aspek.indexOf('9:16')>=0?'9:16':aspek[0]));
el('pmRasio').disabled=!aspek.length;
perbaruiEstimasi();}
function jenisModel(m){return m.motion?'motion':m.jenis}
function hargaMulai(m){var v=(m.varian||[]).filter(function(x){return x.tersedia&&x.harga>0}).map(function(x){return x.harga});return v.length?Math.min.apply(null,v):null}
function hargaUrut(m){var h=hargaMulai(m);return h==null?1e12:h}
function labelTier(t){return t==='premium'?'Premium':'Ekonomis'}
function perbaruiJumlahModel(){
var hitung={gambar:0,video:0,motion:0,musik:0};
modelsWeb.forEach(function(m){hitung[jenisModel(m)]=(hitung[jenisModel(m)]||0)+1});
el('pmJumlahGambar').textContent=hitung.gambar+' model';
el('pmJumlahVideo').textContent=hitung.video+' model';
el('pmJumlahMotion').textContent=hitung.motion+' model';
el('pmJumlahAudio').textContent=hitung.musik+' model';
var sejenis=modelsWeb.filter(function(m){return jenisModel(m)===studioJenis});
el('pmJumlahSemua').textContent=sejenis.length+' model';
el('pmJumlahEkonomis').textContent=sejenis.filter(function(m){return m.tier!=='premium'}).length+' model';
el('pmJumlahPremium').textContent=sejenis.filter(function(m){return m.tier==='premium'}).length+' model';
document.querySelectorAll('[data-studio-tier]').forEach(function(b){var a=b.dataset.studioTier===studioTier;b.classList.toggle('aktif',a);b.setAttribute('aria-selected',a?'true':'false')});
var namaJenis={gambar:'Gambar',video:'Video',motion:'Motion Control',musik:'Audio'}[studioJenis]||'Studio';
el('pmPopupJudul').textContent='Pilih Model '+namaJenis;
el('pmPopupSub').textContent=hitung[studioJenis]+' model '+namaJenis.toLowerCase()+' di katalog PIN MEDIA. Ekonomis hemat, Premium lebih stabil.';
}
function perbaruiPicker(){var m=modelAktif();if(!m)return;
el('pmPickerIkon').innerHTML=ikonModel(m.nama);
el('pmPickerNama').textContent=m.nama;
el('pmPickerTier').textContent=labelTier(m.tier);
el('pmPickerMeta').textContent=labelJenisKarya(jenisModel(m))+' · '+labelTier(m.tier)+(m.durasi?' · '+m.durasi+' detik':'');
el('pmPickerHarga').textContent=hargaMulai(m)==null?'Sedang tidak tersedia':'mulai '+fmt(hargaMulai(m))+' kredit'+(m.per_detik?'/detik':'');}
function pilihModel(key,bukaStudio){var m=modelsWeb.filter(function(x){return x.key===key})[0];if(!m)return;
modelPilih=key;studioJenis=jenisModel(m);
document.querySelectorAll('[data-studio-tab]').forEach(function(b){var a=b.dataset.studioTab===studioJenis;b.classList.toggle('aktif',a);b.setAttribute('aria-selected',a?'true':'false')});
modePilih=(m.modes&&m.modes[0]&&m.modes[0].mode)||'default';
el('pmModelDeskripsi').textContent=m.deskripsi||'';
perbaruiPicker();renderModels();renderMode();perbaruiOpsi();
if(bukaStudio)buka('studio')}
function kebutuhanModel(m){var perlu=[];
(m.modes||[]).forEach(function(x){var img=x.images||{};
if(img.max)perlu.push(img.min?img.min+'-'+img.max+' foto':'foto opsional');
if(x.video)perlu.push(x.video.required?'video acuan wajib':'video acuan');
if(x.audio)perlu.push(x.audio.required?'audio acuan wajib':'audio acuan');});
perlu=[...new Set(perlu)];
if(!perlu.length)perlu.push('prompt saja');
var dur=[...new Set((m.varian||[]).map(function(v){return v.durasi}).filter(Boolean))].sort(function(a,b){return a-b});
return perlu.join(' · ')+(m.per_detik?' · maks 60 detik · harga per detik':(dur.length?' · durasi '+dur.join('/')+' detik':''))}
function rentangHarga(m){var v=(m.varian||[]).filter(function(x){return x.tersedia&&x.harga>0}).map(function(x){return x.harga});
if(!v.length)return 'Tidak tersedia';
var lo=Math.min.apply(null,v),hi=Math.max.apply(null,v);
return (lo===hi?fmt(lo)+' kredit':fmt(lo)+'–'+fmt(hi)+' kredit')+(m.per_detik?'/detik':'')}
function renderModels(){perbaruiJumlahModel();
var cari=(el('pmModelCari').value||'').toLowerCase();
var daftar=modelsWeb.filter(function(m){return jenisModel(m)===studioJenis&&(studioTier==='semua'||(m.tier==='premium'?'premium':'standar')===studioTier)&&(!cari||(m.nama+' '+(m.deskripsi||'')).toLowerCase().indexOf(cari)>=0)});
daftar.sort(function(a,b){return hargaUrut(a)-hargaUrut(b)});
el('pmModels').innerHTML=daftar.length?daftar.map(function(m){
var badge=m.tier==='premium'?'Premium':((hargaMulai(m)!=null&&hargaMulai(m)<=300)?'Low Price':'Ekonomis');
return '<button type="button" data-k="'+esc(m.key)+'" class="pmModel pm-model-row pm-model-card'+(m.key===modelPilih?' pilih':'')+'"><span class="pm-kartu-atas">'+ikonModel(m.nama)+'<b>'+esc(m.nama)+'</b><span class="pm-badge-model">'+badge+'</span></span><small>'+esc(m.deskripsi||'Model katalog PIN MEDIA.')+'</small><span class="pm-kebutuhan">'+esc({gambar:'Gambar',video:'Video',motion:'Motion Control',musik:'Audio'}[jenisModel(m)]||jenisModel(m))+' · '+esc(kebutuhanModel(m))+'</span><span class="pm-row-harga" style="margin-left:0;text-align:left">'+esc(rentangHarga(m))+'</span><span class="pm-pilih-btn">'+(m.key===modelPilih?'✓ Terpilih':'Pilih')+'</span></button>'}).join(''):'<p class="pm-sub" style="padding:8px 2px">Tidak ada model yang cocok. Coba kelas lain atau kata pencarian lain.</p>';
document.querySelectorAll('.pmModel').forEach(function(b){b.onclick=function(){pilihModel(b.dataset.k,false);tutupPopupModel()}});}
function bukaPopupModel(){renderModels();var pop=el('pmModelPopup');pop.classList.add('buka');pop.setAttribute('aria-hidden','false');setTimeout(function(){el('pmModelCari').focus({preventScroll:true})},60)}
function tutupPopupModel(){var pop=el('pmModelPopup');pop.classList.remove('buka');pop.setAttribute('aria-hidden','true')}
function bukaStudioJenis(jenis){studioJenis=jenis;
document.querySelectorAll('[data-studio-tab]').forEach(function(b){var a=b.dataset.studioTab===jenis;b.classList.toggle('aktif',a);b.setAttribute('aria-selected',a?'true':'false')});
var cocok=modelsWeb.filter(function(m){return jenisModel(m)===jenis});
cocok.sort(function(a,b){return ((a.tier==='premium')-(b.tier==='premium'))||hargaUrut(a)-hargaUrut(b)});
if(cocok.length&&(jenisModel(modelAktif()||{})!==jenis))pilihModel(cocok[0].key,false);else renderModels();
buka('studio');}
var HALAMAN={dashboard:['dashboard','Dashboard'],studio:['studio-kreasi','Studio Kreasi'],karakter:['studio-karakter','Studio Karakter'],riwayat:['riwayat','Riwayat'],aset:['aset-saya','Aset Saya'],posting:['posting-karya','Posting Karya'],autopost:['auto-post','Auto Post'],editing:['ai-editing','AI Editing'],prompt:['buat-prompt-ai','Buat Prompt AI'],faceless:['video-faceless','Video Faceless'],remake:['remake-video','Remake Video'],motion:['motion-grafis','Motion Grafis'],gudang:['prompt-tool','Prompt Tool'],gudangpribadi:['gudang-prompt-pribadi','Gudang Prompt Pribadi'],galeri:['galeri-kreator','Galeri Kreator'],afiliasi:['kreator-afiliasi','Kreator & Afiliasi'],topup:['top-up-langganan','Top up & Langganan'],harga:['daftar-harga-model','Daftar Harga Model'],downloader:['video-downloader','Video Downloader'],kalodata:['integrasi-kalodata','Kalodata'],devapi:['developer-api','Developer API'],support:['bantuan-tiket','Bantuan & Tiket'],profil:['profil','Profil Saya']};
var HALAMAN_ADMIN={ringkasan:['ringkasan','Ringkasan Admin'],order:['order-pembayaran','Order & Pembayaran'],pencairan:['pencairan-poin','Pencairan Poin'],harga:['harga-margin','Harga & Margin'],stok:['stok-render','Stok Render'],tiket:['tiket-support','Tiket Support'],pengguna:['pengguna','Pengguna']};
function slugKeView(slug,admin){if(!admin&&slug==='gudang-prompt')return 'gudang';var m=admin?HALAMAN_ADMIN:HALAMAN;for(var k in m)if(m[k][0]===slug)return k;return null}
function setHash(hash){if(location.hash!==hash)history.pushState(null,'',hash)}
var scrollHalaman={},halamanAktif=null;
function masukApp(){document.body.classList.add('pm-app')}
function keluarApp(){document.body.classList.remove('pm-app');tutupDrawer();tutupPopupModel()}
function mainAktif(){return document.querySelector(el('studio-web').classList.contains('pm-admin')?'#pmAdminConsole .pm-main':'#pmStudio .pm-main')}
function simpanScroll(){var mn=mainAktif();if(mn&&halamanAktif)scrollHalaman[halamanAktif]=mn.scrollTop}
function pulihkanScroll(kunci){var mn=mainAktif();if(mn)mn.scrollTop=scrollHalaman[kunci]||0}
function tutupDrawer(){document.querySelectorAll('.pm-side').forEach(function(x){x.classList.remove('buka')});var s=el('pmSideScrim');if(s)s.classList.remove('buka');var b=el('pmAppBurger');if(b)b.setAttribute('aria-expanded','false')}
function bukaDrawer(){var side=document.querySelector(el('studio-web').classList.contains('pm-admin')?'#pmAdminConsole .pm-side':'#pmStudio .pm-side');if(!side)return;var buka=!side.classList.contains('buka');tutupDrawer();if(buka){side.classList.add('buka');el('pmSideScrim').classList.add('buka');el('pmAppBurger').setAttribute('aria-expanded','true')}}
function buka(view,lewatiHash){
if(!HALAMAN[view])view='dashboard';
if(!sudahMasuk&&MENU_PRIBADI[view]){wajibMasuk('membuka '+HALAMAN[view][1]);return}
el('studio-web').classList.remove('pm-login-buka');
masukApp();simpanScroll();halamanAktif='user:'+view;el('pmPageTitle').textContent=HALAMAN[view][1];
if(!lewatiHash)setHash('#/'+HALAMAN[view][0]);
document.title=HALAMAN[view][1]+' — PIN MEDIA AI';
document.querySelectorAll('.pm-menu[data-view]').forEach(function(b){var a=b.dataset.view===view;b.classList.toggle('aktif',a);if(a)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
document.querySelectorAll('[data-panel]').forEach(function(p){var a=p.dataset.panel===view;p.style.display=a?'block':'none';p.setAttribute('aria-hidden',a?'false':'true')});
document.querySelectorAll('[data-bottom]').forEach(function(b){var a=b.dataset.bottom===view;b.classList.toggle('aktif',a);if(a)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
tutupDrawer();tutupPopupModel();pulihkanScroll(halamanAktif);
if(view==='dashboard')muatDashboard();
if(view==='studio')muatRiwayatRender();
if(view==='riwayat')riwayat();
if(view==='aset')muatAset();
if(view==='afiliasi'||view==='topup')muatPoin();
if(view==='harga')muatHarga();
if(view==='karakter')muatKarakter();
if(view==='profil')muatProfil();
if(view==='posting')muatPosting();
if(view==='autopost')muatAuto();
if(view==='galeri')muatGaleri();
if(view==='topup')muatTopup();
if(view==='devapi'){muatApiKeys();muatWebhooks();}
if(view==='motion')muatMotion();
if(view==='faceless')muatFaceless();
if(view==='remake')muatRemake();
if(view==='gudang')muatPromptTool();
if(view==='gudangpribadi')muatGudangPribadi();
if(view==='support')muatTiketSupport();
}
document.querySelectorAll('.pm-menu[data-view]').forEach(function(b){b.onclick=function(){buka(b.dataset.view)}});
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-goto]');if(b)buka(b.dataset.goto)});
document.querySelectorAll('[data-bottom]').forEach(function(b){b.onclick=function(){buka(b.dataset.bottom)}});
document.querySelectorAll('[data-studio-jenis]').forEach(function(b){b.onclick=function(){bukaStudioJenis(b.dataset.studioJenis)}});
document.querySelectorAll('[data-studio-tab]').forEach(function(b){b.onclick=function(){bukaStudioJenis(b.dataset.studioTab)}});
el('pmModelCari').oninput=function(){el('pmModelCariForm').value=this.value;renderModels()};
el('pmModelCariForm').oninput=function(){el('pmModelCari').value=this.value;renderModels()};
el('pmModelCariForm').onkeydown=function(e){if(e.key==='Enter'){e.preventDefault();bukaPopupModel()}};
el('pmGaleriModelBtn').onclick=bukaPopupModel;
el('pmModelPicker').onclick=bukaPopupModel;
el('pmPopupTutup').onclick=tutupPopupModel;
el('pmModelPopup').addEventListener('click',function(e){if(e.target===this)tutupPopupModel()});
document.querySelectorAll('[data-studio-tier]').forEach(function(b){b.onclick=function(){studioTier=b.dataset.studioTier;renderModels()}});
el('pmPrompt').oninput=function(){el('pmPromptHitung').textContent=fmt(el('pmPrompt').value.length)+' / 5.000'};
['pmRasio','pmDurasi','pmResolusi','pmJumlah','pmVideoStart'].forEach(function(id){if(el(id))el(id).onchange=perbaruiEstimasi});
el('pmCepatBuat').onclick=function(){el('pmPrompt').value=el('pmCepatPrompt').value;buka('studio');el('pmPrompt').focus()};
el('pmBottomMenu').onclick=bukaDrawer;
el('pmAppBurger').onclick=bukaDrawer;
el('pmSideScrim').onclick=tutupDrawer;
el('pmCreditPill').onclick=function(){buka('topup')};
el('pmTopAvatar').onclick=function(){buka('profil')};
document.addEventListener('keydown',function(e){if(e.key==='Escape'){tutupDrawer();tutupPopupModel();tutupSumber();
if(typeof tutupAuth==='function'&&authTerbuka()&&!sudahMasuk)tutupAuth()}});
function keStudio(prompt,jenis){
el('pmPrompt').value=prompt;el('pmPrompt').oninput();
bukaStudioJenis(['gambar','musik','motion'].indexOf(jenis)>=0?jenis:'video');
}

function fotoTerisi(){return mediaFoto.filter(Boolean)}
function ikonSlot(jenis){return jenis==='video'
?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10.5 5-3v9l-5-3"/></svg>'
:jenis==='audio'
?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18V6l10-2v11"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="15" r="2.5"/></svg>'
:'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg>'}
function labelSlotFoto(nomor){if(modePilih==='f2f')return nomor===0?'Start Frame':nomor===1?'End Frame':'Referensi '+(nomor+1);if(modePilih==='start_frame'&&nomor===0)return 'Start Frame';if(modePilih==='end_frame'&&nomor===0)return 'End Frame';return 'Referensi '+(nomor+1)}
function slotKosong(jenis,nomor,aktif,catatan){
var label=jenis==='image'?labelSlotFoto(nomor):'Referensi '+(nomor+1);
return '<div class="pm-slot'+(aktif?'':' nonaktif')+'" data-slot-'+jenis+'="'+nomor+'" role="button" tabindex="'+(aktif?'0':'-1')+'" aria-label="Upload '+label+'">'+ikonSlot(jenis)+'<b>'+label+'</b><small>'+esc(catatan)+'</small></div>'}
function slotTerisi(x,jenis,nomor){
var media=jenis==='image'?'<img src="'+esc(x.preview)+'" alt="">':jenis==='video'?'<video src="'+esc(x.preview)+'" muted playsinline></video>':'<span style="font-size:2.6rem;color:#e6c887">♪</span>';
return '<div class="pm-slot terisi" data-slot-'+jenis+'="'+nomor+'">'+media+'<span class="pm-slot-nama">'+(jenis==='image'?esc(labelSlotFoto(nomor))+' · ':'')+esc(x.nama)+'</span><button type="button" class="pm-slot-hapus" data-hapus-media="'+jenis+'" data-id="'+esc(x.id)+'" aria-label="Hapus referensi">×</button></div>'}
function renderMedia(){
var a=aturanAktif(),img=(a&&a.images)||{min:0,max:0},maks=Math.min(3,img.max||0);
var slot=[];
for(var i=0;i<3;i++){
var x=mediaFoto[i];
if(x)slot.push(slotTerisi(x,'image',i));
else slot.push(slotKosong('image',i,i<maks,i<maks?'Ketuk untuk upload foto':'Tidak dipakai mode ini'));
}
el('pmFotoList').innerHTML=slot.join('');
el('pmVideoList').innerHTML=mediaVideo?slotTerisi(mediaVideo,'video',0):slotKosong('video',0,true,'Ketuk untuk upload video gerakan / acuan');
el('pmAudioList').innerHTML=mediaAudio?slotTerisi(mediaAudio,'audio',0):slotKosong('audio',0,true,'Ketuk untuk upload audio acuan');
document.querySelectorAll('[data-slot-image]').forEach(function(box){
var nomor=+box.dataset.slotImage;
box.onclick=function(e){if(e.target.closest('[data-hapus-media]'))return;
if(nomor>=maks&&!mediaFoto[nomor]){el('pmStatus').textContent='Mode ini memakai maksimal '+maks+' foto referensi.';return}
slotFotoTarget=nomor;bukaSumber('image',nomor)};
box.onkeydown=function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();box.click()}};
box.addEventListener('dragover',function(e){e.preventDefault();box.classList.add('dragover')});
box.addEventListener('dragleave',function(){box.classList.remove('dragover')});
box.addEventListener('drop',function(e){e.preventDefault();box.classList.remove('dragover');slotFotoTarget=nomor;tanganiFiles(e.dataTransfer.files,'image',nomor)});});
[['video','pmFileVideo'],['audio','pmFileAudio']].forEach(function(x){
document.querySelectorAll('[data-slot-'+x[0]+']').forEach(function(box){
box.onclick=function(e){if(!e.target.closest('[data-hapus-media]'))bukaSumber(x[0],0)};
box.addEventListener('dragover',function(e){e.preventDefault();box.classList.add('dragover')});
box.addEventListener('dragleave',function(){box.classList.remove('dragover')});
box.addEventListener('drop',function(e){e.preventDefault();box.classList.remove('dragover');tanganiFiles(e.dataTransfer.files,x[0],0)});});});
document.querySelectorAll('[data-hapus-media]').forEach(function(b){b.onclick=function(e){e.stopPropagation();var j=b.dataset.hapusMedia;
if(j==='image'){var idx=mediaFoto.findIndex(function(x){return x&&x.id===b.dataset.id});if(idx>=0)mediaFoto[idx]=null;
while(mediaFoto.length&&!mediaFoto[mediaFoto.length-1])mediaFoto.pop();}
if(j==='video')mediaVideo=null;if(j==='audio')mediaAudio=null;renderMedia();perbaruiEstimasi();}});}
var pmUploadVideoTimer={};
function pmFormatUkuran(bytes){bytes=+bytes||0;if(!bytes)return '';if(bytes<1024)return bytes+' B';if(bytes<1048576)return (bytes/1024).toFixed(1).replace('.',',')+' KB';return (bytes/1048576).toFixed(1).replace('.',',')+' MB'}
function pmJenisFileMedia(file){var t=String((file&&file.type)||'').toLowerCase(),n=String((file&&file.name)||'').toLowerCase();
if(t.indexOf('video/')===0||/[.](mp4|mov|webm|m4v)$/.test(n))return 'video';
if(t.indexOf('audio/')===0||/[.](mp3|wav|m4a|ogg)$/.test(n))return 'audio';return 'image'}
function pmUploadVideoMulai(targetId,file,label){
var host=targetId?el(targetId):null;
if(!host)return {atur:function(){},proses:function(){},selesai:function(){},gagal:function(){}};
clearTimeout(pmUploadVideoTimer[targetId]);
var nama=(file&&file.name)||'Video',ukuran=pmFormatUkuran(file&&file.size);
host.innerHTML='<div class="pm-upload-video" role="progressbar" aria-label="Progres upload video" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">'
+'<div class="pm-upload-video-cincin" aria-hidden="true"><span class="pm-upload-video-ikon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3"/><path d="m10 9.5 4 2.5-4 2.5z" fill="currentColor" stroke="none"/></svg></span><span class="pm-upload-video-persen">0%</span><span class="pm-upload-video-centang">✓</span></div>'
+'<div class="pm-upload-video-info"><b>'+esc(label||'Mengunggah video')+'</b><small>'+esc(nama)+(ukuran?' · '+ukuran:'')+' · menyiapkan upload…</small><div class="pm-upload-video-track"><div class="pm-upload-video-fill"></div></div></div></div>';
var box=host.firstElementChild,persenEl=box.querySelector('.pm-upload-video-persen'),fill=box.querySelector('.pm-upload-video-fill'),info=box.querySelector('small'),judul=box.querySelector('b'),terakhir=-1,selesai=false;
function sembunyi(ms){clearTimeout(pmUploadVideoTimer[targetId]);pmUploadVideoTimer[targetId]=setTimeout(function(){if(host.contains(box))host.innerHTML=''},ms)}
function atur(persen,teks){if(selesai)return;
if(persen==null){persenEl.textContent='—';fill.classList.add('tak-tentu');box.removeAttribute('aria-valuenow')}
else{persen=Math.max(0,Math.min(100,Math.round(persen)));if(persen<terakhir)persen=terakhir;terakhir=persen;
persenEl.textContent=persen+'%';fill.classList.remove('tak-tentu');fill.style.width=persen+'%';box.setAttribute('aria-valuenow',String(persen))}
if(teks)info.textContent=nama+(ukuran?' · '+ukuran:'')+' · '+teks}
return {
atur:atur,
proses:function(){atur(100,'file terkirim, memproses di server PIN MEDIA…')},
selesai:function(){if(selesai)return;selesai=true;box.classList.add('selesai');judul.textContent='Video berhasil diunggah';info.textContent=nama+(ukuran?' · '+ukuran:'')+' · siap dipakai';fill.classList.remove('tak-tentu');fill.style.width='100%';box.setAttribute('aria-valuenow','100');sembunyi(1800)},
gagal:function(pesan){if(selesai)return;selesai=true;box.classList.add('gagal');judul.textContent='Upload video gagal';info.textContent=pesan||'Coba upload lagi.';sembunyi(5200)}
}}
function pmKirimFileXHR(url,method,file,headers,animasi){
return new Promise(function(resolve,reject){
var xhr=new XMLHttpRequest();xhr.open(method,url,true);xhr.withCredentials=true;
Object.keys(headers||{}).forEach(function(k){xhr.setRequestHeader(k,headers[k])});
if(xhr.upload){xhr.upload.onprogress=function(e){if(e.lengthComputable&&animasi)animasi.atur(e.loaded/e.total*100,'mengunggah ke server PIN MEDIA…')};
xhr.upload.onload=function(){if(animasi)animasi.proses()}}
xhr.onload=function(){var d={};try{d=JSON.parse(xhr.responseText||'{}')}catch(e){}
resolve({ok:xhr.status>=200&&xhr.status<300,status:xhr.status,data:d})};
xhr.onerror=function(){reject(new Error('Koneksi upload terputus. Coba lagi.'))};
xhr.onabort=function(){reject(new Error('Upload video dibatalkan.'))};
xhr.send(file)})}
async function unggahMedia(file,jenis,opsi){opsi=opsi||{};if(wajibMasuk('upload referensi'))throw new Error('Masuk dulu untuk upload referensi.');var batas=jenis==='image'?20:jenis==='video'?100:30;
if(file.size>batas*1024*1024)throw new Error(file.name+' melewati batas '+batas+' MB.');
el('pmStatus').textContent='Mengunggah '+file.name+'…';
var animasi=jenis==='video'?pmUploadVideoMulai(opsi.targetId||'pmStudioUploadVideoAnim',file,opsi.label||'Mengunggah video referensi'):null;
try{
if(jenis==='video'){
var hasil=await pmKirimFileXHR('/api/web/upload','POST',file,{'X-Pinmedia-Web':'1','X-File-Name':encodeURIComponent(file.name),'Content-Type':file.type||'application/octet-stream'},animasi);
if(!hasil.ok)throw new Error(hasil.data.error||'Upload gagal.');
animasi.selesai();
return {id:hasil.data.id,kind:hasil.data.kind||jenis,nama:file.name,size:file.size,duration_seconds:hasil.data.duration_seconds||null,preview:URL.createObjectURL(file)}}
var r=await fetch('/api/web/upload',{method:'POST',headers:{'X-Pinmedia-Web':'1','X-File-Name':encodeURIComponent(file.name),'Content-Type':file.type||'application/octet-stream'},credentials:'same-origin',body:file});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Upload gagal.');
return {id:d.id,kind:d.kind||jenis,nama:file.name,size:file.size,preview:URL.createObjectURL(file)}
}catch(e){if(animasi)animasi.gagal(e.message||'Upload gagal.');throw e}}
async function tanganiFiles(files,jenis,slot){try{
var daftar=[].slice.call(files);
if(!daftar.length)return;
if(jenis==='image'){
var a=aturanAktif(),maks=Math.min(3,((a&&a.images&&a.images.max)||3));
var tujuan=(slot==null?slotFotoTarget:slot);
if(tujuan>=maks){el('pmStatus').textContent='Mode ini memakai maksimal '+maks+' foto referensi.';return}
var hasil=await unggahMedia(daftar[0],'image');
mediaFoto[tujuan]=hasil;
}else{
var hasil2=await unggahMedia(daftar[0],jenis);
if(jenis==='video')mediaVideo=hasil2;else mediaAudio=hasil2;
}
renderMedia();perbaruiEstimasi();el('pmStatus').textContent='Media referensi siap.';}catch(e){el('pmStatus').textContent=e.message||'Upload gagal.'}}
el('pmFileFoto').onchange=function(){tanganiFiles(this.files,'image',slotFotoTarget);this.value=''};
el('pmFileVideo').onchange=function(){tanganiFiles(this.files,'video',0);this.value=''};
el('pmFileAudio').onchange=function(){tanganiFiles(this.files,'audio',0);this.value=''};

/* ===== Studio: hasil, riwayat render, sumber referensi, audio ===== */
function waktuRelatif(ts){if(!ts)return '';var d=Math.max(0,Math.floor(Date.now()/1000)-ts);
if(d<60)return 'baru saja';if(d<3600)return Math.floor(d/60)+' menit lalu';
if(d<86400)return Math.floor(d/3600)+' jam lalu';if(d<2592000)return Math.floor(d/86400)+' hari lalu';
return new Date(ts*1000).toLocaleDateString('id-ID')}
function mediaHasilHtml(o){var j=jenisKarya(o);
if(j==='video')return '<video src="'+esc(o.url)+'" controls playsinline preload="metadata" style="width:100%;border-radius:14px;background:#000"></video>';
if(j==='musik')return '<div class="pm-social-audio"><div style="text-align:center"><div style="font-size:2.4rem;color:#e6c887">♪</div><audio src="'+esc(o.url)+'" controls preload="metadata" style="width:100%"></audio></div></div>';
return '<img src="'+esc(o.url)+'" alt="Hasil generate" style="width:100%;border-radius:14px">'}
function aksiHasilHtml(o){return '<button type="button" class="pm-btn2" data-hasil-ulang="'+esc(o.order_id)+'">Gunakan Kembali</button>'
+'<button type="button" class="pm-btn2" data-hasil-salin="'+esc(o.order_id)+'">Salin Prompt</button>'
+'<a class="pm-btn2" href="'+esc(o.url)+'" download target="_blank" rel="noopener">Unduh HD</a>'
+'<button type="button" class="pm-btn2" data-hasil-jual="'+esc(o.order_id)+'">Jual Template</button>'
+'<button type="button" class="pm-btn2" data-hasil-besar="'+esc(o.order_id)+'">Perbesar</button>'}
function tampilHasilOrder(o){if(!o||!o.url)return;hasilOrderAktif=o;
el('pmHasil').innerHTML=mediaHasilHtml(o);
el('pmHasilMeta').innerHTML='<p class="pm-hasil-meta"><b>'+esc(o.model||'Hasil render')+'</b>'
+(o.harga?' · '+fmt(o.harga)+' kredit':'')+(tanggalOrder(o)?' · '+esc(tanggalOrder(o)):'')
+'<br>'+(o.prompt?esc(o.prompt):'(Tanpa prompt)')+'</p>';
el('pmHasilAksi').innerHTML=aksiHasilHtml(o);
document.querySelectorAll('[data-render-oid]').forEach(function(b){b.classList.toggle('aktif',b.dataset.renderOid===o.order_id)});}
function orderDariCache(oid){return ordersCache.filter(function(x){return x.order_id===oid})[0]||(hasilOrderAktif&&hasilOrderAktif.order_id===oid?hasilOrderAktif:null)}
document.addEventListener('click',function(e){
var u=e.target.closest?e.target.closest('[data-hasil-ulang]'):null;
if(u){var o=orderDariCache(u.dataset.hasilUlang);if(!o)return;
el('pmPrompt').value=o.prompt||'';el('pmPrompt').oninput();
if(o.model_key&&modelsWeb.some(function(m){return m.key===o.model_key}))pilihModel(o.model_key,true);
else bukaStudioJenis(jenisKarya(o));
el('pmStatus').textContent='Prompt dan model hasil sebelumnya dimuat. Ganti referensi lalu Generate Sekarang.';return}
var cp=e.target.closest?e.target.closest('[data-hasil-salin]'):null;
if(cp){var o2=orderDariCache(cp.dataset.hasilSalin);salinTeks((o2&&o2.prompt)||'',el('pmStatus'),'Prompt tersalin.');return}
var jl=e.target.closest?e.target.closest('[data-hasil-jual]'):null;
if(jl){if(wajibMasuk('menjual template'))return;var oid=jl.dataset.hasilJual;
buka('posting');setTimeout(function(){el('pmPostingPilih').value=oid;
el('pmPostingAkses').value='berbayar';el('pmPostingHarga').disabled=false;
el('pmPostingStatus').textContent='Atur judul, harga formula, dan panduan kreator. Pembagian royalti 80% kreator : 20% PIN MEDIA.'},350);return}
var bs=e.target.closest?e.target.closest('[data-hasil-besar]'):null;
if(bs){var media=el('pmHasil').querySelector('video,img');
if(media&&media.requestFullscreen)media.requestFullscreen().catch(function(){});
else{var o3=orderDariCache(bs.dataset.hasilBesar);if(o3)window.open(o3.url,'_blank','noopener')}}});
async function muatRiwayatRender(){var box=el('pmRiwayatRender');if(!box)return;
if(!sudahMasuk){box.innerHTML='<div class="pm-dash-empty">Masuk untuk melihat riwayat hasil render kamu.</div>';
el('pmRiwayatRenderJumlah').textContent='';return}
try{var orders=await ambilOrders();
var list=orders.filter(function(o){return renderFilter==='semua'||jenisKarya(o)===renderFilter});
el('pmRiwayatRenderJumlah').textContent='· '+fmt(list.length)+' hasil';
box.innerHTML=list.length?'<div class="pm-thumb-grid">'+list.slice(0,24).map(function(o){var j=jenisKarya(o);
var media=!o.url?'<div class="pm-thumb-audio">'+esc(labelStatusOrder(o.status))+'</div>'
:j==='video'?'<video class="pm-video-lazy" data-src="'+esc(o.url)+'" muted playsinline preload="none" onloadedmetadata="pmSesuaikanMedia(this)"></video>'
:j==='musik'?'<div class="pm-thumb-audio">♪</div>'
:'<img src="'+esc(o.url)+'" alt="" loading="lazy">';
return '<button type="button" class="pm-thumb" data-render-oid="'+esc(o.order_id)+'">'+media
+'<span><b>'+esc(o.model)+'</b><br><small>'+esc(labelStatusOrder(o.status))+' · '+fmt(o.harga)+' kredit · '+esc(waktuRelatif(o.dibuat))+'</small></span></button>'}).join('')+'</div>'
:'<div class="pm-dash-empty">Belum ada hasil render. Generate pertamamu tampil di sini.</div>';
box.querySelectorAll('[data-render-oid]').forEach(function(b){b.onclick=function(){
var o=orderDariCache(b.dataset.renderOid);if(o&&o.url)tampilHasilOrder(o);
else if(o)el('pmStatus').textContent='Hasil ini berstatus '+o.status+'.';}});
if(!hasilOrderAktif){var sukses=orders.filter(function(o){return o.status==='succeeded'&&o.url})[0];
if(sukses)tampilHasilOrder(sukses);}
}catch(e){box.innerHTML='<div class="pm-dash-empty">Riwayat render gagal dimuat.</div>'}}
document.querySelectorAll('[data-render-filter]').forEach(function(b){b.onclick=function(){
renderFilter=b.dataset.renderFilter;
document.querySelectorAll('[data-render-filter]').forEach(function(x){x.classList.toggle('aktif',x===b)});
muatRiwayatRender()}});
el('pmRiwayatRenderSegarkan').onclick=muatRiwayatRender;
/* Sumber referensi: upload lokal / Aset Saya / URL */
function slotKosongPertama(jenis){if(jenis!=='image')return 0;
var a=aturanAktif(),maks=Math.min(3,((a&&a.images&&a.images.max)||3));
for(var i=0;i<maks;i++)if(!mediaFoto[i])return i;return 0}
function pasangMediaReferensi(jenis,slot,x){
if(jenis==='image')mediaFoto[slot]=x;
else if(jenis==='video')mediaVideo=x;else mediaAudio=x;
renderMedia();perbaruiEstimasi();el('pmStatus').textContent='Media referensi siap: '+x.nama;}
function bukaSumber(jenis,slot){if(wajibMasuk('memilih referensi'))return;
sumberTarget={jenis:jenis,slot:slot==null?slotKosongPertama(jenis):slot};
var nama={image:'Foto',video:'Video',audio:'Audio'}[jenis]||'Media';
el('pmSumberJudul').textContent='Referensi '+nama;
el('pmSumberSub').textContent=jenis==='video'
?'Upload lokal, ambil dari Aset Saya, atau tempel URL file / link TikTok, Instagram Reels, Facebook Reels publik milikmu/berizin. Link YouTube sementara tidak tersedia, unggah file-nya saja.'
:'Upload lokal, ambil dari Aset Saya, atau tempel URL file media langsung milikmu/berizin.';
el('pmSumberStatus').textContent='';el('pmSumberAset').innerHTML='';
el('pmSumberUrlBox').style.display='none';el('pmSumberHak').checked=false;
var pop=el('pmSumberPopup');pop.classList.add('buka');pop.setAttribute('aria-hidden','false');}
function tutupSumber(){var pop=el('pmSumberPopup');if(pop){pop.classList.remove('buka');pop.setAttribute('aria-hidden','true')}}
el('pmSumberTutup').onclick=tutupSumber;
el('pmSumberPopup').addEventListener('click',function(e){if(e.target===this)tutupSumber()});
el('pmSumberUpload').onclick=function(){tutupSumber();
el(sumberTarget.jenis==='image'?'pmFileFoto':sumberTarget.jenis==='video'?'pmFileVideo':'pmFileAudio').click()};
document.querySelectorAll('[data-sumber]').forEach(function(b){b.onclick=function(){
if(wajibMasuk('upload referensi'))return;
slotFotoTarget=slotKosongPertama(b.dataset.sumber);
el(b.dataset.sumber==='image'?'pmFileFoto':b.dataset.sumber==='video'?'pmFileVideo':'pmFileAudio').click()}});
document.querySelectorAll('[data-sumber-aset]').forEach(function(b){b.onclick=function(){
bukaSumber(b.dataset.sumberAset,null);el('pmSumberAsetBtn').click()}});
document.querySelectorAll('[data-sumber-url]').forEach(function(b){b.onclick=function(){
bukaSumber(b.dataset.sumberUrl,null);el('pmSumberUrlBtn').click()}});
el('pmSumberUrlBtn').onclick=function(){el('pmSumberAset').innerHTML='';
el('pmSumberUrlBox').style.display='block';el('pmSumberUrl').focus({preventScroll:true})};
el('pmSumberAsetBtn').onclick=async function(){el('pmSumberUrlBox').style.display='none';
var jenis=sumberTarget.jenis,cari=jenis==='image'?'gambar':jenis==='video'?'video':'musik';
el('pmSumberAset').innerHTML='<p class="pm-sub">Memuat Aset Saya…</p>';
try{var orders=(await ambilOrders()).filter(function(o){return o.status==='succeeded'&&o.url&&jenisKarya(o)===cari});
el('pmSumberAset').innerHTML=orders.length?orders.slice(0,30).map(function(o){
var media=cari==='video'?'<video class="pm-video-lazy" data-src="'+esc(o.url)+'" muted playsinline preload="none" onloadedmetadata="pmSesuaikanMedia(this)"></video>'
:cari==='musik'?'<span style="width:58px;height:44px;display:grid;place-items:center;font-size:1.4rem;color:#e6c887;background:#201b13;border-radius:9px;flex:none">♪</span>'
:'<img src="'+esc(o.url)+'" alt="" loading="lazy">';
return '<button type="button" class="pm-sumber-aset" data-aset-ref="'+esc(o.order_id)+'">'+media
+'<span><b>'+esc(o.model)+'</b><small>'+esc(waktuRelatif(o.dibuat))+' · '+esc((o.prompt||'').slice(0,70))+'</small></span></button>'}).join('')
:'<p class="pm-sub">Belum ada aset '+cari+' berhasil. Generate atau upload dulu.</p>';
el('pmSumberAset').querySelectorAll('[data-aset-ref]').forEach(function(b){b.onclick=function(){
imporReferensi({order_id:b.dataset.asetRef})}});
}catch(e){el('pmSumberAset').innerHTML='<p class="pm-sub">Aset gagal dimuat.</p>'}};
el('pmSumberUrlAmbil').onclick=function(){
if(!el('pmSumberHak').checked){el('pmSumberStatus').textContent='Centang pernyataan hak dulu ya.';return}
imporReferensi({url:el('pmSumberUrl').value.trim(),hak:true})};
async function imporReferensi(payload){var btn=el('pmSumberUrlAmbil');btn.disabled=true;
el('pmSumberStatus').textContent='Mengambil media referensi…';
var animasi=sumberTarget.jenis==='video'?pmUploadVideoMulai('pmSumberUploadVideoAnim',{name:payload.url?'Video dari URL':'Video dari Aset Saya',size:0},'Mengambil video referensi'):null;
if(animasi)animasi.atur(null,'mengambil dan memproses video…');
try{var r=await apiPost('/api/web/reference/import',
Object.assign({kind:sumberTarget.jenis},payload));
if(!r.ok){if(animasi)animasi.gagal(r.data.error||'Media gagal diambil.');el('pmSumberStatus').textContent=r.data.error||'Media gagal diambil.';return}
if(animasi)animasi.selesai();
pasangMediaReferensi(sumberTarget.jenis,sumberTarget.slot,
{id:r.data.id,kind:r.data.kind,nama:r.data.nama||'Referensi',duration_seconds:r.data.duration_seconds||null,preview:r.data.preview||''});
tutupSumber();
}catch(e){if(animasi)animasi.gagal('Media gagal diambil. Coba lagi.');el('pmSumberStatus').textContent='Media gagal diambil. Coba lagi.'}
finally{btn.disabled=false}}
/* Audio: simple/custom, gaya, judul, vokal, acak */
document.querySelectorAll('[data-audio-mode]').forEach(function(b){b.onclick=function(){
audioMode=b.dataset.audioMode;
document.querySelectorAll('[data-audio-mode]').forEach(function(x){x.classList.toggle('aktif',x===b)});
renderMode()}});
document.querySelectorAll('[data-audio-vokal]').forEach(function(b){b.onclick=function(){
audioVokal=b.dataset.audioVokal;
document.querySelectorAll('[data-audio-vokal]').forEach(function(x){x.classList.toggle('aktif',x===b)})}});
document.querySelector('[data-audio-acak]').onclick=function(){
var ide=['lagu pop akustik tentang pulang kampung saat senja','balada piano tentang rindu yang belum selesai','lagu dangdut koplo ceria tentang pasar pagi','musik lo-fi santai untuk menemani kerja malam','lagu rock semangat tentang berani memulai lagi','keroncong modern tentang kota tua dan kenangan'];
el('pmPrompt').value=ide[Math.floor(Math.random()*ide.length)];el('pmPrompt').oninput();el('pmPrompt').focus()};
function promptFinalStudio(){var dasar=el('pmPrompt').value.trim();
if(studioJenis!=='musik')return dasar;
var bagian=[];
if(el('pmAudioJudul').value.trim())bagian.push('Judul lagu: '+el('pmAudioJudul').value.trim());
if(el('pmAudioGaya').value.trim())bagian.push('Gaya musik: '+el('pmAudioGaya').value.trim());
bagian.push(audioVokal==='Instrumental'?'Instrumental, tanpa vokal':'Vokal '+audioVokal.toLowerCase()+' bahasa Indonesia');
bagian.push(audioMode==='custom'?'Lirik:\\n'+dasar:dasar);
return bagian.filter(Boolean).join('\\n')}

/* ===== Animasi proses render bersama ===== */
function renderProsesHtml(o,judul){
o=o||{};var prog=(o.progress===null||o.progress===undefined||o.progress==='')?null:Math.max(0,Math.min(100,+o.progress||0));
var antre=(o.queue_ahead===null||o.queue_ahead===undefined)?null:+o.queue_ahead;
var tahap=antre>0?0:(prog===null?1:(prog>=90?3:2));
var nama=['Antrean','Menyiapkan','Render','Menyelesaikan'];
var meta=[];
if(antre!==null)meta.push(antre>0?('Antrean di depan: '+fmt(antre)+'.'):'Tidak ada antrean di depan.');
meta.push(prog===null?'Persen belum tersedia dari sistem render, bar bergerak sebagai penanda proses.':'Persen dari status sistem render PIN MEDIA.');
if(o.deadline)meta.push('Batas waktu sistem: '+new Date(o.deadline*1000).toLocaleString('id-ID')+'.');
meta.push('Halaman boleh ditinggal; hasil masuk Riwayat & Aset Saya.');
var bar=prog===null?'<div class="pm-render-fill tak-tentu"></div>':'<div class="pm-render-fill" style="width:'+prog+'%"></div>';
var aria=prog===null?' role="progressbar" aria-label="Render berjalan, persen belum tersedia"':' role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="'+prog+'" aria-label="Progres render '+prog+' persen"';
return '<div class="pm-render-proses" role="status" aria-live="polite"><div class="pm-render-atas"><div class="pm-render-cincin"><span class="pm-render-persen">'+(prog===null?'•••':prog+'%')+'</span></div><b>'+esc(judul||'Sedang dirender')+' · '+nama[tahap]+'</b></div><div class="pm-render-track"'+aria+'>'+bar+'</div><div class="pm-render-tahap">'+nama.map(function(n,i){return '<span class="'+(i<tahap?'selesai':i===tahap?'aktif':'')+'"><i></i>'+n+'</span>'}).join('')+'</div><p class="pm-render-meta">'+esc(meta.join(' '))+'</p></div>'}
function tampilProsesRender(id,o,judul){var x=el(id);if(x)x.innerHTML=renderProsesHtml(o,judul)}
function sembunyiProsesRender(id){var x=el(id);if(x)x.innerHTML=''}

/* ===== Motion Grafis ===== */
var mgOpsi=null,mgGaya='otomatis',mgMedia=[],mgDraft=null,mgPoll=null;
function mgStatus(t){el('pmMgStatus').textContent=t||''}
function mgGayaAktif(){return (mgOpsi&&mgOpsi.gaya||[]).filter(function(x){return x.key===mgGaya})[0]||null}
function mgDurasiAktif(){var d=+el('pmMgDurasi').value||30;return (mgOpsi&&mgOpsi.durasi||[]).filter(function(x){return x.duration===d})[0]||null}
function mgHargaEstimasi(){
if(!mgOpsi)return 0;
var dur=mgDurasiAktif(),ai=el('pmMgPenulis').value||'haiku',g=mgGayaAktif();
if(!dur)return 0;
var harga=(dur.harga&&dur.harga[ai])||0;
if(g&&g.tambahan)harga+=g.tambahan;
if(el('pmMgNews').checked&&mgOpsi.konteks_terbaru_tambahan)harga+=mgOpsi.konteks_terbaru_tambahan[ai]||0;
return harga;}
function mgPerbarui(){
if(!mgOpsi)return;
var g=mgGayaAktif(),dur=mgDurasiAktif(),ai=el('pmMgPenulis').value;
document.querySelectorAll('[data-mg-gaya]').forEach(function(b){b.classList.toggle('aktif',b.dataset.mgGaya===mgGaya);b.setAttribute('aria-pressed',b.dataset.mgGaya===mgGaya?'true':'false')});
var suara=el('pmMgSuara');
Array.prototype.forEach.call(suara.options,function(o){
var khusus=o.value==='budi';
o.disabled=mgGaya==='cerita'?['budi','ayu'].indexOf(o.value)<0:khusus;});
if(mgGaya==='cerita'&&['budi','ayu'].indexOf(suara.value)<0)suara.value='budi';
if(mgGaya!=='cerita'&&suara.value==='budi')suara.value='arnold';
var gayaAktif=mgGayaAktif();
el('pmMgContohBox').style.display=gayaAktif&&gayaAktif.ada_contoh?'block':'none';
if(!(gayaAktif&&gayaAktif.ada_contoh)){var cv=el('pmMgContohVideo');cv.pause();cv.removeAttribute('src');cv.style.display='none';el('pmMgContohBtn').textContent='Lihat contoh gaya ini'}
var suaraAktif=(mgOpsi.suara||[]).filter(function(x){return x.key===suara.value})[0];
el('pmMgSuaraContoh').style.display=suaraAktif&&suaraAktif.ada_contoh?'flex':'none';
if(!(suaraAktif&&suaraAktif.ada_contoh)){var ca=el('pmMgSuaraAudio');ca.pause();ca.removeAttribute('src');ca.style.display='none'}
var news=el('pmMgNews');
var newsBisa=!!mgOpsi.konteks_terbaru_tersedia&&ai!=='gemini'&&mgGaya!=='stickman';
news.disabled=!newsBisa;if(!newsBisa)news.checked=false;
var tambahNews=mgOpsi.konteks_terbaru_tambahan?mgOpsi.konteks_terbaru_tambahan[ai]:0;
el('pmMgNewsHarga').textContent=!mgOpsi.konteks_terbaru_tersedia?'Sedang tidak tersedia.':(ai==='gemini'?'Pilih Penulis Standar/Detail/Premium untuk mengaktifkan.':(mgGaya==='stickman'?'Gaya Stickman belum mendukungnya.':('Tambahan '+fmt(tambahNews||0)+' kredit.')));
var pakaiMedia=!g||g.pakai_media!==false;
el('pmMgMediaCard').style.opacity=pakaiMedia?'1':'.55';
el('pmMgUpload').disabled=!pakaiMedia;
el('pmMgMediaInfo').textContent=pakaiMedia?('Upload logo, screenshot, atau foto produkmu (maks '+(dur?dur.media_total:3)+' media, '+(dur?dur.media_video:1)+' video maks 10 detik; foto maks 20 MB, video maks 100 MB). AI memilahnya otomatis: logo tampil utuh di judul/penutup, screenshot masuk bingkai HP/browser, foto masuk bingkai atau latar. Tanpa logo pun aman.'):'Gaya ini belum memakai foto/video/logo sendiri. Pilih gaya lain bila ingin memakai media sendiri.';
var harga=mgHargaEstimasi();
el('pmMgHarga').textContent='Render '+fmt(harga)+' kredit';
var rincian=[];
if(dur)rincian.push('durasi+penulis '+fmt((dur.harga&&dur.harga[ai])||0));
if(g&&g.tambahan)rincian.push('gaya +'+fmt(g.tambahan));
if(el('pmMgNews').checked&&tambahNews)rincian.push('Konteks Terbaru +'+fmt(tambahNews));
el('pmMgSaldo').textContent=(sudahMasuk?('Saldo kamu '+fmt(saldoWeb)+' kredit · '):'Guest bisa melihat template & harga · ')+(rincian.length?rincian.join(' · ')+' · ':'')+'naskah gratis · kredit baru dipotong saat render disetujui · render gagal = kredit kembali';
el('pmMgBuat').textContent=sudahMasuk?'Buat Naskah Gratis':'Masuk untuk Buat Naskah';
var tg=el('pmMgTelegram');tg.disabled=!telegramTerhubung;
el('pmMgTelegramInfo').textContent=telegramTerhubung?'Hasil render juga dikirim ke bot Telegram yang terhubung.':'Belum terhubung. Sambungkan akun bot di Profil Saya untuk mengaktifkan.';
}
async function muatMotion(){
mgPerbarui();
if(mgOpsi){mgMuatDraft();return}
try{
var r=await fetch('/api/web/motion/options',{cache:'no-store'});
if(!r.ok)throw new Error('opsi');
mgOpsi=await r.json();
el('pmMgGaya').innerHTML=mgOpsi.gaya.map(function(g){
return '<button type="button" data-mg-gaya="'+esc(g.key)+'" aria-pressed="false"><b>'+esc(g.label)+'</b><span>'+esc(g.deskripsi)+'</span>'+(g.tambahan?'<em>+'+fmt(g.tambahan)+' kredit</em>':'')+'</button>'}).join('');
document.querySelectorAll('[data-mg-gaya]').forEach(function(b){b.onclick=function(){mgGaya=b.dataset.mgGaya;mgPerbarui()}});
el('pmMgDurasi').innerHTML=mgOpsi.durasi.map(function(d){
return '<option value="'+d.duration+'">'+esc(d.label)+' · hasil '+(d.result_seconds?d.result_seconds[0]+'–'+d.result_seconds[1]:d.duration)+' dtk · mulai '+fmt(Math.min.apply(null,Object.values(d.harga||{x:0})))+' kredit</option>'}).join('');
el('pmMgSuara').innerHTML=mgOpsi.suara.map(function(s){return '<option value="'+esc(s.key)+'">'+esc(s.label)+' — '+esc(s.deskripsi)+(s.khusus_cerita?' · khusus Kartun Cerita':'')+'</option>'}).join('');
el('pmMgPenulis').innerHTML=mgOpsi.penulis.map(function(p){return '<option value="'+esc(p.key)+'"'+(p.key==='haiku'?' selected':'')+'>'+esc(p.label)+(p.tambahan?' · +'+fmt(p.tambahan)+' kredit':' · harga dasar')+'</option>'}).join('');
mgPerbarui();mgMuatDraft();
}catch(e){el('pmMgGaya').innerHTML='<p class="pm-sub">Template gagal dimuat. Muat ulang halaman.</p>';mgStatus('Opsi Motion Grafis gagal dimuat.');}
}
async function mgMuatDraft(){
if(!sudahMasuk){el('pmMgDraftTerakhir').style.display='none';return}
try{
var r=await fetch('/api/web/motion/drafts',{cache:'no-store',credentials:'same-origin'});
if(!r.ok)return;
var d=await r.json(),list=d.draft||[];
el('pmMgDraftTerakhir').style.display=list.length?'block':'none';
el('pmMgDraftList').innerHTML=list.map(function(x){
var status={draft:'Draft naskah',processing:'Sedang render',completed:'Selesai',succeeded:'Selesai',failed:'Gagal · kredit kembali',rejected:'Ditolak · kredit kembali'}[x.status]||x.status;
return '<button type="button" data-mg-draft="'+esc(x.id)+'"><b>'+esc(x.title||x.topic||'Motion Grafis')+'</b><small>'+esc(x.style_label||x.style||'')+' · '+esc(x.duration||'')+' detik · '+esc(status)+' · '+fmt(x.harga||0)+' kredit</small></button>'}).join('');
document.querySelectorAll('[data-mg-draft]').forEach(function(b){b.onclick=function(){mgLanjutkanDraft(b.dataset.mgDraft)}});
}catch(e){}}
async function mgLanjutkanDraft(id){
try{
var r=await fetch('/api/web/motion/status?id='+encodeURIComponent(id),{cache:'no-store',credentials:'same-origin'});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Draft gagal dimuat.');
mgTampilDraft(d);
if(d.order_id||['processing','completed','succeeded','failed','rejected'].indexOf(d.status)>=0){
mgTampilHasil(d);
if(d.status==='processing'){if(mgPoll)clearInterval(mgPoll);mgPoll=setInterval(mgPollStatus,20000)}
}
}catch(e){mgStatus(e.message||'Draft gagal dimuat.')}}
function mgRenderMedia(){
el('pmMgMediaList').innerHTML=mgMedia.map(function(m,i){
var isi=m.kind==='video'?'<video src="'+esc(m.preview)+'" muted playsinline></video>':'<img src="'+esc(m.preview)+'" alt="">';
return '<div class="pm-mg-media">'+isi+'<span>'+esc(m.nama)+'</span><button type="button" data-mg-hapus="'+i+'" aria-label="Hapus media">×</button></div>'}).join('');
document.querySelectorAll('[data-mg-hapus]').forEach(function(b){b.onclick=function(){mgMedia.splice(+b.dataset.mgHapus,1);mgRenderMedia()}});}
async function mgUpload(files){
if(wajibMasuk('upload media Motion Grafis'))return;
var dur=mgDurasiAktif(),maksTotal=dur?dur.media_total:3,maksVideo=dur?dur.media_video:1;
for(var i=0;i<files.length;i++){
var file=files[i],jenis=pmJenisFileMedia(file);
if(mgMedia.length>=maksTotal){mgStatus('Maksimal '+maksTotal+' media untuk durasi ini.');break}
if(jenis==='video'&&mgMedia.filter(function(x){return x.kind==='video'}).length>=maksVideo){mgStatus('Maksimal '+maksVideo+' video untuk durasi ini.');continue}
try{
mgStatus('Mengunggah '+file.name+'…');
var hasil=await unggahMedia(file,jenis,{targetId:'pmMgUploadVideoAnim',label:'Mengunggah video Motion Grafis'});
hasil.kind=hasil.kind||jenis;
mgMedia.push(hasil);mgRenderMedia();
mgStatus('Media siap: '+mgMedia.length+'/'+maksTotal+'.');
}catch(e){mgStatus(e.message||'Upload gagal.');}
}}
function mgTampilDraft(d){
mgDraft=d;
if(d.style)mgGaya=d.style;
if(d.topic)el('pmMgTema').value=d.topic;
if(d.duration)el('pmMgDurasi').value=String(d.duration);
if(d.ai)el('pmMgPenulis').value=d.ai;
if(d.voice)el('pmMgSuara').value=d.voice;
el('pmMgNews').checked=!!d.news_context;
el('pmMgDraft').style.display='block';
el('pmMgJudul').textContent=d.title||'Naskah Motion Grafis';
el('pmMgMeta').textContent=(d.style_label||d.style||'')+' · target '+(d.duration||'')+' detik · perkiraan '+(d.estimated_seconds||'-')+' detik · revisi gratis tersisa '+(d.free_revisions_left==null?'-':d.free_revisions_left);
el('pmMgScript').innerHTML=(d.script||[]).map(function(s){
var teks=typeof s==='string'?s:(s.text||s.narration||s.line||JSON.stringify(s));
return '<li>'+esc(teks)+'</li>'}).join('');
el('pmMgRenderHarga').textContent='Render '+fmt(d.harga||0)+' kredit';
el('pmMgRevisiBtn').disabled=d.status!=='draft'||!(d.free_revisions_left>0);
el('pmMgRender').disabled=d.status!=='draft';
el('pmMgDraft').scrollIntoView({behavior:'smooth',block:'start'});
mgPerbarui();
}
async function mgBuatNaskah(){
if(wajibMasuk('membuat naskah Motion Grafis'))return;
var tema=el('pmMgTema').value.trim();
if(tema.length<3){mgStatus('Isi tema dulu, cukup satu kalimat.');el('pmMgTema').focus();return}
var btn=el('pmMgBuat');btn.disabled=true;btn.textContent='Menulis naskah…';
mgStatus(el('pmMgNews').checked?'Meriset sumber tepercaya lalu menulis naskah… bisa 1–3 menit. Kredit belum dipotong.':'AI sedang menulis naskah… Kredit belum dipotong.');
try{
var r=await fetch('/api/web/motion/scripts',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({
topic:tema,style:mgGaya,duration:+el('pmMgDurasi').value,
ai:el('pmMgPenulis').value,voice:el('pmMgSuara').value,
news_context:el('pmMgNews').checked,
media:mgMedia.map(function(m){return {id:m.id,kind:m.kind}})})});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Naskah gagal dibuat.');
mgTampilDraft(d);mgMuatDraft();
mgStatus('Naskah jadi dan belum memotong kredit. Baca dulu, revisi bila perlu, lalu setujui render.');
}catch(e){mgStatus(e.message||'Naskah gagal dibuat.');}
btn.disabled=false;mgPerbarui();
}
async function mgRevisi(){
if(!mgDraft)return;
var instruksi=el('pmMgRevisi').value.trim();
if(instruksi.length<3){mgStatus('Tulis instruksi revisinya dulu.');return}
var btn=el('pmMgRevisiBtn');btn.disabled=true;btn.textContent='Merevisi…';
try{
var r=await fetch('/api/web/motion/revise',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({id:mgDraft.id,instruction:instruksi})});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Revisi gagal.');
el('pmMgRevisi').value='';mgTampilDraft(d);mgMuatDraft();mgStatus('Naskah sudah direvisi. Kredit belum dipotong.');
}catch(e){mgStatus(e.message||'Revisi gagal.');}
btn.disabled=false;btn.textContent='Revisi Naskah';
}
function mgTampilHasil(d){
el('pmMgHasil').style.display='block';
var status=d.status||'processing';
if(status==='succeeded'||status==='completed'){
el('pmMgHasilStatus').textContent='Render selesai. Video juga tersimpan di Riwayat & Aset Saya.';sembunyiProsesRender('pmMgProses');
var v=el('pmMgVideo');if(d.url){v.src=d.url;v.style.display='block';el('pmMgDownload').href=d.url}
var caption=[d.caption||'',(d.hashtags||[]).join(' ')].join('\\n').trim();
el('pmMgCaption').textContent=caption||'Caption belum tersedia.';
el('pmMgCaptionBox').style.display='block';
if(d.saldo!=null){saldoWeb=d.saldo;el('pmSaldo').textContent=fmt(d.saldo);el('pmTopKredit').textContent=fmt(d.saldo)}
mgStatus('Motion Grafis selesai.');
}else if(status==='failed'||status==='rejected'){
el('pmMgHasilStatus').textContent='Render gagal dan kredit sudah dikembalikan otomatis.';sembunyiProsesRender('pmMgProses');
mgStatus('Render gagal, kredit kembali.');
}else{
el('pmMgHasilStatus').textContent='Status diperbarui otomatis.';tampilProsesRender('pmMgProses',d,'Motion Grafis');
}
}
async function mgPollStatus(){
if(!mgDraft)return;
try{
var r=await fetch('/api/web/motion/status?id='+encodeURIComponent(mgDraft.id),{cache:'no-store',credentials:'same-origin'});
var d=await r.json();if(!r.ok)return;
mgTampilHasil(d);
if(['succeeded','completed','failed','rejected'].indexOf(d.status)>=0&&mgPoll){clearInterval(mgPoll);mgPoll=null;el('pmMgRender').disabled=false}
}catch(e){}
}
async function mgRender(){
if(!mgDraft)return;
if(wajibMasuk('merender Motion Grafis'))return;
var btn=el('pmMgRender');btn.disabled=true;btn.textContent='Memulai render…';
try{
var r=await fetch('/api/web/motion/approve',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({
id:mgDraft.id,send_to_telegram:!!(telegramTerhubung&&el('pmMgTelegram').checked)})});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Render gagal dimulai.');
if(d.saldo!=null){saldoWeb=d.saldo;el('pmSaldo').textContent=fmt(d.saldo);el('pmTopKredit').textContent=fmt(d.saldo)}
mgTampilHasil(d);mgMuatDraft();
el('pmMgHasil').scrollIntoView({behavior:'smooth',block:'start'});
if(mgPoll)clearInterval(mgPoll);
mgPoll=setInterval(mgPollStatus,20000);
setTimeout(mgPollStatus,4000);
}catch(e){mgStatus(e.message||'Render gagal dimulai.');btn.disabled=false}
btn.textContent='Setujui & Render';
}
el('pmMgContohBtn').onclick=function(){
var v=el('pmMgContohVideo');
if(v.style.display!=='none'&&v.dataset.gaya===mgGaya){v.pause();v.style.display='none';this.textContent='Lihat contoh gaya ini';return}
v.src='/api/web/motion/sample?type=gaya&key='+encodeURIComponent(mgGaya);
v.dataset.gaya=mgGaya;v.style.display='block';this.textContent='Tutup contoh gaya';
v.play().catch(function(){})};
el('pmMgSuaraBtn').onclick=function(){
var a=el('pmMgSuaraAudio'),kunci=el('pmMgSuara').value;
if(a.style.display!=='none'&&a.dataset.suara===kunci){a.pause();a.style.display='none';return}
a.src='/api/web/motion/sample?type=suara&key='+encodeURIComponent(kunci);
a.dataset.suara=kunci;a.style.display='block';a.play().catch(function(){})};
document.querySelectorAll('[data-mg-contoh]').forEach(function(b){b.onclick=function(){el('pmMgTema').value=b.dataset.mgContoh;el('pmMgTema').focus()}});
['pmMgDurasi','pmMgSuara','pmMgPenulis','pmMgNews'].forEach(function(id){el(id).onchange=mgPerbarui});
el('pmMgUpload').onclick=function(){if(wajibMasuk('upload media Motion Grafis'))return;el('pmMgFile').click()};
el('pmMgFile').onchange=function(){mgUpload([].slice.call(this.files));this.value=''};
el('pmMgBuat').onclick=mgBuatNaskah;
el('pmMgRevisiBtn').onclick=mgRevisi;
el('pmMgRender').onclick=mgRender;
el('pmMgCopyCaption').onclick=function(){
var teks=el('pmMgCaption').textContent;
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(teks).then(function(){mgStatus('Caption tersalin.')},function(){mgStatus('Gagal menyalin, salin manual ya.')})}
else mgStatus('Browser tidak mendukung salin otomatis, salin manual ya.');};


/* ===== Video Faceless ===== */
var flOpsi=null,flJenis='',flMedia=[],flDraft=null,flPoll=null;
function flStatus(t){el('pmFlStatus').textContent=t||''}
function flJenisAktif(){return (flOpsi&&flOpsi.jenis||[]).filter(function(x){return x.key===flJenis})[0]||null}
function flDurasiAktif(){var d=+el('pmFlDurasi').value||30;return (flOpsi&&flOpsi.durasi||[]).filter(function(x){return x.duration===d})[0]||null}
function flHargaEstimasi(){
if(!flOpsi)return 0;
var dur=flDurasiAktif(),ai=el('pmFlPenulis').value||'haiku',j=flJenisAktif();
if(!dur)return 0;
var harga=(dur.harga&&dur.harga[ai])||0;
if(j&&j.tambahan)harga+=j.tambahan;
return harga;}
function flPerbarui(){
if(!flOpsi)return;
var j=flJenisAktif(),dur=flDurasiAktif(),ai=el('pmFlPenulis').value;
document.querySelectorAll('[data-fl-jenis]').forEach(function(b){b.classList.toggle('aktif',b.dataset.flJenis===flJenis);b.setAttribute('aria-pressed',b.dataset.flJenis===flJenis?'true':'false')});
el('pmFlContohBox').style.display=j&&j.ada_contoh?'block':'none';
if(!(j&&j.ada_contoh)){var cv=el('pmFlContohVideo');cv.pause();cv.removeAttribute('src');cv.style.display='none';el('pmFlContohBtn').textContent='Lihat contoh jenis ini'}
var suaraAktif=(flOpsi.suara||[]).filter(function(x){return x.key===el('pmFlSuara').value})[0];
el('pmFlSuaraContoh').style.display=suaraAktif&&suaraAktif.ada_contoh?'flex':'none';
if(!(suaraAktif&&suaraAktif.ada_contoh)){var ca=el('pmFlSuaraAudio');ca.pause();ca.removeAttribute('src');ca.style.display='none'}
var mode=(flOpsi.media_mode||[]).filter(function(x){return x.key===el('pmFlMode').value})[0];
el('pmFlModeInfo').textContent=mode?mode.deskripsi:'';
el('pmFlMediaInfo').textContent='Upload foto/video sendiri maks '+(dur?dur.media_total:5)+' media untuk durasi ini (video maks 10 detik; foto maks 20 MB, video maks 100 MB). '+(el('pmFlMode').value==='only_mine'?'Mode Hanya Media Saya: render hanya memakai media upload kamu, jadi upload dulu sebelum buat naskah.':'Tanpa upload pun aman: visual stok dipilihkan tiap kalimat, media sendiri ikut dicampur bila ada.');
var harga=flHargaEstimasi();
el('pmFlHarga').textContent='Render '+fmt(harga)+' kredit';
var rincian=[];
if(dur)rincian.push('durasi+penulis '+fmt((dur.harga&&dur.harga[ai])||0));
if(j&&j.tambahan)rincian.push('jenis +'+fmt(j.tambahan));
el('pmFlSaldo').textContent=(sudahMasuk?('Saldo kamu '+fmt(saldoWeb)+' kredit · '):'Guest bisa melihat jenis & harga · ')+(rincian.length?rincian.join(' · ')+' · ':'')+'naskah gratis · kredit baru dipotong saat render disetujui · render gagal = kredit kembali';
el('pmFlBuat').textContent=sudahMasuk?'Buat Naskah Gratis':'Masuk untuk Buat Naskah';
var tg=el('pmFlTelegram');tg.disabled=!telegramTerhubung;
el('pmFlTelegramInfo').textContent=telegramTerhubung?'Hasil render juga dikirim ke bot Telegram yang terhubung.':'Belum terhubung. Sambungkan akun bot di Profil Saya untuk mengaktifkan.';
}
async function muatFaceless(){
flPerbarui();
if(flOpsi){flMuatDraft();return}
try{
var r=await fetch('/api/web/faceless/options',{cache:'no-store'});
if(!r.ok)throw new Error('opsi');
flOpsi=await r.json();
flJenis=(flOpsi.jenis&&flOpsi.jenis[0]&&flOpsi.jenis[0].key)||'';
el('pmFlJenis').innerHTML=flOpsi.jenis.map(function(g){
return '<button type="button" data-fl-jenis="'+esc(g.key)+'" aria-pressed="false"><b>'+esc(g.label)+'</b><span>'+esc(g.deskripsi)+'</span>'+(g.tambahan?'<em>+'+fmt(g.tambahan)+' kredit</em>':'')+'</button>'}).join('');
document.querySelectorAll('[data-fl-jenis]').forEach(function(b){b.onclick=function(){flJenis=b.dataset.flJenis;flPerbarui()}});
el('pmFlDurasi').innerHTML=flOpsi.durasi.map(function(d){
return '<option value="'+d.duration+'">'+esc(d.label)+' · hasil '+(d.result_seconds?d.result_seconds[0]+'–'+d.result_seconds[1]:d.duration)+' dtk · mulai '+fmt(Math.min.apply(null,Object.values(d.harga||{x:0})))+' kredit</option>'}).join('');
el('pmFlSuara').innerHTML=flOpsi.suara.map(function(s){return '<option value="'+esc(s.key)+'">'+esc(s.label)+' — '+esc(s.deskripsi)+'</option>'}).join('');
el('pmFlPenulis').innerHTML=flOpsi.penulis.map(function(p){return '<option value="'+esc(p.key)+'"'+(p.key==='haiku'?' selected':'')+'>'+esc(p.label)+(p.tambahan?' · +'+fmt(p.tambahan)+' kredit':' · harga dasar')+'</option>'}).join('');
el('pmFlMode').innerHTML=(flOpsi.media_mode||[]).map(function(m){return '<option value="'+esc(m.key)+'">'+esc(m.label)+'</option>'}).join('');
flPerbarui();flMuatDraft();
}catch(e){el('pmFlJenis').innerHTML='<p class="pm-sub">Jenis konten gagal dimuat. Muat ulang halaman.</p>';flStatus('Opsi Video Faceless gagal dimuat.');}
}
async function flMuatDraft(){
if(!sudahMasuk){el('pmFlDraftTerakhir').style.display='none';return}
try{
var r=await fetch('/api/web/faceless/drafts',{cache:'no-store',credentials:'same-origin'});
if(!r.ok)return;
var d=await r.json(),list=d.draft||[];
el('pmFlDraftTerakhir').style.display=list.length?'block':'none';
el('pmFlDraftList').innerHTML=list.map(function(x){
var status={draft:'Draft naskah',processing:'Sedang render',completed:'Selesai',succeeded:'Selesai',failed:'Gagal · kredit kembali',rejected:'Ditolak · kredit kembali'}[x.status]||x.status;
return '<button type="button" data-fl-draft="'+esc(x.id)+'"><b>'+esc(x.title||x.topic||'Video Faceless')+'</b><small>'+esc(x.type_label||x.type||'')+' · '+esc(x.duration||'')+' detik · '+esc(status)+' · '+fmt(x.harga||0)+' kredit</small></button>'}).join('');
document.querySelectorAll('[data-fl-draft]').forEach(function(b){b.onclick=function(){flLanjutkanDraft(b.dataset.flDraft)}});
}catch(e){}}
async function flLanjutkanDraft(id){
try{
var r=await fetch('/api/web/faceless/status?id='+encodeURIComponent(id),{cache:'no-store',credentials:'same-origin'});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Draft gagal dimuat.');
flTampilDraft(d);
if(d.order_id||['processing','completed','succeeded','failed','rejected'].indexOf(d.status)>=0){
flTampilHasil(d);
if(d.status==='processing'){if(flPoll)clearInterval(flPoll);flPoll=setInterval(flPollStatus,20000)}
}
}catch(e){flStatus(e.message||'Draft gagal dimuat.')}}
function flRenderMedia(){
el('pmFlMediaList').innerHTML=flMedia.map(function(m,i){
var isi=m.kind==='video'?'<video src="'+esc(m.preview)+'" muted playsinline></video>':'<img src="'+esc(m.preview)+'" alt="">';
return '<div class="pm-mg-media">'+isi+'<span>'+esc(m.nama)+'</span><button type="button" data-fl-hapus="'+i+'" aria-label="Hapus media">×</button></div>'}).join('');
document.querySelectorAll('[data-fl-hapus]').forEach(function(b){b.onclick=function(){flMedia.splice(+b.dataset.flHapus,1);flRenderMedia()}});}
async function flUpload(files){
if(wajibMasuk('upload media Video Faceless'))return;
var dur=flDurasiAktif(),maksTotal=dur?dur.media_total:5;
for(var i=0;i<files.length;i++){
var file=files[i],jenis=pmJenisFileMedia(file);
if(flMedia.length>=maksTotal){flStatus('Maksimal '+maksTotal+' media untuk durasi ini.');break}
try{
flStatus('Mengunggah '+file.name+'…');
var hasil=await unggahMedia(file,jenis,{targetId:'pmFlUploadVideoAnim',label:'Mengunggah video Faceless'});
hasil.kind=hasil.kind||jenis;
flMedia.push(hasil);flRenderMedia();
flStatus('Media siap: '+flMedia.length+'/'+maksTotal+'.');
}catch(e){flStatus(e.message||'Upload gagal.');}
}}
function flTampilDraft(d){
flDraft=d;
if(d.type)flJenis=d.type;
if(d.topic)el('pmFlTema').value=d.topic;
if(d.duration)el('pmFlDurasi').value=String(d.duration);
if(d.ai)el('pmFlPenulis').value=d.ai;
if(d.voice)el('pmFlSuara').value=d.voice;
if(d.media_mode)el('pmFlMode').value=d.media_mode;
el('pmFlDraft').style.display='block';
el('pmFlJudul').textContent=d.title||'Naskah Video Faceless';
el('pmFlMeta').textContent=(d.type_label||d.type||'')+' · target '+(d.duration||'')+' detik · perkiraan '+(d.estimated_seconds||'-')+' detik · revisi gratis tersisa '+(d.free_revisions_left==null?'-':d.free_revisions_left);
el('pmFlScript').innerHTML=(d.script||[]).map(function(s){
var teks=typeof s==='string'?s:(s.text||s.narration||s.line||JSON.stringify(s));
return '<li>'+esc(teks)+'</li>'}).join('');
el('pmFlRenderHarga').textContent='Render '+fmt(d.harga||0)+' kredit';
el('pmFlRevisiBtn').disabled=d.status!=='draft'||!(d.free_revisions_left>0);
el('pmFlRender').disabled=d.status!=='draft';
el('pmFlDraft').scrollIntoView({behavior:'smooth',block:'start'});
flPerbarui();
}
async function flBuatNaskah(){
if(wajibMasuk('membuat naskah Video Faceless'))return;
var tema=el('pmFlTema').value.trim();
if(tema.length<3){flStatus('Isi tema dulu, cukup satu kalimat.');el('pmFlTema').focus();return}
if(el('pmFlMode').value==='only_mine'&&!flMedia.length){flStatus('Mode Hanya Media Saya wajib upload foto/video dulu, atau pilih Campur Stok.');return}
var btn=el('pmFlBuat');btn.disabled=true;btn.textContent='Menulis naskah…';
flStatus('AI sedang menulis naskah… Kredit belum dipotong.');
try{
var r=await fetch('/api/web/faceless/scripts',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({
topic:tema,type:flJenis,duration:+el('pmFlDurasi').value,
ai:el('pmFlPenulis').value,voice:el('pmFlSuara').value,
media_mode:el('pmFlMode').value,
media:flMedia.map(function(m){return {id:m.id,kind:m.kind}})})});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Naskah gagal dibuat.');
flTampilDraft(d);flMuatDraft();
flStatus('Naskah jadi dan belum memotong kredit. Baca dulu, revisi bila perlu, lalu setujui render.');
}catch(e){flStatus(e.message||'Naskah gagal dibuat.');}
btn.disabled=false;flPerbarui();
}
async function flRevisi(){
if(!flDraft)return;
var instruksi=el('pmFlRevisi').value.trim();
if(instruksi.length<3){flStatus('Tulis instruksi revisinya dulu.');return}
var btn=el('pmFlRevisiBtn');btn.disabled=true;btn.textContent='Merevisi…';
try{
var r=await fetch('/api/web/faceless/revise',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({id:flDraft.id,instruction:instruksi})});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Revisi gagal.');
el('pmFlRevisi').value='';flTampilDraft(d);flMuatDraft();flStatus('Naskah sudah direvisi. Kredit belum dipotong.');
}catch(e){flStatus(e.message||'Revisi gagal.');}
btn.disabled=false;btn.textContent='Revisi Naskah';
}
function flTampilHasil(d){
el('pmFlHasil').style.display='block';
var status=d.status||'processing';
if(status==='succeeded'||status==='completed'){
el('pmFlHasilStatus').textContent='Render selesai. Video juga tersimpan di Riwayat & Aset Saya.';sembunyiProsesRender('pmFlProses');
var v=el('pmFlVideo');if(d.url){v.src=d.url;v.style.display='block';el('pmFlDownload').href=d.url}
var caption=[d.caption||'',(d.hashtags||[]).join(' ')].join('\\n').trim();
el('pmFlCaption').textContent=caption||'Caption belum tersedia.';
el('pmFlCaptionBox').style.display='block';
if(d.saldo!=null){saldoWeb=d.saldo;el('pmSaldo').textContent=fmt(d.saldo);el('pmTopKredit').textContent=fmt(d.saldo)}
flStatus('Video Faceless selesai.');
}else if(status==='failed'||status==='rejected'){
el('pmFlHasilStatus').textContent='Render gagal dan kredit sudah dikembalikan otomatis.';sembunyiProsesRender('pmFlProses');
flStatus('Render gagal, kredit kembali.');
}else{
el('pmFlHasilStatus').textContent='Status diperbarui otomatis.';tampilProsesRender('pmFlProses',d,'Video Faceless');
}
}
async function flPollStatus(){
if(!flDraft)return;
try{
var r=await fetch('/api/web/faceless/status?id='+encodeURIComponent(flDraft.id),{cache:'no-store',credentials:'same-origin'});
var d=await r.json();if(!r.ok)return;
flTampilHasil(d);
if(['succeeded','completed','failed','rejected'].indexOf(d.status)>=0&&flPoll){clearInterval(flPoll);flPoll=null;el('pmFlRender').disabled=false}
}catch(e){}
}
async function flRender(){
if(!flDraft)return;
if(wajibMasuk('merender Video Faceless'))return;
var btn=el('pmFlRender');btn.disabled=true;btn.textContent='Memulai render…';
try{
var r=await fetch('/api/web/faceless/approve',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({
id:flDraft.id,send_to_telegram:!!(telegramTerhubung&&el('pmFlTelegram').checked)})});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Render gagal dimulai.');
if(d.saldo!=null){saldoWeb=d.saldo;el('pmSaldo').textContent=fmt(d.saldo);el('pmTopKredit').textContent=fmt(d.saldo)}
flTampilHasil(d);flMuatDraft();
el('pmFlHasil').scrollIntoView({behavior:'smooth',block:'start'});
if(flPoll)clearInterval(flPoll);
flPoll=setInterval(flPollStatus,20000);
setTimeout(flPollStatus,4000);
}catch(e){flStatus(e.message||'Render gagal dimulai.');btn.disabled=false}
btn.textContent='Setujui & Render';
}
el('pmFlContohBtn').onclick=function(){
var v=el('pmFlContohVideo');
if(v.style.display!=='none'&&v.dataset.jenis===flJenis){v.pause();v.style.display='none';this.textContent='Lihat contoh jenis ini';return}
v.src='/api/web/faceless/sample?type=jenis&key='+encodeURIComponent(flJenis);
v.dataset.jenis=flJenis;v.style.display='block';this.textContent='Tutup contoh jenis';
v.play().catch(function(){})};
el('pmFlSuaraBtn').onclick=function(){
var a=el('pmFlSuaraAudio'),kunci=el('pmFlSuara').value;
if(a.style.display!=='none'&&a.dataset.suara===kunci){a.pause();a.style.display='none';return}
a.src='/api/web/faceless/sample?type=suara&key='+encodeURIComponent(kunci);
a.dataset.suara=kunci;a.style.display='block';a.play().catch(function(){})};
document.querySelectorAll('[data-fl-contoh]').forEach(function(b){b.onclick=function(){el('pmFlTema').value=b.dataset.flContoh;el('pmFlTema').focus()}});
['pmFlDurasi','pmFlSuara','pmFlPenulis','pmFlMode'].forEach(function(id){el(id).onchange=flPerbarui});
el('pmFlUpload').onclick=function(){if(wajibMasuk('upload media Video Faceless'))return;el('pmFlFile').click()};
el('pmFlFile').onchange=function(){flUpload([].slice.call(this.files));this.value=''};
el('pmFlBuat').onclick=flBuatNaskah;
el('pmFlRevisiBtn').onclick=flRevisi;
el('pmFlRender').onclick=flRender;
el('pmFlCopyCaption').onclick=function(){
var teks=el('pmFlCaption').textContent;
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(teks).then(function(){flStatus('Caption tersalin.')},function(){flStatus('Gagal menyalin, salin manual ya.')})}
else flStatus('Browser tidak mendukung salin otomatis, salin manual ya.');};


async function muatKatalog(){var m=await (await fetch('/api/web/catalog')).json();modelsWeb=(m.models||[]).filter(function(x){return hargaMulai(x)!=null});katalogWeb=modelsWeb;hargaCache=modelsWeb;karakterTools=m.karakter||karakterTools;
var awal=modelsWeb.filter(function(x){return x.key==='g_nb3v17'})[0]||modelsWeb.filter(function(x){return jenisModel(x)==='gambar'})[0]||modelsWeb[0];
if(awal)pilihModel(awal.key,false);
rmIsiModel(true);
var kunciPopuler=['m_kling3','m_seed25','m_veolite','g_nbp','m_omni','g_gpt26','m_wan','g_sd55'];
var populer=kunciPopuler.map(function(k){return modelsWeb.filter(function(y){return y.key===k})[0]}).filter(Boolean);
if(!populer.length)populer=modelsWeb.slice(0,8);
el('pmDashModel').textContent=fmt(modelsWeb.length);
el('pmDashBadge').textContent=fmt(modelsWeb.length)+' model · semua bisa di web';
el('pmDashPopuler').innerHTML=populer.map(function(x){return '<div class="pm-card pm-dash-model">'+ikonModel(x.nama)+'<b>'+esc(x.nama)+'</b><div class="pm-model-meta"><span class="pm-model-jenis">'+esc(x.motion?'motion':x.jenis)+(x.durasi?' · '+x.durasi+' dtk':'')+'</span><span class="pm-model-harga">'+fmt(x.harga)+' <small>kredit</small></span></div><button class="pm-btn2 pmPopulerPakai" data-k="'+esc(x.key)+'">Pakai model</button></div>'}).join('');
document.querySelectorAll('.pmPopulerPakai').forEach(function(b){b.onclick=function(){pilihModel(b.dataset.k,true)}});
}
async function muat(coba){try{var r=await fetch('/api/web/me',{cache:'no-store',credentials:'same-origin'});if(!r.ok){if(new URLSearchParams(location.search).get('pm_auth')==='ok'&&(coba||0)<4){setTimeout(function(){muat((coba||0)+1)},700)}else{sudahMasuk=false;saldoWeb=0;el('studio-web').classList.remove('pm-masuk','pm-admin');el('studio-web').classList.add('pm-tamu');document.body.classList.remove('pm-masuk');document.body.classList.add('pm-tamu');el('pmSapaNama').textContent=', Guest';await muatKatalog();if(!authTerbuka())ruteDariHash(true)}return}var d=await r.json();
sudahMasuk=true;uidWeb=d.uid||null;klaimReferral();
try{var qq=new URLSearchParams(location.search);
if(qq.get('pm_auth')){qq.delete('pm_auth');
history.replaceState(null,'',location.pathname+(qq.toString()?'?'+qq.toString():'')+location.hash)}}catch(e){}
el('studio-web').classList.add('pm-masuk');el('studio-web').classList.remove('pm-admin','pm-tamu','pm-login-buka');
document.body.classList.add('pm-masuk');document.body.classList.remove('pm-tamu');
el('pmProfilNama').textContent=d.nama||'Kreator PIN MEDIA';
el('pmProfilEmail').textContent=d.email||'';
el('pmProfilPageNama').textContent=d.nama||'Kreator PIN MEDIA';el('pmProfilPageEmail').textContent=d.email||'';
el('pmProfilPageUid').textContent=d.uid?('PM-'+String(Math.abs(d.uid)).padStart(6,'0')):'PM-';el('pmProfilBio').textContent=d.bio||'+ Tambah deskripsi bio singkat…';el('pmProfilPaket').textContent=d.paket||'Basic';el('pmStatPengikut').textContent=fmt(d.pengikut||0);el('pmStatMengikuti').textContent=fmt(d.mengikuti||0);el('pmStatLikes').textContent=fmt(d.likes||0);
el('pmProfilAkunEmail').textContent=d.email||'-';el('pmProfilAkunNama').textContent=d.nama||'-';
el('pmProfilPageAvatar').textContent=(d.nama||d.email||'P').trim().charAt(0).toUpperCase();
el('pmProfilKredit').textContent=fmt(d.saldo);el('pmProfilPoin').textContent=fmt(d.poin||0);
el('pmSambungBotCard').style.display=(d.uid&&d.uid<0)?'block':'none';
el('pmSapaNama').textContent=d.nama?', '+d.nama:'';
var navN=document.getElementById('navProfilNama');if(navN)navN.textContent=d.nama||'Kreator PIN MEDIA';
var navE=document.getElementById('navProfilEmail');if(navE)navE.textContent=d.email||'';
var navA=document.getElementById('navAvatar');if(navA)navA.textContent=(d.nama||d.email||'P').trim().charAt(0).toUpperCase();
var navS=document.getElementById('navSaldo');if(navS)navS.textContent=fmt(d.saldo)+' kredit · '+fmt(d.poin||0)+' poin';
el('pmModeSwitch').style.display=d.is_admin?'flex':'none';
var stAdmin=d.admin_status||{};
/* Status admin hanya untuk admin aktif. User biasa tidak melihat
   baris ini maupun instruksi konfigurasi server apa pun. */
el('pmAdminStatusRow').style.display=d.is_admin?'flex':'none';
if(d.is_admin){el('pmAdminStatus').textContent='Admin aktif untuk email login terverifikasi ini. Pakai tombol Pengguna / Admin di bagian atas.';el('pmAdminStatusBadge').textContent='Aktif'}
try{var pp=sessionStorage.getItem('pm_prompt');if(pp){el('pmPrompt').value=pp;sessionStorage.removeItem('pm_prompt');}}catch(e){}
el('pmSaldo').textContent=fmt(d.saldo);el('pmPoin').textContent=fmt(d.poin||0);el('pmTopKredit').textContent=fmt(d.saldo);el('pmTopAvatar').textContent=(d.nama||d.email||'P').trim().charAt(0).toUpperCase();el('pmSideKredit').textContent=fmt(d.saldo);el('pmSidePoin').textContent=fmt(d.poin||0);el('pmSideAvatar').textContent=(d.nama||d.email||'P').trim().charAt(0).toUpperCase();
el('pmDashKredit').textContent=fmt(d.saldo);el('pmDashPoin').textContent=fmt(d.poin||0);
saldoWeb=d.saldo||0;
telegramTerhubung=!!d.telegram_terhubung;
var tg=el('pmKirimTelegram');tg.disabled=!telegramTerhubung;
var tgPref=null;try{tgPref=localStorage.getItem('pm_kirim_telegram')}catch(e){}
tg.checked=telegramTerhubung&&tgPref!=='0';
el('pmTelegramStatus').textContent=telegramTerhubung?'Terhubung ke bot PIN MEDIA AI. Hasil selesai langsung dikirim ke Telegram kamu.':'Belum terhubung. Sambungkan akun bot di Profil Saya (kode /web dari @pinmediaai_bot) untuk mengaktifkan.';
tg.onchange=function(){try{localStorage.setItem('pm_kirim_telegram',tg.checked?'1':'0')}catch(e){}};
await muatKatalog();
ruteDariHash(true);
}catch(e){}}
var profTab='diposting',profFilter='semua',profOrders=[];
function jenisKarya(o){var j=String(o.jenis||'').toLowerCase(),u=String(o.url||'').toLowerCase(),n=String(o.model||'').toLowerCase();
if(j.indexOf('musik')>=0||j.indexOf('audio')>=0||/\\.(mp3|wav|m4a|ogg)(\\?|$)/.test(u)||/lyria|suno|musik/.test(n))return 'musik';
if(j.indexOf('video')>=0||/\\.(mp4|webm|mov)(\\?|$)/.test(u)||/video|kling|veo|omni|seedance|wan|motion/.test(n))return 'video';
return 'gambar'}
function renderKaryaProfil(){var box=el('pmProfilKaryaList');
if(profTab==='dibeli'){box.innerHTML='<div class="pm-dash-empty">Memuat formula yang dibeli…</div>';fetch('/api/web/my-purchases',{credentials:'same-origin'}).then(function(r){return r.json()}).then(function(d){var list=(d.pembelian||[]).filter(function(x){return profFilter==='semua'||x.jenis===profFilter});box.innerHTML=list.length?'<div class="pm-social-grid">'+list.map(kartuSosial).join('')+'</div>':'<div class="pm-prof-empty"><h4 style="margin:0 0 8px">Belum ada formula dibeli</h4><p class="pm-sub">Formula berbayar yang kamu unlock akan tampil di sini dan otomatis tersimpan.</p><button type="button" class="pm-btn" data-prof-galeri>Lihat Galeri Kreator</button></div>';ikatGaleri(box);var b=box.querySelector('[data-prof-galeri]');if(b)b.onclick=function(){buka('galeri')}}).catch(function(){box.innerHTML='<div class="pm-dash-empty">Pembelian gagal dimuat.</div>'});return}
var list=profOrders.filter(function(o){return o.status==='succeeded'&&o.url&&(profTab!=='diposting'||o.status_posting==='published')&&(profTab!=='disimpan'||o.disimpan)&&(profFilter==='semua'||jenisKarya(o)===profFilter)});
if(!list.length){box.innerHTML='<div class="pm-prof-empty"><div class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg></div><h4 style="margin:0 0 8px">'+(profTab==='disimpan'?'Belum ada karya disimpan':'Belum ada karya')+'</h4><p class="pm-sub">'+(profTab==='disimpan'?'Tandai Simpan pada aset favoritmu agar muncul di sini.':'Karya berhasilmu akan muncul di halaman profil ini.')+'</p><button type="button" class="pm-btn" data-prof-aset>Buka Aset Saya</button></div>';
var b=box.querySelector('[data-prof-aset]');if(b)b.onclick=function(){buka('aset')};return}
box.innerHTML='<div class="pm-karya-grid">'+list.map(function(o){var j=jenisKarya(o);
var media=j==='video'?'<video class="pm-video-lazy" data-src="'+esc(o.url)+'" muted playsinline preload="none" onloadedmetadata="pmSesuaikanMedia(this)"></video>':j==='musik'?'<div class="pm-social-audio"><audio src="'+esc(o.url)+'" controls preload="metadata"></audio></div>':'<img src="'+esc(o.url)+'" alt="'+esc(o.model)+'" loading="lazy">';
return '<a class="pm-karya" href="'+esc(o.url)+'" target="_blank" rel="noopener">'+media+'<div><b>'+esc(o.model)+'</b><br><small>'+(j==='video'?'Video':j==='musik'?'Musik':'Gambar')+' · '+fmt(o.harga)+' kredit'+(o.disimpan?' · Disimpan':'')+'</small></div></a>'}).join('')+'</div>'}
document.querySelectorAll('[data-prof-tab]').forEach(function(b){b.onclick=function(){profTab=b.dataset.profTab;
document.querySelectorAll('[data-prof-tab]').forEach(function(x){var a=x===b;x.classList.toggle('aktif',a);x.setAttribute('aria-selected',a?'true':'false')});renderKaryaProfil()}});
document.querySelectorAll('[data-prof-filter]').forEach(function(b){b.onclick=function(){profFilter=b.dataset.profFilter;
document.querySelectorAll('[data-prof-filter]').forEach(function(x){x.classList.toggle('aktif',x===b)});renderKaryaProfil()}});
el('pmRiwayatKreditToggle').onclick=function(){var b=el('pmRiwayatKredit'),buka=b.style.display==='none';b.style.display=buka?'block':'none';this.setAttribute('aria-expanded',buka?'true':'false')};
el('pmProfilEditBio').onclick=async function(){var kini=el('pmProfilBio').textContent.replace('+ Tambah deskripsi bio singkat…','');
var bio=prompt('Deskripsi bio singkat (maks 160 karakter):',kini);if(bio===null)return;
var r=await fetch('/api/web/profile',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({bio:bio.slice(0,160)})});
var d=await r.json();if(!r.ok){alert(d.error||'Bio gagal disimpan.');return}
el('pmProfilBio').textContent=d.bio||'+ Tambah deskripsi bio singkat…'};
el('pmProfilEditNama').onclick=async function(){var kini=el('pmProfilPageNama').textContent;
var nama=prompt('Nama tampilan profil:',kini);if(nama===null)return;
var r=await fetch('/api/web/profile',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({nama:nama})});
var d=await r.json();if(!r.ok){alert(d.error||'Nama gagal disimpan.');return}
el('pmProfilPageNama').textContent=d.nama;el('pmProfilNama').textContent=d.nama;el('pmProfilAkunNama').textContent=d.nama;};
async function muatProfil(){try{var d=await (await fetch('/api/web/me',{cache:'no-store',credentials:'same-origin'})).json();
el('pmProfilPageNama').textContent=d.nama||'Kreator PIN MEDIA';el('pmProfilPageEmail').textContent=d.email||'';
el('pmProfilPageUid').textContent=d.uid?('PM-'+String(Math.abs(d.uid)).padStart(6,'0')):'PM-';el('pmProfilBio').textContent=d.bio||'+ Tambah deskripsi bio singkat…';el('pmProfilPaket').textContent=d.paket||'Basic';el('pmStatPengikut').textContent=fmt(d.pengikut||0);el('pmStatMengikuti').textContent=fmt(d.mengikuti||0);el('pmStatLikes').textContent=fmt(d.likes||0);
el('pmProfilAkunEmail').textContent=d.email||'-';el('pmProfilAkunNama').textContent=d.nama||'-';
el('pmProfilPageAvatar').textContent=(d.nama||d.email||'P').trim().charAt(0).toUpperCase();
el('pmProfilKredit').textContent=fmt(d.saldo);el('pmProfilPoin').textContent=fmt(d.poin||0);el('pmTopKredit').textContent=fmt(d.saldo);
var rk=d.riwayat_kredit||[];
el('pmRiwayatKredit').innerHTML=rk.length?rk.map(function(r){return '<p class="pm-baris">'+(r.jumlah>0?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 3v10"/><path d="m7 8.5 5 5 5-5"/><path d="M4 19h16"/></svg> +':'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg> ')+fmt(r.jumlah)+' kredit · '+esc(r.ket)+'</p>'}).join(''):'Belum ada pemakaian atau top up kredit.';
if(d.avatar_url){el('pmProfilAvatarImg').src=d.avatar_url;el('pmProfilAvatarImg').style.display='block';el('pmProfilPageAvatar').style.display='none'}else{el('pmProfilAvatarImg').style.display='none';el('pmProfilPageAvatar').style.display='block'}
if(d.cover_url)el('pmProfilCover').src=d.cover_url;
if(d.storage)el('pmProfilStorage').textContent='Storage '+fmt(Math.round(d.storage.terpakai_bytes/1048576))+' MB / '+fmt(Math.round(d.storage.kuota_bytes/1048576))+' MB · '+d.storage.paket+(d.paket_expires?' sampai '+new Date(d.paket_expires*1000).toLocaleDateString('id-ID'):'');
profOrders=await ambilOrders();el('pmProfilKarya').textContent=fmt(d.karya!=null?d.karya:profOrders.filter(function(o){return o.status==='succeeded'}).length);
renderKaryaProfil();
}catch(e){}}
el('pmSideProfil').onclick=function(){buka('profil')};
el('pmSideProfil').onkeydown=function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();buka('profil')}};
async function ambilOrders(){var d=await (await fetch('/api/web/orders')).json();ordersCache=d.orders||[];return ordersCache}
function tanggalOrder(o){if(!o.dibuat)return '';try{return new Date(o.dibuat*1000).toLocaleString('id-ID',{dateStyle:'medium',timeStyle:'short'})}catch(e){return ''}}
function mediaOrder(o){var j=jenisKarya(o);if(!o.url)return '<div style="aspect-ratio:4/5;display:grid;place-items:center;background:#201b13;color:#a89e8a">'+esc(labelStatusOrder(o.status))+'</div>';
return j==='video'?videoLazyHtml(o.url,true,o.rasio||''):j==='musik'?'<div class="pm-social-audio"><audio src="'+esc(o.url)+'" controls preload="metadata"></audio></div>':'<img src="'+esc(o.url)+'" alt="'+esc(o.model)+'" loading="lazy">'}
function kartuOrder(o,aset){var j=jenisKarya(o);
return '<article class="pm-order-card">'+mediaOrder(o)+'<div class="pm-order-body"><span class="pm-status">'+esc(labelStatusOrder(o.status))+'</span> <span class="pm-status">'+esc(labelJenisKarya(j))+'</span>'+(o.tersimpan_storage?' <span class="pm-status">Tersimpan di PIN MEDIA</span>':'')+(o.status_posting?' <span class="pm-status">'+esc(labelStatusOrder(o.status_posting))+'</span>':'')+'<h4 style="margin:10px 0 4px">'+esc(o.model)+'</h4><p style="margin:0">'+fmt(o.harga)+' kredit'+(tanggalOrder(o)?' · '+esc(tanggalOrder(o)):'')+'</p>'+(o.prompt?'<p style="display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden">'+esc(o.prompt)+'</p>':'')+'<div class="pm-row" style="margin-bottom:0">'+(o.url?'<a class="pm-btn2" href="'+esc(o.url)+'" target="_blank" rel="noopener" style="text-decoration:none">Buka</a><a class="pm-btn2" href="'+esc(o.url)+'" download target="_blank" rel="noopener" style="text-decoration:none">Unduh</a>':'')+(aset&&o.status==='succeeded'?'<button type="button" class="pm-btn2" data-simpan-aset="'+esc(o.order_id)+'" data-disimpan="'+(o.disimpan?'1':'0')+'">'+(o.disimpan?'Tersimpan':'Simpan')+'</button>':'')+(aset&&o.status==='succeeded'?'<button type="button" class="pm-btn2" data-posting-aset="'+esc(o.order_id)+'">'+(o.status_posting==='published'?'Sudah diposting':'Posting')+'</button>':'')+'<button type="button" class="pm-btn2" data-ulang-order="'+esc(o.order_id)+'">Buat lagi</button></div></div></article>'}
function barisOrder(o){return '<p class="pm-baris"><b>'+esc(o.model)+'</b> · '+fmt(o.harga)+' kredit · '+esc(labelStatusOrder(o.status))+(o.url?' · <a class="pm-link" href="'+esc(o.url)+'" target="_blank" rel="noopener">hasil</a>':'')+'</p>'}
function ikatAksiOrder(box){box.querySelectorAll('[data-simpan-aset]').forEach(function(b){b.onclick=async function(){var simpan=b.dataset.disimpan!=='1';
var r=await fetch('/api/web/assets/save',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({order_id:b.dataset.simpanAset,simpan:simpan})});
if(r.ok){await muatAset();profOrders=ordersCache;renderKaryaProfil();}}});
box.querySelectorAll('[data-posting-aset]').forEach(function(b){b.onclick=function(){buka('posting');setTimeout(function(){el('pmPostingPilih').value=b.dataset.postingAset},300)}});
box.querySelectorAll('[data-ulang-order]').forEach(function(b){b.onclick=function(){var o=ordersCache.filter(function(x){return x.order_id===b.dataset.ulangOrder})[0];if(!o)return;
el('pmPrompt').value=o.prompt||'';el('pmPrompt').oninput();
if(o.model_key&&modelsWeb.some(function(m){return m.key===o.model_key}))pilihModel(o.model_key,true);else bukaStudioJenis(jenisKarya(o));}});}
function saringOrders(orders,cari,jenis,status,urut){var q=(cari||'').toLowerCase();
var list=orders.filter(function(o){return (!q||(o.model+' '+(o.prompt||'')).toLowerCase().indexOf(q)>=0)&&(jenis==='semua'||jenisKarya(o)===jenis)&&(!status||status==='semua'||o.status===status)});
list.sort(function(a,b){if(urut==='lama')return (a.dibuat||0)-(b.dibuat||0);if(urut==='mahal')return b.harga-a.harga;if(urut==='murah')return a.harga-b.harga;return (b.dibuat||0)-(a.dibuat||0)});return list}
async function muatDashboard(){if(!sudahMasuk)return;try{var orders=await ambilOrders();
el('pmDashKarya').textContent=fmt(orders.filter(function(o){return o.status==='succeeded'}).length);
el('pmDashAktivitas').innerHTML=orders.length?orders.slice(0,6).map(barisOrder).join(''):'<p class="pm-sub" style="padding:14px 0;margin:0">Belum ada aktivitas. Generate pertamamu akan tampil di sini.</p>';
var sukses=orders.filter(function(o){return o.status==='succeeded'&&o.url});
el('pmDashKaryaList').innerHTML=sukses.length?'<div class="pm-dash-karya-grid">'+sukses.slice(0,4).map(function(o){var j=jenisKarya(o);var media=j==='video'?'<video class="pm-video-lazy" data-src="'+esc(o.url)+'" muted playsinline preload="none" onloadedmetadata="pmSesuaikanMedia(this)"></video>':j==='musik'?'<div class="pm-social-audio"><audio src="'+esc(o.url)+'" controls preload="metadata"></audio></div>':'<img src="'+esc(o.url)+'" alt="'+esc(o.model)+'" loading="lazy">';return '<a class="pm-dash-karya" href="'+esc(o.url)+'" target="_blank" rel="noopener">'+media+'<div><b>'+esc(o.model)+'</b><small>'+(j==='video'?'Video':j==='musik'?'Musik':'Gambar')+' · '+fmt(o.harga)+' kredit</small></div></a>'}).join('')+'</div>':'<div class="pm-dash-empty"><b style="color:#f3ecdd">Belum ada karya terbaru.</b><br>Generate pertamamu di Studio Kreasi, hasilnya otomatis tampil di dashboard dan Aset Saya.</div>';
}catch(e){}}
async function riwayat(){var orders=await ambilOrders();
var list=saringOrders(orders,el('pmRiwayatCari').value,el('pmRiwayatJenis').value,el('pmRiwayatStatus').value,el('pmRiwayatUrut').value);
el('pmRiwayat').innerHTML=list.length?'<div class="pm-order-grid">'+list.map(function(o){return kartuOrder(o,false)}).join('')+'</div>':'<div class="pm-dash-empty">Belum ada riwayat yang cocok.</div>';
ikatAksiOrder(el('pmRiwayat'));}
async function muatAset(){var orders=(await ambilOrders()).filter(function(o){return o.status==='succeeded'&&o.url});
if(el('pmAsetFilter').value==='disimpan')orders=orders.filter(function(o){return o.disimpan});
var list=saringOrders(orders,el('pmAsetCari').value,el('pmAsetJenis').value,'semua',el('pmAsetUrut').value);
el('pmAset').innerHTML=list.length?'<div class="pm-order-grid">'+list.map(function(o){return kartuOrder(o,true)}).join('')+'</div>':'<div class="pm-dash-empty">Belum ada aset yang cocok. Generate pertamamu di Studio Kreasi.</div>';
ikatAksiOrder(el('pmAset'));}
['pmRiwayatCari','pmRiwayatJenis','pmRiwayatStatus','pmRiwayatUrut'].forEach(function(id){el(id).oninput=riwayat;el(id).onchange=riwayat});
['pmAsetCari','pmAsetJenis','pmAsetFilter','pmAsetUrut'].forEach(function(id){el(id).oninput=muatAset;el(id).onchange=muatAset});
function renderHarga(){var q=(el('pmHargaCari').value||'').toLowerCase(),jenis=el('pmHargaJenis').value,tier=el('pmHargaTier').value,urut=el('pmHargaUrut').value;
var list=hargaCache.filter(function(x){var j=x.motion?'motion':x.jenis;return (!q||(x.nama+' '+(x.deskripsi||'')).toLowerCase().indexOf(q)>=0)&&(jenis==='semua'||j===jenis)&&(tier==='semua'||x.tier===tier)});
list.sort(function(a,b){if(urut==='mahal')return b.harga-a.harga;if(urut==='nama')return a.nama.localeCompare(b.nama);return a.harga-b.harga});
el('pmHarga').innerHTML=list.length?'<div class="pm-katalog-grid">'+list.map(function(x){var dur=[...new Set((x.varian||[]).map(function(v){return v.durasi}).filter(Boolean))];
var res=[...new Set((x.varian||[]).map(function(v){return v.resolusi}).filter(Boolean))];
var modes=(x.modes||[]).map(function(m){return m.label||m.mode}).join(' · ');
return '<article class="pm-katalog-card">'+ikonModel(x.nama)+'<b>'+esc(x.nama)+'</b><div class="pm-model-meta"><span class="pm-model-jenis">'+esc(x.motion?'Motion Control':labelJenisKarya(x.jenis))+' · '+esc(labelTier(x.tier))+'</span><span class="pm-model-harga">mulai '+fmt(x.harga)+' <small>kredit'+(x.per_detik?'/detik':'')+'</small></span></div>'+(x.deskripsi?'<p>'+esc(x.deskripsi)+'</p>':'')+'<p>'+(x.per_detik?'Video maks 60 detik, harga per detik. ':(dur.length?'Durasi '+dur.join('/')+' detik. ':''))+(res.length?'Resolusi '+res.join('/').toUpperCase()+'. ':'')+esc(modes)+'</p><button type="button" class="pm-btn2" data-harga-pakai="'+esc(x.key)+'" style="width:100%">Pakai di Studio</button></article>'}).join('')+'</div>':'<div class="pm-dash-empty">Model tidak ditemukan.</div>';
el('pmHarga').querySelectorAll('[data-harga-pakai]').forEach(function(b){b.onclick=function(){pilihModel(b.dataset.hargaPakai,true)}});
if(karakterTools&&karakterTools.aksi){var karHtml='<h4 style="margin:4px 0 12px">Studio Karakter</h4><p class="pm-sub">Character sheet, variasi pose/ekspresi/outfit, ganti latar, face/background/outfit/pose swap. Estimasi per hasil mengikuti model gambar yang dipilih.</p><div class="pm-katalog-grid" style="margin-bottom:24px">'+karakterTools.aksi.map(function(a){return '<article class="pm-katalog-card"><b>'+esc(a.label)+'</b><div class="pm-model-meta"><span class="pm-model-jenis">karakter</span><span class="pm-model-harga">mulai '+fmt(a.harga_mulai)+' <small>kredit/hasil</small></span></div><p>'+esc(a.deskripsi)+'</p><button type="button" class="pm-btn2" data-harga-karakter="'+esc(a.key)+'" style="width:100%">Buka Studio Karakter</button></article>'}).join('')+'</div><h4 style="margin:4px 0 12px">Model AI</h4>';
el('pmHarga').innerHTML=karHtml+el('pmHarga').innerHTML;
el('pmHarga').querySelectorAll('[data-harga-pakai]').forEach(function(b){b.onclick=function(){pilihModel(b.dataset.hargaPakai,true)}});el('pmHarga').querySelectorAll('[data-harga-karakter]').forEach(function(b){b.onclick=function(){karakterAksi=b.dataset.hargaKarakter;buka('karakter')}});}}
async function muatHarga(){try{if(!hargaCache.length||!karakterTools){var d=await (await fetch('/api/web/catalog')).json();hargaCache=(d.models||[]).filter(function(x){return hargaMulai(x)!=null});modelsWeb=hargaCache;karakterTools=d.karakter||karakterTools;}
renderHarga();}catch(e){el('pmHarga').textContent='Katalog gagal dimuat.'}}
['pmHargaCari','pmHargaJenis','pmHargaTier','pmHargaUrut'].forEach(function(id){el(id).oninput=renderHarga;el(id).onchange=renderHarga});
async function muatPoin(){var d=await (await fetch('/api/web/points')).json();renderReferral(d);
el('pmPoinSaldo').textContent=fmt(d.poin);el('pmPoinKredit').textContent=fmt(d.saldo);
el('pmSaldo').textContent=fmt(d.saldo);el('pmPoin').textContent=fmt(d.poin);
el('pmDashKredit').textContent=fmt(d.saldo);el('pmDashPoin').textContent=fmt(d.poin);
el('pmRiwayatPoin').innerHTML=d.riwayat_poin.length?d.riwayat_poin.map(function(r){return '<p class="pm-baris">'+(r.jumlah>0?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 3v10"/><path d="m7 8.5 5 5 5-5"/><path d="M4 19h16"/></svg> +':'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg> ')+fmt(r.jumlah)+' poin • '+esc(r.ket)+'</p>'}).join(''):'Belum ada mutasi poin.';
el('pmPencairan').innerHTML=d.pencairan.length?d.pencairan.map(function(x){return '<p style="margin:6px 0">#'+x.id+' Rp'+fmt(x.jumlah)+' — '+esc(labelStatusOrder(x.status))+'</p>'}).join(''):'Belum ada pencairan.';
muatTopup();}
async function aksiPoin(url,jumlah){if(wajibMasuk('mengelola poin'))return;var r=await fetch(url,{method:'POST',headers:H,body:JSON.stringify({jumlah:jumlah,idempotency_key:Date.now()+'-'+Math.random().toString(36).slice(2)})});
var d=await r.json();el('pmPoinStatus').textContent=r.ok?(d.pesan||'Berhasil.'):(d.error||'Gagal.');muatPoin();}
el('pmTukar').onclick=function(){aksiPoin('/api/web/points/exchange',+el('pmTukarJumlah').value)};
el('pmTukarSemua').onclick=function(){aksiPoin('/api/web/points/exchange',+el('pmPoinSaldo').textContent.replace(/[^0-9]/g,''))};
el('pmCair').onclick=function(){aksiPoin('/api/web/points/payout',+el('pmCairJumlah').value)};
var adminData=null;
function bukaAdmin(view,lewatiHash){
if(!HALAMAN_ADMIN[view])view='ringkasan';
masukApp();simpanScroll();halamanAktif='admin:'+view;el('pmPageTitle').textContent=HALAMAN_ADMIN[view][1];
if(!lewatiHash)setHash('#/admin/'+HALAMAN_ADMIN[view][0]);
document.title=HALAMAN_ADMIN[view][1]+' — Admin PIN MEDIA AI';
document.querySelectorAll('[data-admin-view]').forEach(function(b){var a=b.dataset.adminView===view;if(a&&b.classList.contains('pm-admin-chip')){var navChip=b.parentElement;if(navChip)navChip.scrollLeft=Math.max(0,b.offsetLeft-(navChip.clientWidth-b.offsetWidth)/2)};b.classList.toggle('aktif',a);if(a)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
document.querySelectorAll('[data-admin-panel]').forEach(function(p){var a=p.dataset.adminPanel===view;p.style.display=a?'block':'none';p.setAttribute('aria-hidden',a?'false':'true')});
tutupDrawer();tutupPopupModel();pulihkanScroll(halamanAktif);muatAdmin();
}
document.querySelectorAll('[data-admin-view]').forEach(function(b){b.onclick=function(){bukaAdmin(b.dataset.adminView)}});
el('pmAdminRefresh').onclick=function(){muatAdmin()};
function setMode(mode){
var admin=mode==='admin';
el('pmModeUser').classList.toggle('aktif',!admin);
el('pmModeAdmin').classList.toggle('aktif',admin);
el('studio-web').classList.toggle('pm-admin',admin);document.body.classList.toggle('pm-admin-mode',admin);
if(admin){var av=slugKeView((location.hash.match(/^#\\/admin\\/([a-z-]+)/)||[])[1],true)||'ringkasan';bukaAdmin(av)}else{buka(slugKeView((location.hash.match(/^#\\/([a-z-]+)$/)||[])[1])||'dashboard')}
}
el('pmModeUser').onclick=function(){setMode('user')};
el('pmModeAdmin').onclick=function(){setMode('admin')};
async function kirimPenyesuaianKredit(uid,jumlah,alasan,tombol){
var arah=jumlah>0?'TAMBAH':'KURANGI';
if(!confirm(arah+' '+fmt(Math.abs(jumlah))+' kredit untuk uid '+uid+'?\\nAlasan: '+alasan+'\\nIni penyesuaian manual admin, bukan top up berbayar (tanpa poin referral).'))return false;
var idem=(window.crypto&&crypto.randomUUID)?crypto.randomUUID():(Date.now()+'-'+Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2));
if(tombol){tombol.disabled=true;tombol.dataset.teksAsli=tombol.textContent;tombol.textContent='Memproses…'}
try{
var r=await fetch('/api/web/admin/credit-adjust',{method:'POST',headers:H,body:JSON.stringify({uid:uid,jumlah:jumlah,alasan:alasan,idempotency_key:idem})});
var d2=await r.json().catch(function(){return{}});
if(!r.ok){alert(d2.error||'Penyesuaian kredit gagal.');return false}
alert((jumlah>0?'Ditambah ':'Dikurangi ')+fmt(Math.abs(jumlah))+' kredit untuk uid '+d2.uid+'. Saldo baru: '+fmt(d2.saldo)+' kredit.'+(d2.duplikat?' (permintaan sama sudah tercatat sebelumnya, tidak digandakan)':''));
muatAdmin();muat();return true;
}catch(e){alert('Gagal menghubungi server. Cek koneksi lalu coba lagi.');return false}
finally{if(tombol&&document.body.contains(tombol)){tombol.disabled=false;tombol.textContent=tombol.dataset.teksAsli||tombol.textContent}}
}
function parseJumlahKredit(teks){
teks=String(teks==null?'':teks).trim();
if(!/^-?[0-9]+$/.test(teks))return null;
var n=parseInt(teks,10);
if(!n||Math.abs(n)>10000000)return null;
return n;
}

var tiketIdem=null;
function labelStatusTiket(status){return {baru:'Baru',diproses:'Diproses',selesai:'Selesai',ditutup:'Ditutup'}[status]||status||'-'}
function renderTiketSaya(daftar){
el('pmTiketSaya').innerHTML=(daftar&&daftar.length)?daftar.map(function(x){
return '<div class="pm-invoice"><b>#'+x.id+' · '+esc(x.judul)+'</b> <span class="pm-badge">'+esc(labelStatusTiket(x.status))+'</span><br><span class="pm-sub">'+esc(x.kategori_label||x.kategori)+(x.referensi?' · ref '+esc(x.referensi):'')+(x.created?' · '+new Date(x.created*1000).toLocaleString('id-ID'):'')+'</span><p style="margin:8px 0 0;line-height:1.6">'+esc(x.pesan)+'</p></div>'}).join(''):'<p class="pm-sub">Belum ada tiket. Kendala yang kamu laporkan akan tampil di sini.</p>';}
async function muatTiketSupport(){
if(wajibMasuk('membuka tiket support'))return;
if(!el('pmTiketHalaman').value)el('pmTiketHalaman').value='/bantuan-tiket';
try{var r=await fetch('/api/web/support-tickets',{cache:'no-store',credentials:'same-origin'});var d=await r.json().catch(function(){return{}});
if(!r.ok)throw new Error(d.error||'Tiket gagal dimuat.');
renderTiketSaya(d.tiket||[]);}catch(e){el('pmTiketSaya').textContent=e.message||'Tiket gagal dimuat.'}}
['pmTiketKategori','pmTiketJudul','pmTiketPesan','pmTiketReferensi','pmTiketHalaman'].forEach(function(id){el(id).addEventListener('input',function(){tiketIdem=null})});
el('pmTiketKirim').onclick=async function(){
if(wajibMasuk('mengirim tiket support'))return;
var tombol=this;if(tombol.disabled)return;
if(!tiketIdem)tiketIdem=(window.crypto&&crypto.randomUUID)?crypto.randomUUID():(Date.now()+'-'+Math.random().toString(36).slice(2)+Math.random().toString(36).slice(2));
tombol.disabled=true;tombol.textContent='Mengirim…';el('pmTiketStatus').textContent='';
try{var r=await fetch('/api/web/support-tickets',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({kategori:el('pmTiketKategori').value,judul:el('pmTiketJudul').value,pesan:el('pmTiketPesan').value,referensi:el('pmTiketReferensi').value,halaman:el('pmTiketHalaman').value,website:el('pmTiketWebsite').value,idempotency_key:tiketIdem})});
var d=await r.json().catch(function(){return{}});
if(!r.ok)throw new Error(d.error||'Tiket gagal dikirim.');
el('pmTiketStatus').textContent=(d.pesan||'Tiket tercatat.')+' Nomor tiket #'+d.tiket.id+'.';
el('pmTiketJudul').value='';el('pmTiketPesan').value='';el('pmTiketReferensi').value='';tiketIdem=null;
await muatTiketSupport();}catch(e){el('pmTiketStatus').textContent=e.message||'Tiket gagal dikirim. Coba lagi.'}
finally{tombol.disabled=false;tombol.textContent='Kirim Tiket'}};

function badgeAdmin(kunci,teks){document.querySelectorAll('[data-admin-badge="'+kunci+'"]').forEach(function(x){x.textContent=teks||''})}
function ikatGotoAdmin(){document.querySelectorAll('[data-admin-goto]').forEach(function(b){b.onclick=function(){bukaAdmin(b.dataset.adminGoto)}})}
function pasangCariAdmin(inputId,infoId,selektor,label){
var inp=el(inputId);if(!inp)return;
function saring(){var q=(inp.value||'').toLowerCase().trim(),tampil=0,total=0;
document.querySelectorAll(selektor).forEach(function(r){total++;var cocok=!q||(r.dataset.cari||'').indexOf(q)>=0;r.style.display=cocok?'':'none';if(cocok)tampil++});
var info=el(infoId);if(info)info.textContent=q?('Menampilkan '+tampil+' dari '+total+' '+label+'.'):(total+' '+label+'.');}
inp.oninput=saring;saring();}
async function muatAdmin(paksaStok){
var tombolRefresh=el('pmAdminRefresh');
if(tombolRefresh){tombolRefresh.disabled=true;tombolRefresh.textContent='Memuat…'}
var r;
try{r=await fetch('/api/web/admin'+(paksaStok?'?stok=1':''),{cache:'no-store',credentials:'same-origin'})}
catch(e){el('pmAdminDimuat').textContent='Gagal menghubungi server. Coba Muat ulang data.';
if(tombolRefresh){tombolRefresh.disabled=false;tombolRefresh.textContent='Muat ulang data'}return}
if(!r.ok){el('pmAdminRingkasan').innerHTML='<div class="pm-admin-empty">Khusus admin. Masuk dengan email admin terverifikasi (Google/OTP), lalu buka lagi panel ini.</div>';
el('pmAdminDimuat').textContent='Akses admin belum aktif untuk sesi ini.';
if(tombolRefresh){tombolRefresh.disabled=false;tombolRefresh.textContent='Muat ulang data'}return}
var d=await r.json();adminData=d;
el('pmAdminDimuat').textContent='Terakhir dimuat '+new Date().toLocaleTimeString('id-ID',{hour:'2-digit',minute:'2-digit',second:'2-digit'})+' WIB';
if(tombolRefresh){tombolRefresh.disabled=false;tombolRefresh.textContent='Muat ulang data'}
var stokSupAwal=d.stok_supplier||{},invoiceMenunggu=(d.invoice_terbaru||[]).filter(function(x){return x.status==='menunggu'}).length,
invoicePerluCek=(d.qris||{}).perlu_cek||0,laporanMenunggu=(d.laporan_menunggu||[]).length,
hargaTertahan=Object.keys(d.harga_tertahan||{}).length,tiketTerbuka=((d.tiket_support_ringkasan||{}).terbuka)||0;
badgeAdmin('cair',d.cair_menunggu?String(d.cair_menunggu):'');
badgeAdmin('stok',(stokSupAwal.level==='rendah'||stokSupAwal.level==='kritis')?'!':'');
badgeAdmin('tiket',tiketTerbuka?String(tiketTerbuka):'');
badgeAdmin('order',(invoiceMenunggu+invoicePerluCek+laporanMenunggu)?String(invoiceMenunggu+invoicePerluCek+laporanMenunggu):'');
badgeAdmin('harga',hargaTertahan?String(hargaTertahan):'');
function kartu(label,angka,ket,view,perhatian){
var isi='<small>'+label+'</small><div class="pm-angka">'+angka+'</div><small>'+ket+'</small>';
return view?'<button type="button" class="pm-card pm-admin-kpi'+(perhatian?' perhatian':'')+'" data-admin-goto="'+view+'">'+isi+'</button>'
:'<div class="pm-card pm-admin-kpi">'+isi+'</div>'}
var tindakan=[],downloaderAdmin=d.downloader||{};
if(!downloaderAdmin.siap)tindakan.push(['ringkasan','Downloader belum siap ('+esc(downloaderAdmin.kode||'DL-TIDAK-DITEMUKAN')+')',esc(downloaderAdmin.peringatan||'cek diagnostik Downloader di Status sistem.')]);
if(stokSupAwal.level==='kritis'||stokSupAwal.level==='rendah')tindakan.push(['stok','Stok render '+esc(stokSupAwal.level),'sisa '+(stokSupAwal.saldo!=null?fmt(stokSupAwal.saldo)+' kredit':'tidak diketahui')+' — pertimbangkan top-up stok.']);
else if(stokSupAwal.saldo==null)tindakan.push(['stok','Stok render tidak terjangkau','cek ulang dari menu Stok Render.']);
if(invoiceMenunggu)tindakan.push(['order',fmt(invoiceMenunggu)+' invoice menunggu','di daftar terbaru — verifikasi pembayaran lalu aktifkan/tolak.']);
if(invoicePerluCek)tindakan.push(['order',fmt(invoicePerluCek)+' invoice QRIS perlu cek','rekonsiliasi status gateway.']);
if(d.cair_menunggu)tindakan.push(['pencairan',fmt(d.cair_menunggu)+' pencairan poin menunggu','total Rp'+fmt(d.cair_total_rp)+' — tandai dibayar atau tolak.']);
if(tiketTerbuka)tindakan.push(['tiket',fmt(tiketTerbuka)+' tiket support terbuka','balas/ubah status dari antrean lokal.']);
if(hargaTertahan)tindakan.push(['harga',fmt(hargaTertahan)+' perubahan harga tertahan','biaya sistem render berubah besar — setujui bila benar.']);
if(laporanMenunggu)tindakan.push(['order',fmt(laporanMenunggu)+' laporan moderasi menunggu','tinjau karya/komentar yang dilaporkan.']);
var totalOrder=Object.keys(d.order_per_status||{}).reduce(function(a,k){return a+(+d.order_per_status[k]||0)},0);
el('pmAdminRingkasan').innerHTML='<p class="pm-admin-seksi">Perlu tindakan</p>'
+(tindakan.length?'<div class="pm-admin-alerts">'+tindakan.map(function(t){
return '<button type="button" class="pm-admin-alert" data-admin-goto="'+t[0]+'"><span><b>'+t[1]+'</b> — '+t[2]+'</span><span>Buka ›</span></button>'}).join('')+'</div>'
:'<div class="pm-admin-aman">Tidak ada antrean mendesak. Downloader, stok, invoice, pencairan, tiket, harga, dan moderasi bersih.</div>')
+'<p class="pm-admin-seksi">Angka utama</p><div class="pm-grid">'
+kartu('Stok render',stokSupAwal.saldo!=null?fmt(stokSupAwal.saldo)+' kredit':'Tidak terjangkau',
esc(stokSupAwal.peringatan||('Level '+(stokSupAwal.level||'-')+' · pakai 7 hari '+fmt(stokSupAwal.pemakaian_7_hari||0)+' kredit')),'stok',stokSupAwal.level==='rendah'||stokSupAwal.level==='kritis'||stokSupAwal.saldo==null)
+kartu('Pengguna',fmt(d.total_user),'web + bot','pengguna')
+kartu('Kredit beredar',fmt(d.total_kredit),'saldo user · 1 kredit = Rp1','pengguna')
+kartu('Poin beredar',fmt(d.total_poin),'1 poin = Rp1','pencairan')
+kartu('Total order',fmt(totalOrder),'semua status generate','order')
+kartu('Invoice menunggu',fmt(invoiceMenunggu),'dari 30 invoice terbaru','order',invoiceMenunggu>0)
+kartu('Pencairan menunggu',fmt(d.cair_menunggu),'Rp'+fmt(d.cair_total_rp),'pencairan',d.cair_menunggu>0)
+kartu('Tiket terbuka',fmt(tiketTerbuka),'Jira '+(((d.jira||{}).aktif)?'AKTIF':'nonaktif'),'tiket',tiketTerbuka>0)
+'</div>'
+'<p class="pm-admin-seksi">Status sistem</p><div class="pm-admin-chips">'
+'<span class="pm-admin-chip-stat'+(d.qris_aktif?' aktif':'')+'">QRIS <b>'+(d.qris_aktif?'AKTIF':'Nonaktif')+'</b>'+((d.qris||{}).provider?' · '+esc(d.qris.provider):'')+'</span>'
+'<span class="pm-admin-chip-stat'+(d.otp_email_aktif?' aktif':'')+'">OTP email <b>'+(d.otp_email_aktif?'AKTIF':'Belum aktif')+'</b></span>'
+'<span class="pm-admin-chip-stat'+(d.google_aktif?' aktif':'')+'">Login Google <b>'+(d.google_aktif?'AKTIF':'Belum aktif')+'</b></span>'
+'<span class="pm-admin-chip-stat'+(((d.jira||{}).aktif)?' aktif':'')+'">Jira <b>'+(((d.jira||{}).aktif)?'AKTIF':'Nonaktif')+'</b></span>'
+'<span class="pm-admin-chip-stat'+(d.turnstile_aktif?' aktif':'')+'">Turnstile <b>'+(d.turnstile_aktif?'AKTIF':'Nonaktif')+'</b></span>'
+'<span class="pm-admin-chip-stat aktif">Anti temp-mail <b>AKTIF</b></span>'
+'<span class="pm-admin-chip-stat'+(downloaderAdmin.siap?' aktif':'')+'">Downloader <b>'+(downloaderAdmin.siap?'SIAP':'BELUM SIAP')+'</b>'+(downloaderAdmin.metode?' · '+esc(downloaderAdmin.metode):'')+(downloaderAdmin.versi?' · yt-dlp '+esc(downloaderAdmin.versi):'')+' · kode '+esc(downloaderAdmin.kode||'-')+'</span>'
+'</div>'
+'<p class="pm-sub">Diagnostik Downloader: resolver '+esc(downloaderAdmin.resolver_version||'-')+' · Python '+esc(downloaderAdmin.python||'-')+' · env '+(downloaderAdmin.env_terkonfigurasi?(downloaderAdmin.env_valid?'valid':'tidak valid'):'tidak diisi')+' · PATH '+(downloaderAdmin.path_ada?'ada':'tidak')+' · script '+(downloaderAdmin.script_ada?'ada':'tidak')+' · modul '+(downloaderAdmin.modul_importable?'importable':'tidak')+' · paket '+(downloaderAdmin.paket_ditemukan?'ditemukan':'tidak')+' · ffmpeg '+(downloaderAdmin.ffmpeg_ada?'ada':'tidak')+' · JS '+esc(downloaderAdmin.js_runtime||'tidak ada')+' · platform aktif '+esc((downloaderAdmin.platform_aktif||[]).join(', ')||'-')+((downloaderAdmin.platform_nonaktif||[]).length?' · nonaktif sementara '+esc(downloaderAdmin.platform_nonaktif.join(', ')):'')+(downloaderAdmin.peringatan?' · '+esc(downloaderAdmin.peringatan):'')+'</p>'
+'<p class="pm-admin-seksi">Order per status</p>'
+(totalOrder?'<div class="pm-admin-chips">'+Object.keys(d.order_per_status).sort(function(a,b){return d.order_per_status[b]-d.order_per_status[a]}).map(function(k){
return '<span class="pm-admin-chip-stat">'+esc(labelStatusOrder(k))+' <b>'+fmt(d.order_per_status[k])+'</b></span>'}).join('')+'</div>'
:'<div class="pm-admin-empty">Belum ada order generate.</div>')
+'<p class="pm-admin-seksi">Saldo teratas</p>'
+((d.saldo_teratas||[]).length?d.saldo_teratas.map(function(x){
return '<p class="pm-baris">User '+x.user+' — <b>'+fmt(x.kredit)+' kredit</b> · '+fmt(x.poin)+' poin</p>'}).join('')
:'<div class="pm-admin-empty">Belum ada saldo user.</div>');
el('pmAdminOrder').innerHTML='<div class="pm-admin-chips">'+'<span class="pm-admin-chip-stat">Invoice menunggu <b>'+fmt(invoiceMenunggu)+'</b></span>'+'<span class="pm-admin-chip-stat">QRIS perlu cek <b>'+fmt(invoicePerluCek)+'</b></span>'+'<span class="pm-admin-chip-stat">Laporan moderasi <b>'+fmt(laporanMenunggu)+'</b></span></div>'+'<h4>Order generate terbaru</h4>'
+(d.order_terbaru.length?d.order_terbaru.map(function(x){return '<p class="pm-baris">'+esc(x.model)+' • '+fmt(x.harga)+' kredit • '+esc(labelStatusOrder(x.status))+' • user '+x.user+' ('+esc(x.source)+')</p>'}).join(''):'<div class="pm-admin-empty">Belum ada order generate.</div>')
+'<h4>Invoice top up terbaru</h4>'
+'<p class="pm-sub">Gateway: '+esc((d.qris||{}).provider||'-')+' · '+esc((d.qris||{}).mode||'')+' · callback '+esc((d.qris||{}).callback_url||'')+' · kredensial lengkap: '+((d.qris||{}).provider_kredensial_lengkap?'ya':'belum')+' · QRIS lunas '+fmt(((d.qris||{}).lunas_qris||{}).jumlah||0)+' (Rp'+fmt(((d.qris||{}).lunas_qris||{}).total_rp||0)+', fee Rp'+fmt(((d.qris||{}).lunas_qris||{}).fee_rp||0)+')</p>'
+((d.invoice_terbaru||[]).length?d.invoice_terbaru.map(function(x){var qris=x.metode==='qris';return '<div class="pm-invoice"><b>'+esc(x.ref)+'</b> • user '+x.user+' • '+esc(x.metode||'manual')+(x.gateway?'/'+esc(x.gateway):'')+' • Rp'+fmt(x.jumlah_rp)+' • '+fmt(x.kredit||x.jumlah_rp)+' kredit'+(x.paket?' • paket '+esc(x.paket):'')+' • <b>'+esc(labelStatusOrder(x.status))+'</b>'+(x.gateway_ref?' • ref gateway '+esc(x.gateway_ref):'')+(x.fee_rp!=null?' • fee Rp'+fmt(x.fee_rp):'')+(x.kedaluwarsa?' • expiry '+new Date(x.kedaluwarsa*1000).toLocaleString('id-ID'):'')+(x.paid_at?' • lunas '+new Date(x.paid_at*1000).toLocaleString('id-ID'):'')+(x.last_error?' • <span>'+esc(x.last_error)+'</span>':'')+(!qris&&x.status==='menunggu'?' <button class="pmInvoicePutus pm-btn" data-ref="'+esc(x.ref)+'" data-setuju="1">Verifikasi & Aktifkan</button> <button class="pmInvoicePutus pm-btn2" data-ref="'+esc(x.ref)+'" data-setuju="0">Tolak</button>':'')+(qris&&['menunggu','perlu_cek','kedaluwarsa','gagal'].indexOf(x.status)>=0?' <button class="pmInvoiceReconcile pm-btn" data-ref="'+esc(x.ref)+'">Cek Status Gateway</button>':'')+'</div>'}).join(''):'<div class="pm-admin-empty">Belum ada invoice top up.</div>')
+'<h4>Laporan moderasi</h4>'+((d.laporan_menunggu||[]).length?d.laporan_menunggu.map(function(x){return '<p class="pm-baris">#'+x.id+' user '+x.user+' • '+esc(x.alasan)+' '+(x.oid?'<button class="pmModerasi pm-btn2" data-aksi="hide_post_refund" data-oid="'+esc(x.oid)+'" data-report="'+x.id+'">Sembunyikan + refund pembeli</button>':'')+(x.comment_id?'<button class="pmModerasi pm-btn2" data-aksi="hide_comment" data-comment="'+x.comment_id+'" data-report="'+x.id+'">Sembunyikan komentar</button>':'')+' <button class="pmModerasi pm-btn2" data-aksi="resolve_report" data-report="'+x.id+'">Selesai</button></p>'}).join(''):'<div class="pm-admin-empty">Tidak ada laporan moderasi menunggu.</div>')
+'<h4>Pembelian formula marketplace</h4>'+((d.pembelian_formula||[]).length?d.pembelian_formula.map(function(x){return '<p class="pm-baris">#'+x.id+' '+esc(x.judul||x.oid)+' • pembeli '+x.buyer+' • kreator '+x.seller+' • '+fmt(x.harga)+' kredit • royalti '+fmt(x.royalti)+' poin • platform '+fmt(x.biaya_platform)+' • <b>'+esc(labelStatusOrder(x.status))+'</b>'+(x.status==='paid'?' <button class="pmRefundFormula pm-btn2" data-pembelian="'+x.id+'">Refund pembeli</button>':'')+'</p>'}).join(''):'<div class="pm-admin-empty">Belum ada pembelian formula.</div>')
+'<h4>Storage & sosial</h4><p class="pm-baris">'+fmt((d.storage||{}).file||0)+' file • '+fmt(Math.round(((d.storage||{}).bytes||0)/1048576))+' MB • '+fmt((d.storage||{}).posting||0)+' posting publik • '+fmt((d.storage||{}).api_key_aktif||0)+' API key aktif</p>';
el('pmAdminPencairan').innerHTML='<div class="pm-admin-chips">'
+'<span class="pm-admin-chip-stat">Menunggu <b>'+fmt(d.cair_menunggu)+'</b></span>'
+'<span class="pm-admin-chip-stat">Total <b>Rp'+fmt(d.cair_total_rp)+'</b></span></div>'
+(d.pencairan_menunggu.length?d.pencairan_menunggu.map(function(x){
return '<div class="pm-invoice"><b>#'+x.id+' · user '+x.user+'</b> — Rp'+fmt(x.jumlah)
+'<div class="pm-admin-aksi"><button data-cair="'+x.id+'" data-bayar="1" class="pmCairPutus pm-btn">Sudah Dibayar</button>'
+'<button data-cair="'+x.id+'" data-bayar="0" class="pmCairPutus pm-btn2">Tolak (poin kembali)</button></div></div>'}).join('')
:'<div class="pm-admin-empty">Tidak ada pencairan menunggu. Pengajuan baru dari kreator akan tampil di sini.</div>');
document.querySelectorAll('.pmInvoicePutus').forEach(function(b){b.onclick=async function(){if(!confirm((b.dataset.setuju==='1'?'Verifikasi pembayaran dan aktifkan invoice ':'Tolak invoice ')+b.dataset.ref+'?'))return;var r=await fetch('/api/web/admin/invoice-decision',{method:'POST',headers:H,body:JSON.stringify({ref:b.dataset.ref,disetujui:b.dataset.setuju==='1'})});var d2=await r.json();if(!r.ok)alert(d2.error||'Invoice gagal diputuskan.');muatAdmin();muat();};});
document.querySelectorAll('.pmInvoiceReconcile').forEach(function(b){b.onclick=async function(){b.disabled=true;b.textContent='Mengecek gateway…';var r=await fetch('/api/web/admin/invoice-reconcile',{method:'POST',headers:H,body:JSON.stringify({ref:b.dataset.ref})});var d2=await r.json();if(!r.ok)alert(d2.error||'Rekonsiliasi gagal.');else alert('Invoice '+b.dataset.ref+': '+((d2.invoice||{}).status||'-'));muatAdmin();muat();};});
document.querySelectorAll('.pmRefundFormula').forEach(function(b){b.onclick=async function(){var alasan=prompt('Alasan refund pembelian formula:');if(!alasan)return;var r=await fetch('/api/web/admin/moderation',{method:'POST',headers:H,body:JSON.stringify({aksi:'refund_purchase',pembelian_id:+b.dataset.pembelian,alasan:alasan})});var d2=await r.json();if(!r.ok)alert(d2.error||'Refund gagal.');muatAdmin();muat();};});
document.querySelectorAll('.pmModerasi').forEach(function(b){b.onclick=async function(){await fetch('/api/web/admin/moderation',{method:'POST',headers:H,body:JSON.stringify({aksi:b.dataset.aksi,order_id:b.dataset.oid||'',comment_id:b.dataset.comment?+b.dataset.comment:null,report_id:+b.dataset.report})});muatAdmin();};});
document.querySelectorAll('.pmCairPutus').forEach(function(b){b.onclick=async function(){
if(!confirm(b.dataset.bayar==='1'?'Tandai pencairan #'+b.dataset.cair+' sudah dibayar?':'Tolak pencairan #'+b.dataset.cair+'? Poin kembali ke user.'))return;
b.disabled=true;await fetch('/api/web/admin/payout-decision',{method:'POST',headers:H,body:JSON.stringify({id:+b.dataset.cair,dibayar:b.dataset.bayar==='1'})});muatAdmin();};});
var kh=d.katalog_harga||{},tk=Object.keys(d.harga_tertahan||{});
el('pmAdminHarga').innerHTML='<h4>Harga tertahan ('+tk.length+')</h4>'
+(tk.length?tk.map(function(k){var v=d.harga_tertahan[k];return '<p class="pm-baris">'+esc(k)+' ('+esc(v.model)+'): biaya '+fmt(v.biaya_lama)+' → '+fmt(v.biaya_baru)+', jual '+fmt(v.jual_lama)+' → '+fmt(v.jual_baru)+'</p>'}).join('')
+'<div class="pm-row"><button id="pmSetujuiHarga" class="pm-btn">Setujui Semua Harga</button></div>'
:'<div class="pm-admin-empty">Tidak ada perubahan besar tertahan. Harga jual mengikuti biaya sistem render otomatis.</div>')
+'<h4>Katalog & margin internal ('+Object.keys(kh).length+' varian)</h4>'+'<div class="pm-admin-cari"><input id="pmAdminHargaCari" class="pm-input" type="search" placeholder="Cari model / tier…" aria-label="Cari harga model"><p class="pm-admin-cari-info" id="pmAdminHargaInfo"></p></div>'
+Object.keys(kh).sort().map(function(k){var v=kh[k];
return '<p class="pm-baris" data-cari="'+esc((k+' '+v.model+' '+v.tier).toLowerCase())+'">'+esc(k)+' · '+esc(v.model)+' · '+esc(v.tier)+' ×'+Number(v.markup).toFixed(2).replace('.',',')
+' · biaya sistem render internal '+fmt(v.biaya_supplier)+' → jual <b>'+fmt(v.harga_jual)+' kredit</b></p>'}).join('');
pasangCariAdmin('pmAdminHargaCari','pmAdminHargaInfo','#pmAdminHarga [data-cari]','varian harga');
var sh=el('pmSetujuiHarga');if(sh)sh.onclick=async function(){
if(!confirm('Setujui semua harga tertahan? Harga jual berubah mengikuti biaya sistem render baru.'))return;
sh.disabled=true;await fetch('/api/web/admin/approve-prices',{method:'POST',headers:H,body:'{}'});muatAdmin();};

var stokSup=d.stok_supplier||{};
el('pmAdminStok').innerHTML=(stokSup.peringatan?'<p class="pm-baris" style="border:1px solid rgba(230,200,135,.5);border-radius:12px;padding:10px 12px">⚠️ '+esc(stokSup.peringatan)+'</p>':'')
+'<div class="pm-grid">'
+kartu('Saldo stok render',stokSup.saldo!=null?fmt(stokSup.saldo)+' kredit':'Tidak terjangkau',stokSup.terjangkau?('Dicek '+(stokSup.diperiksa?new Date(stokSup.diperiksa*1000).toLocaleString('id-ID'):'-')):'Snapshot terakhir, sistem render tidak terjangkau')
+kartu('Level stok',esc(stokSup.level||'-'),'Rendah < '+fmt(stokSup.ambang_rendah||0)+' · kritis < '+fmt(stokSup.ambang_kritis||0)+' kredit')
+kartu('Pemakaian 7 hari',fmt(stokSup.pemakaian_7_hari||0)+' kredit','dari snapshot saldo stok')
+kartu('Pemakaian 30 hari',fmt(stokSup.pemakaian_30_hari||0)+' kredit','top-up stok tidak dihitung pemakaian')
+'</div><div class="pm-row"><button id="pmStokCekUlang" class="pm-btn">Cek Ulang Stok</button></div>'
+'<h4>Riwayat pemakaian &amp; top-up stok</h4>'
+((stokSup.riwayat||[]).length?stokSup.riwayat.map(function(x){return '<p class="pm-baris">'+(x.ts?new Date(x.ts*1000).toLocaleString('id-ID'):'-')+' · saldo <b>'+fmt(x.saldo)+' kredit</b>'+(x.delta?' · '+(x.delta<0?'pemakaian '+fmt(-x.delta):'top-up +'+fmt(x.delta))+' kredit':' · cek')+(x.sumber?' · '+esc(x.sumber):'')+'</p>'}).join(''):'<div class="pm-admin-empty">Belum ada snapshot stok. Klik Cek Ulang Stok untuk mencatat saldo pertama.</div>');
var tombolStok=el('pmStokCekUlang');if(tombolStok)tombolStok.onclick=async function(){tombolStok.disabled=true;tombolStok.textContent='Mengecek…';await muatAdmin(true);};
var jiraAdmin=d.jira||{},ringkasTiket=d.tiket_support_ringkasan||{};
el('pmAdminTiket').innerHTML='<p class="pm-sub">Jira: <b>'+(jiraAdmin.aktif?'AKTIF':'Nonaktif')+'</b>'+(jiraAdmin.project_key?' · proyek '+esc(jiraAdmin.project_key):'')+(jiraAdmin.base_url?' · '+esc(jiraAdmin.base_url):'')+' · kredensial lengkap: '+(jiraAdmin.kredensial_lengkap?'ya':'belum')+' · email pengguna ke Jira: '+(jiraAdmin.include_email?'ya':'tidak')+'</p>'
+'<div class="pm-admin-chips"><span class="pm-admin-chip-stat">Terbuka <b>'+fmt(ringkasTiket.terbuka||0)+'</b></span>'
+'<span class="pm-admin-chip-stat">Baru <b>'+fmt(ringkasTiket.baru||0)+'</b></span>'
+'<span class="pm-admin-chip-stat">Jira terkirim <b>'+fmt(((ringkasTiket.per_jira||{}).terkirim)||0)+'</b></span>'
+'<span class="pm-admin-chip-stat">Jira gagal <b>'+fmt(((ringkasTiket.per_jira||{}).gagal)||0)+'</b></span>'
+'<span class="pm-admin-chip-stat">Jira menunggu <b>'+fmt(((ringkasTiket.per_jira||{}).menunggu)||0)+'</b></span></div>'
+((d.tiket_support||[]).length?d.tiket_support.map(function(x){
var opsi=['baru','diproses','selesai','ditutup'].map(function(st){return '<option value="'+st+'"'+(x.status===st?' selected':'')+'>'+labelStatusTiket(st)+'</option>'}).join('');
return '<div class="pm-invoice"><b>#'+x.id+' · '+esc(x.judul)+'</b> <span class="pm-badge">'+esc(labelStatusTiket(x.status))+'</span><br>'
+'<span class="pm-sub">'+esc(x.kategori_label||x.kategori)+' · uid '+x.uid+(x.email?' · '+esc(x.email):'')+(x.referensi?' · ref '+esc(x.referensi):'')+(x.halaman?' · '+esc(x.halaman):'')+(x.created?' · '+new Date(x.created*1000).toLocaleString('id-ID'):'')+'</span>'
+'<p style="margin:8px 0;line-height:1.6">'+esc(x.pesan)+'</p>'
+'<p class="pm-sub">Jira: '+esc(x.jira_status||'nonaktif')+(x.jira_key?' · '+(x.jira_url?'<a class="pm-link" href="'+esc(x.jira_url)+'" target="_blank" rel="noopener">'+esc(x.jira_key)+'</a>':esc(x.jira_key)):'')+(x.jira_error?' · '+esc(x.jira_error):'')+(x.jira_attempts?' · percobaan '+fmt(x.jira_attempts):'')+'</p>'
+'<div class="pm-row" style="margin-bottom:0"><select class="pm-input pmTiketStatusPilih" data-id="'+x.id+'" style="width:auto;min-width:150px" aria-label="Status tiket #'+x.id+'">'+opsi+'</select>'
+'<button type="button" class="pm-btn2 pmTiketSimpan" data-id="'+x.id+'">Simpan Status</button>'
+(!x.jira_key?'<button type="button" class="pm-btn2 pmTiketRetryJira" data-id="'+x.id+'"'+(jiraAdmin.aktif?'':' disabled title="Jira belum aktif"')+'>Sinkron ke Jira</button>':'')
+'</div></div>'}).join(''):'<div class="pm-admin-empty">Belum ada tiket support. Tiket dari menu Bantuan &amp; Tiket user akan masuk antrean ini.</div>');
document.querySelectorAll('.pmTiketSimpan').forEach(function(b){b.onclick=async function(){
var pilih=document.querySelector('.pmTiketStatusPilih[data-id="'+b.dataset.id+'"]');
b.disabled=true;
try{var r=await fetch('/api/web/admin/support-ticket-update',{method:'POST',headers:H,body:JSON.stringify({id:+b.dataset.id,status:pilih.value})});var d2=await r.json().catch(function(){return{}});
if(!r.ok)alert(d2.error||'Status tiket gagal disimpan.');}catch(e){alert('Gagal menghubungi server.')}
muatAdmin();};});
document.querySelectorAll('.pmTiketRetryJira').forEach(function(b){b.onclick=async function(){
b.disabled=true;b.textContent='Menjadwalkan…';
try{var r=await fetch('/api/web/admin/support-ticket-update',{method:'POST',headers:H,body:JSON.stringify({id:+b.dataset.id,retry_jira:true})});var d2=await r.json().catch(function(){return{}});
if(!r.ok)alert(d2.error||'Sinkron Jira gagal dijadwalkan.');else alert('Sinkron Jira tiket #'+b.dataset.id+' dijadwalkan. Muat ulang panel untuk melihat hasilnya.');}catch(e){alert('Gagal menghubungi server.')}
muatAdmin();};});
el('pmAdminPengguna').innerHTML='<h4>Tambah / kurangi kredit manual</h4><p class="pm-sub">Untuk bonus, koreksi, atau refund manual — bukan top up berbayar, jadi tidak memicu poin referral dan tidak tercatat sebagai invoice. Jumlah positif = tambah, negatif = kurangi; saldo tidak bisa jadi negatif. Alasan wajib dan tercatat di riwayat kredit user. uid akun web negatif, uid user bot positif (lihat Saldo teratas).</p>'
+'<div class="pm-row"><input id="pmKreditUid" class="pm-input" style="flex:1 1 140px;width:auto" inputmode="numeric" placeholder="uid user, mis. -3 atau 123456" aria-label="uid user">'
+'<input id="pmKreditJumlah" class="pm-input" style="flex:1 1 160px;width:auto" inputmode="numeric" placeholder="Jumlah, mis. 50000 atau -5000" aria-label="Jumlah kredit">'
+'<input id="pmKreditAlasan" class="pm-input" style="flex:2 1 200px;width:auto" maxlength="200" placeholder="Alasan (wajib), mis. bonus promo" aria-label="Alasan penyesuaian">'
+'<button id="pmKreditKirim" class="pm-btn">Sesuaikan Kredit</button></div>'
+'<h4>Akun web terdaftar ('+((d.pengguna||[]).length)+')</h4><p class="pm-sub">Akun terbelah terlihat dari uid berbeda dengan saldo/order terpisah. Gabung memindah saldo, poin, order, dan identitas ke uid tujuan; data tidak dihapus.</p>'+'<div class="pm-admin-cari"><input id="pmAdminUserCari" class="pm-input" type="search" placeholder="Cari nama / email / uid…" aria-label="Cari pengguna"><p class="pm-admin-cari-info" id="pmAdminUserInfo"></p></div>'
+((d.pengguna||[]).length?d.pengguna.map(function(x){
return '<p class="pm-baris" data-cari="'+esc(((x.nama||'')+' '+x.email+' '+x.uid).toLowerCase())+'"><b>'+esc(x.nama||'-')+'</b> · '+esc(x.email)+' · uid '+x.uid+(x.via_google?' · Google':' · OTP/email')+' · <b>'+fmt(x.saldo||0)+' kredit</b> · '+fmt(x.poin||0)+' poin · '+fmt(x.orders||0)+' order ('+fmt(x.karya||0)+' karya)'+(x.verified?' <span class="pm-verified">✓ Terverifikasi</span>':'')+'<span class="pm-admin-user-actions"><button class="pmVerifyUser pm-btn2" data-uid="'+x.uid+'" data-verified="'+(x.verified?'1':'0')+'" style="padding:6px 12px">'+(x.verified?'Cabut badge':'Beri badge ✓')+'</button> <button class="pmKreditUser pm-btn2" data-uid="'+x.uid+'" style="padding:6px 12px">Kredit…</button> <button class="pmGabungUser pm-btn2" data-uid="'+x.uid+'" style="padding:6px 12px">Gabung ke uid…</button></span></p>'}).join('')
:'<div class="pm-admin-empty">Belum ada akun web terdaftar.</div>')
+'<h4>Saldo teratas</h4>'+d.saldo_teratas.map(function(x){return '<p class="pm-baris">User '+x.user+' — '+fmt(x.kredit)+' kredit • '+fmt(x.poin)+' poin <button class="pmKreditUser pm-btn2" data-uid="'+x.user+'" style="padding:6px 12px">Kredit…</button></p>'}).join('');
pasangCariAdmin('pmAdminUserCari','pmAdminUserInfo','#pmAdminPengguna [data-cari]','akun web');
ikatGotoAdmin();
var tombolKreditForm=el('pmKreditKirim');
if(tombolKreditForm)tombolKreditForm.onclick=async function(){
var uidTeks=el('pmKreditUid').value.trim();
if(!/^-?[0-9]+$/.test(uidTeks)||!parseInt(uidTeks,10)){alert('uid wajib bilangan bulat bukan nol (akun web negatif, user bot positif).');return}
var jumlah=parseJumlahKredit(el('pmKreditJumlah').value);
if(jumlah===null){alert('Jumlah wajib bilangan bulat bukan nol, maksimal 10.000.000, tanpa titik/koma. Negatif untuk kurangi, mis. -5000.');return}
var alasan=el('pmKreditAlasan').value.trim();
if(!alasan){alert('Alasan wajib diisi.');return}
await kirimPenyesuaianKredit(parseInt(uidTeks,10),jumlah,alasan,tombolKreditForm);};
document.querySelectorAll('.pmKreditUser').forEach(function(b){b.onclick=async function(){
var uid=+b.dataset.uid;
var jumlah=parseJumlahKredit(prompt('Tambah/kurangi kredit uid '+uid+' berapa? Angka bulat tanpa titik/koma, maksimal 10.000.000. Positif = tambah (mis. 50000), negatif = kurangi (mis. -5000).'));
if(jumlah===null){alert('Jumlah tidak valid. Batal, tidak ada perubahan.');return}
var alasan=prompt('Alasan penyesuaian untuk uid '+uid+' (wajib, tercatat di riwayat kredit user):');
if(!alasan||!alasan.trim()){alert('Alasan wajib diisi. Batal, tidak ada perubahan.');return}
await kirimPenyesuaianKredit(uid,jumlah,alasan.trim(),b);};});
document.querySelectorAll('.pmVerifyUser').forEach(function(b){b.onclick=async function(){
var uid=+b.dataset.uid,beri=b.dataset.verified!=='1';
if(!confirm((beri?'Beri':'Cabut')+' badge verifikasi kreator uid '+uid+'?'))return;
var r=await apiPost('/api/web/admin/verify-creator',{uid:uid,verified:beri});
if(!r.ok){alert(r.data.error||'Badge gagal diubah.');return}
alert('Badge verifikasi '+(beri?'diberikan':'dicabut')+' untuk uid '+uid+'.');muatAdmin();};});
document.querySelectorAll('.pmGabungUser').forEach(function(b){b.onclick=async function(){
var sumber=+b.dataset.uid;var tujuan=prompt('Gabung akun uid '+sumber+' ke uid tujuan berapa? Saldo, poin, order, dan identitas dipindah; data tidak dihapus.');
if(!tujuan)return;tujuan=parseInt(tujuan,10);if(!tujuan||tujuan===sumber){alert('Uid tujuan tidak valid.');return}
if(!confirm('Gabung uid '+sumber+' ke uid '+tujuan+'?'))return;
var r=await fetch('/api/web/admin/merge-users',{method:'POST',headers:H,body:JSON.stringify({source_uid:sumber,target_uid:tujuan})});
var d2=await r.json();if(!r.ok){alert(d2.error||'Penggabungan gagal.');return}
alert('Akun tergabung. Saldo uid '+tujuan+': '+fmt(d2.saldo)+' kredit.');muatAdmin();muat();};});
}
/* Template Prompt Tool: 320 prompt dwibahasa dimuat sekali dari
   server (guest boleh lihat/salin; generate wajib login di Studio). */
var gudangData=null,gudangMemuat=false,gudangTampil=60;
function gudangBahasa(){return el('pmGudangBahasa').value==='en'?'en':'id'}
function muatGudang(){
if(gudangData){renderGudang();return}
if(gudangMemuat)return;
gudangMemuat=true;
el('pmGudangJumlah').textContent='Memuat template…';
fetch('/api/web/gudang-prompt').then(function(r){if(!r.ok)throw new Error(r.status);return r.json()})
.then(function(d){gudangData=(d&&d.prompts)||[];gudangMemuat=false;renderGudang()})
.catch(function(){gudangMemuat=false;
el('pmGudangJumlah').textContent='Template gagal dimuat. Cek koneksi lalu buka lagi tab ini.';
el('pmGudang').innerHTML='';el('pmGudangLebih').style.display='none'});}
function renderGudang(){
if(!gudangData)return;
var q=(el('pmGudangCari').value||'').toLowerCase().trim(),
kat=el('pmGudangKategori').value,jenis=el('pmGudangJenis').value,bhs=gudangBahasa();
var daftar=gudangData.map(function(p,i){return{p:p,i:i}}).filter(function(x){
var p=x.p;
if(kat!=='semua'&&p.kategori!==kat)return false;
if(jenis!=='semua'&&p.jenis!==jenis)return false;
if(!q)return true;
return (p.judul+' '+p.judul_en+' '+p.kategori+' '+p.jenis+' '+p.id+' '+p.en).toLowerCase().indexOf(q)>=0});
var tampil=daftar.slice(0,gudangTampil);
el('pmGudangJumlah').textContent=daftar.length+' dari '+gudangData.length+' prompt'
+(kat!=='semua'?' · kategori '+kat:'')+(jenis!=='semua'?' · jenis '+jenis:'')
+' · bahasa '+(bhs==='en'?'English':'Indonesia')
+(q?' · pencarian "'+el('pmGudangCari').value+'"':'')
+(daftar.length>tampil.length?' · menampilkan '+tampil.length+' pertama':'');
el('pmGudang').innerHTML=tampil.length?tampil.map(function(x){
var p=x.p;
return '<div class="pm-gudang-kartu"><b>'+esc(bhs==='en'?p.judul_en:p.judul)+'</b>'
+'<span class="pm-gudang-meta">'+esc(p.kategori)+' · '+esc(p.jenis)+(p.rasio?' · '+esc(p.rasio):'')+'</span>'
+'<p class="pm-gudang-isi">'+esc(p[bhs])+'</p>'
+'<div class="pm-gudang-aksi"><button type="button" class="pm-btn" data-gudang-pakai="'+x.i+'">Pakai di Studio</button>'
+'<button type="button" class="pm-btn2" data-gudang-builder="'+x.i+'">Builder</button>'
+'<button type="button" class="pm-btn2" data-gudang-salin="'+x.i+'">Salin</button></div></div>'}).join('')
:'<p class="pm-sub">Tidak ada prompt yang cocok. Coba kata, kategori, atau jenis lain.</p>';
el('pmGudangLebih').style.display=daftar.length>tampil.length?'':'none';
document.querySelectorAll('[data-gudang-pakai]').forEach(function(b){b.onclick=function(){
var p=gudangData[+b.dataset.gudangPakai];
if(p.rasio&&typeof keStudioRasio==='function')keStudioRasio(p[gudangBahasa()],p.jenis,p.rasio);
else keStudio(p[gudangBahasa()],p.jenis);}});
document.querySelectorAll('[data-gudang-builder]').forEach(function(b){b.onclick=function(){
var p=gudangData[+b.dataset.gudangBuilder];
ptSetMode(p.jenis==='gambar'?'gambar':'video');
el('pmPtSubjek').value=(gudangBahasa()==='en'?p.judul_en:p.judul);
el('pmPtDetail').value=p[gudangBahasa()];
if(p.rasio)ptSetSelect('pmPtRasio',p.rasio);
ptTab('builder');buatPromptTool();}});
document.querySelectorAll('[data-gudang-salin]').forEach(function(b){b.onclick=function(){
var p=gudangData[+b.dataset.gudangSalin];
salinTeks(p[gudangBahasa()],el('pmGudangJumlah'),'Prompt "'+(gudangBahasa()==='en'?p.judul_en:p.judul)+'" tersalin.');}});}
function gudangFilterBaru(){gudangTampil=60;renderGudang()}
el('pmGudangCari').oninput=gudangFilterBaru;
el('pmGudangKategori').onchange=gudangFilterBaru;
el('pmGudangJenis').onchange=gudangFilterBaru;
el('pmGudangBahasa').onchange=renderGudang;
el('pmGudangLebih').onclick=function(){gudangTampil+=60;renderGudang()};


/* ===== Prompt Tool gratis (pengganti Gudang Prompt) =====
   Semua penyusunan lokal di browser: tanpa kredit, tanpa stok
   render, Guest boleh. Model tujuan diambil dari katalog web
   yang sama dengan Studio (/api/web/catalog lewat modelsWeb).
   Dropdown memakai custom PIN MEDIA otomatis. */
var ptMode='gambar',ptHasil=null,ptAlur=null,ptKar=null;
var PT_FRAMEWORK={
gambar:[['subjek-detail-cahaya','Subjek – Detail – Cahaya'],['produk-komersial','Produk Komersial'],['karakter-konsisten','Karakter Konsisten'],['sinematik','Sinematik'],['potret-editorial','Potret Editorial'],['flat-lay','Flat Lay / Still Life']],
video:[['adegan-gerakan-kamera','Adegan – Gerakan – Kamera'],['faceless-bertahap','Faceless Bertahap'],['sebelum-sesudah','Sebelum – Sesudah'],['pov-cerita','POV Cerita'],['produk-demo','Demo Produk'],['sinematik','Sinematik'],['loop-ambience','Loop Ambience']]};
var PT_EN={'sinematik':'cinematic','foto realistis':'photorealistic','anime':'anime','3D render':'3D render','foto produk premium':'premium product photography','ilustrasi flat':'flat illustration','dokumenter':'documentary','kartun':'cartoon',
'cahaya alami lembut':'soft natural light','golden hour hangat':'warm golden hour light','studio terang bersih':'clean bright studio light','neon malam kontras':'contrasty neon night light','mendung difus':'diffused overcast light','dramatis chiaroscuro':'dramatic chiaroscuro lighting',
'eye-level, lensa 35mm':'eye-level shot, 35mm lens','close-up, lensa 85mm, bokeh lembut':'close-up, 85mm lens, soft bokeh','wide shot, lensa 24mm':'wide shot, 24mm lens','drone aerial perlahan':'slow aerial drone shot','dolly-in perlahan':'slow dolly-in','handheld natural':'natural handheld camera','statis tripod':'locked-off tripod shot'};
function ptModelList(jenis){return modelsWeb.filter(function(m){var j=jenisModel(m);
return jenis==='gambar'?j==='gambar':(j==='video'||j==='motion')})
.sort(function(a,b){return ((a.tier==='premium')-(b.tier==='premium'))||hargaUrut(a)-hargaUrut(b)})}
function ptModel(key){return modelsWeb.filter(function(m){return m.key===key})[0]||null}
function ptIsiModel(id,jenis){var box=el(id);if(!box)return;var kini=box.value;
var daftar=ptModelList(jenis);
box.innerHTML=daftar.length?daftar.map(function(m){
return '<option value="'+esc(m.key)+'">'+esc(m.nama)+' · '+labelTier(m.tier)+' · mulai '+fmt(hargaMulai(m))+' kredit'+(m.durasi?' · '+m.durasi+' dtk':'')+'</option>'}).join('')
:'<option value="">Katalog model belum termuat</option>';
if(daftar.some(function(m){return m.key===kini}))box.value=kini;else if(daftar.length)box.value=daftar[0].key;
box.disabled=!daftar.length}
function ptSetSelect(id,nilai){var box=el(id);if(!box)return;
for(var i=0;i<box.options.length;i++){if(box.options[i].value===String(nilai)){box.value=String(nilai);return}}}
function ptIsiFramework(){var box=el('pmPtFramework');var kini=box.value;
box.innerHTML=PT_FRAMEWORK[ptMode].map(function(f){
return '<option value="'+f[0]+'">'+f[1]+'</option>'}).join('');
if(PT_FRAMEWORK[ptMode].some(function(f){return f[0]===kini}))box.value=kini;else box.value=PT_FRAMEWORK[ptMode][0][0]}
function ptPerbaruiModel(){var m=ptModel(el('pmPtModel').value);
var rasio=m&&m.aspek&&m.aspek.length?m.aspek:['9:16','16:9','1:1','4:5','3:4'];
var kiniR=el('pmPtRasio').value;
el('pmPtRasio').innerHTML=rasio.map(function(r){return '<option value="'+esc(r)+'">'+esc(r)+'</option>'}).join('');
ptSetSelect('pmPtRasio',rasio.indexOf(kiniR)>=0?kiniR:(rasio.indexOf('9:16')>=0?'9:16':rasio[0]));
var durasi=[];(m&&m.varian||[]).forEach(function(v){if(v.durasi&&durasi.indexOf(v.durasi)<0)durasi.push(v.durasi)});
durasi.sort(function(a,b){return a-b});
el('pmPtDurasiBox').style.display=(ptMode==='video'&&durasi.length)?'':'none';
el('pmPtDurasi').innerHTML=durasi.map(function(d){return '<option value="'+d+'">'+d+' detik</option>'}).join('');
if(m&&m.durasi)ptSetSelect('pmPtDurasi',m.durasi);
el('pmPtModelInfo').textContent=m?('Menyusun prompt di sini gratis. '+(m.deskripsi||'')):'Katalog model belum termuat, prompt tetap bisa disusun.'}
function ptIsiSemuaModel(){ptIsiModel('pmPtModel',ptMode);ptIsiFramework();ptPerbaruiModel();
ptIsiModel('pmPtAlurModelGambar','gambar');ptIsiModel('pmPtAlurModelVideo','video');
ptIsiModel('pmPtImpModel',el('pmPtImpMode').value);
ptIsiModel('pmPtKarModelGambar','gambar');ptIsiModel('pmPtKarModelVideo','video');
renderPtKatalog()}
function ptTab(nama){document.querySelectorAll('[data-pt-tab]').forEach(function(b){
b.classList.toggle('aktif',b.dataset.ptTab===nama)});
document.querySelectorAll('[data-pt-panel]').forEach(function(p){
p.style.display=p.dataset.ptPanel===nama?'':'none'});
if(nama==='template')muatGudang();
if(nama==='katalog')renderPtKatalog();
if(nama==='tersimpan')renderPtSimpanan()}
document.querySelectorAll('[data-pt-tab]').forEach(function(b){
b.onclick=function(){ptTab(b.dataset.ptTab)}});
function ptSetMode(mode){ptMode=mode==='video'?'video':'gambar';
document.querySelectorAll('[data-pt-mode]').forEach(function(b){
b.classList.toggle('aktif',b.dataset.ptMode===ptMode)});
ptIsiModel('pmPtModel',ptMode);ptIsiFramework();ptPerbaruiModel()}
document.querySelectorAll('[data-pt-mode]').forEach(function(b){
b.onclick=function(){ptSetMode(b.dataset.ptMode)}});
el('pmPtModel').onchange=ptPerbaruiModel;
var PT_PRESET={
produk:{mode:'gambar',framework:'produk-komersial',gaya:'foto produk premium',cahaya:'studio terang bersih',kamera:'close-up, lensa 85mm, bokeh lembut',rasio:'4:5',mood:'bersih, premium, palet ivory-emas',detail:'label produk terbaca jelas, refleksi halus'},
thumbnail:{mode:'gambar',framework:'sinematik',gaya:'sinematik',cahaya:'golden hour hangat',kamera:'close-up, lensa 85mm, bokeh lembut',rasio:'16:9',mood:'kontras tinggi, ekspresi jelas',detail:'subjek besar di kanan, ruang kosong untuk judul'},
karakter:{mode:'gambar',framework:'karakter-konsisten',gaya:'foto realistis',cahaya:'cahaya alami lembut',kamera:'eye-level, lensa 35mm',rasio:'4:5',mood:'natural, konsisten antar adegan',detail:'wajah dan outfit sama persis di semua hasil'},
faceless:{mode:'video',framework:'faceless-bertahap',gaya:'sinematik',cahaya:'cahaya alami lembut',kamera:'dolly-in perlahan',rasio:'9:16',mood:'ritme cepat, teks besar mudah dibaca',detail:'tanpa wajah, B-roll berganti tiap 2-3 detik'},
sinematik:{mode:'video',framework:'sinematik',gaya:'sinematik',cahaya:'dramatis chiaroscuro',kamera:'dolly-in perlahan',rasio:'16:9',mood:'moody, palet teal dan emas',detail:'kedalaman bidang dangkal, grain film halus'},
iklan:{mode:'video',framework:'produk-demo',gaya:'foto produk premium',cahaya:'studio terang bersih',kamera:'close-up, lensa 85mm, bokeh lembut',rasio:'9:16',mood:'segar, menjual, warna cerah',detail:'produk hero di tengah, gerakan memutar perlahan'}};
document.querySelectorAll('[data-pt-preset]').forEach(function(b){b.onclick=function(){
var p=PT_PRESET[b.dataset.ptPreset];if(!p)return;ptSetMode(p.mode);
ptSetSelect('pmPtFramework',p.framework);ptSetSelect('pmPtGaya',p.gaya);
ptSetSelect('pmPtCahaya',p.cahaya);ptSetSelect('pmPtKamera',p.kamera);
ptSetSelect('pmPtRasio',p.rasio);el('pmPtMood').value=p.mood;
el('pmPtDetail').value=p.detail;el('pmPtSubjek').focus()}});
document.querySelectorAll('[data-pt-neg]').forEach(function(b){b.onclick=function(){
var box=el('pmPtNegative'),kata=b.dataset.ptNeg;
var ada=box.value.toLowerCase().indexOf(kata)>=0;
b.classList.toggle('aktif',!ada);
if(!ada)box.value=box.value?box.value+', '+kata:kata;
else box.value=box.value.split(',').map(function(x){return x.trim()})
.filter(function(x){return x&&x.toLowerCase()!==kata}).join(', ')}});
function ptTipsModel(m){if(!m)return 'Pilih model tujuan agar prompt menyesuaikan katalog.';
var n=m.nama.toLowerCase();
if(n.indexOf('kling')>=0||n.indexOf('seedance')>=0||n.indexOf('wan')>=0)
return 'Tips '+m.nama+': tulis satu aksi utama per prompt, sebut arah gerakan kamera, hindari banyak subjek bergerak bersamaan.';
if(n.indexOf('veo')>=0||n.indexOf('omni')>=0||n.indexOf('grok')>=0)
return 'Tips '+m.nama+': urutan subjek → aksi → latar → kamera bekerja baik; dialog tulis dalam tanda kutip bila perlu.';
if(n.indexOf('nano')>=0||n.indexOf('banana')>=0||n.indexOf('gpt')>=0||n.indexOf('seedream')>=0)
return 'Tips '+m.nama+': detail material, cahaya, dan komposisi lebih berpengaruh daripada kata sifat bertumpuk; sebut rasio di prompt.';
if(n.indexOf('motion')>=0||n.indexOf('upscale')>=0||n.indexOf('swap')>=0)
return 'Tips '+m.nama+': model ini bekerja dari media acuan, prompt cukup menjelaskan hasil akhir dan yang harus dipertahankan.';
return 'Tips '+m.nama+': subjek jelas, satu aksi, cahaya dan kamera disebut, negative prompt singkat.'}
function buatPromptTool(){var m=ptModel(el('pmPtModel').value);
var subjek=el('pmPtSubjek').value.trim()||'subjek utama yang menarik';
var aksi=el('pmPtAksi').value.trim(),lokasi=el('pmPtLokasi').value.trim();
var gaya=el('pmPtGaya').value,cahaya=el('pmPtCahaya').value,kamera=el('pmPtKamera').value;
var mood=el('pmPtMood').value.trim(),detail=el('pmPtDetail').value.trim();
var rasio=el('pmPtRasio').value,framework=el('pmPtFramework').value;
var durasi=ptMode==='video'&&el('pmPtDurasi').value?el('pmPtDurasi').value:'';
var neg=el('pmPtNegative').value.trim()||
(ptMode==='video'?'buram, wajah berubah, tangan cacat, teks acak, watermark':'buram, distorsi, teks acak, watermark, kualitas rendah');
var bagian=[subjek];
if(aksi)bagian.push(aksi);
if(lokasi)bagian.push('di '+lokasi);
bagian.push('gaya '+gaya,cahaya,kamera);
if(mood)bagian.push(mood);
if(detail)bagian.push(detail);
var inti=bagian.join(', ');
var pembuka={ 'subjek-detail-cahaya':'Gambar '+rasio+', ',
'produk-komersial':'Foto produk komersial '+rasio+', ',
'karakter-konsisten':'Potret karakter konsisten '+rasio+', ',
'sinematik':(ptMode==='video'?'Video sinematik ':'Gambar sinematik ')+rasio+', ',
'potret-editorial':'Potret editorial '+rasio+', ',
'flat-lay':'Flat lay '+rasio+', ',
'adegan-gerakan-kamera':'Video '+rasio+(durasi?' durasi '+durasi+' detik':'')+', ',
'faceless-bertahap':'Video faceless '+rasio+(durasi?' durasi '+durasi+' detik':'')+', tanpa wajah, ',
'sebelum-sesudah':'Video sebelum-sesudah '+rasio+(durasi?' durasi '+durasi+' detik':'')+', transisi jelas di tengah, ',
'pov-cerita':'Video POV '+rasio+(durasi?' durasi '+durasi+' detik':'')+', sudut pandang orang pertama, ',
'produk-demo':'Video demo produk '+rasio+(durasi?' durasi '+durasi+' detik':'')+', ',
'loop-ambience':'Video loop ambience '+rasio+(durasi?' durasi '+durasi+' detik':'')+', gerakan sangat perlahan dan mulus berulang, '
}[framework]||((ptMode==='video'?'Video ':'Gambar ')+rasio+', ');
var penutup=ptMode==='video'
?', gerakan natural dan konsisten, detail tajam, tanpa distorsi'
:', komposisi rapi, detail tinggi, kualitas profesional';
var promptId=pembuka+inti+penutup;
var enBagian=[subjek];
if(aksi)enBagian.push(aksi);
if(lokasi)enBagian.push('at '+lokasi);
enBagian.push((PT_EN[gaya]||gaya)+' style',PT_EN[cahaya]||cahaya,PT_EN[kamera]||kamera);
if(mood)enBagian.push(mood);
if(detail)enBagian.push(detail);
var promptEn=(ptMode==='video'?'Video ':'Image ')+rasio+
(durasi?', '+durasi+' seconds':'')+', '+enBagian.join(', ')+
(ptMode==='video'?', natural consistent motion, sharp detail, no distortion'
:', clean composition, high detail, professional quality');
var skor=25+(aksi?15:0)+(lokasi?12:0)+(mood?10:0)+(detail?13:0)+
(el('pmPtNegative').value.trim()?10:0)+(m?15:0);
skor=Math.min(100,skor);
var variasi=[1,2,3].map(function(i){
var ubah=['sudut kamera sedikit lebih dekat, fokus pada ekspresi dan tekstur',
'latar lebih sederhana agar subjek makin menonjol',
'cahaya lebih dramatis, kontras dan bayangan lebih tegas'][i-1];
return 'Variasi '+i+': '+promptId+', '+ubah}).join('\\n\\n');
ptHasil={mode:ptMode,model:m?m.key:'',modelNama:m?m.nama:'',rasio:rasio,
durasi:durasi,promptId:promptId,promptEn:promptEn,negative:neg,skor:skor};
el('pmPtHasilId').value=promptId;el('pmPtHasilEn').value=promptEn;
el('pmPtHasilNeg').value=neg;el('pmPtVariasi').value=variasi;
el('pmPtSkor').textContent='Skor '+skor+'/100';
el('pmPtSkorBar').style.width=skor+'%';
el('pmPtTips').textContent=ptTipsModel(m)+
' Versi English memakai struktur Inggris; istilah khusus dari ide kamu periksa lagi sebelum generate.';
el('pmPtHasilBox').style.display='block';
el('pmPtStatus').textContent='Prompt jadi, gratis dan lokal. Pakai di Studio untuk generate (masuk dulu), atau salin/simpan.';
return ptHasil}
el('pmPtBuat').onclick=buatPromptTool;
function ptKeStudio(prompt,modelKey,rasio){el('pmPrompt').value=prompt;
el('pmPrompt').oninput();
if(modelKey&&ptModel(modelKey))pilihModel(modelKey,true);
else bukaStudioJenis(ptMode);
if(rasio)ptSetSelect('pmRasio',rasio);
if(el('pmRasio').onchange)el('pmRasio').onchange()}
el('pmPtPakai').onclick=function(){var h=ptHasil||buatPromptTool();
ptKeStudio(gabungNegative(el('pmPtHasilId').value,el('pmPtHasilNeg').value),h.model,h.rasio)};
el('pmPtSalin').onclick=function(){if(!ptHasil)buatPromptTool();
salinTeks(gabungNegative(el('pmPtHasilId').value,el('pmPtHasilNeg').value),el('pmPtStatus'),'Prompt Indonesia tersalin.')};
el('pmPtSalinEn').onclick=function(){if(!ptHasil)buatPromptTool();
salinTeks(gabungNegative(el('pmPtHasilEn').value,el('pmPtHasilNeg').value),el('pmPtStatus'),'Prompt English tersalin.')};
function ptUnduh(nama,isi){var a=document.createElement('a');
a.href=URL.createObjectURL(new Blob([isi],{type:'text/plain;charset=utf-8'}));
a.download=nama;document.body.appendChild(a);a.click();
setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},400)}
el('pmPtUnduh').onclick=function(){var h=ptHasil||buatPromptTool();
ptUnduh('prompt-tool-pinmedia.txt','Prompt Tool PIN MEDIA (gratis)\\nModel tujuan: '+(h.modelNama||'-')+
'\\nSkor: '+h.skor+'/100\\n\\n[Indonesia]\\n'+h.promptId+
'\\n\\n[English]\\n'+h.promptEn+'\\n\\n[Negative]\\n'+h.negative+
'\\n\\n[Variasi]\\n'+el('pmPtVariasi').value)};
el('pmPtSimpan').onclick=function(){var h=ptHasil||buatPromptTool();
ptSimpan('Prompt '+(h.mode==='video'?'Video':'Gambar')+' · '+(h.modelNama||'tanpa model'),
h.promptId+'\\nNegative prompt: '+h.negative,h.mode,el('pmPtStatus'))};
/* Tersimpan di perangkat */
function ptSimpanan(){try{return JSON.parse(localStorage.getItem('pm-prompt-tool-simpanan')||'[]')}catch(e){return[]}}
function ptSimpan(judul,isi,jenis,statusEl){
if(sudahMasuk){gpSimpanKeAkun(judul,isi,jenis,statusEl);return}
var daftar=ptSimpanan();
daftar.unshift({judul:judul,isi:isi,jenis:jenis||'gambar',ts:Date.now()});
daftar=daftar.slice(0,60);
try{localStorage.setItem('pm-prompt-tool-simpanan',JSON.stringify(daftar))}catch(e){}
if(statusEl)statusEl.textContent='Tersimpan di perangkat ini (tab Tersimpan). Login agar tersimpan di Gudang Prompt Pribadi akunmu.';
renderPtSimpanan()}
function renderPtSimpanan(){var daftar=ptSimpanan();var box=el('pmPtSimpanList');if(!box)return;
el('pmPtSimpanStatus').textContent=daftar.length?daftar.length+' prompt tersimpan di perangkat ini.':'Belum ada simpanan. Buat prompt lalu tekan Simpan.';
box.innerHTML=daftar.map(function(x,i){
return '<div class="pm-pt-simpan-kartu"><b>'+esc(x.judul)+'</b> <span class="pm-gudang-meta">'+esc(labelJenisKarya(x.jenis))+' · '+new Date(x.ts).toLocaleString('id-ID')+'</span><p>'+esc(x.isi)+'</p><div class="pm-row" style="margin:0"><button type="button" class="pm-btn" data-pt-simpan-pakai="'+i+'">Pakai di Studio</button><button type="button" class="pm-btn2" data-pt-simpan-salin="'+i+'">Salin</button><button type="button" class="pm-btn2" data-pt-simpan-hapus="'+i+'">Hapus</button></div></div>'}).join('');
box.querySelectorAll('[data-pt-simpan-pakai]').forEach(function(b){b.onclick=function(){
var x=ptSimpanan()[+b.dataset.ptSimpanPakai];if(!x)return;
ptSetMode(x.jenis==='gambar'?'gambar':'video');ptKeStudio(x.isi,'','')}});
box.querySelectorAll('[data-pt-simpan-salin]').forEach(function(b){b.onclick=function(){
var x=ptSimpanan()[+b.dataset.ptSimpanSalin];if(x)salinTeks(x.isi,el('pmPtSimpanStatus'),'Prompt tersalin.')}});
box.querySelectorAll('[data-pt-simpan-hapus]').forEach(function(b){b.onclick=function(){
var daftar=ptSimpanan();daftar.splice(+b.dataset.ptSimpanHapus,1);
try{localStorage.setItem('pm-prompt-tool-simpanan',JSON.stringify(daftar))}catch(e){}
renderPtSimpanan()}})}
/* ===== Gudang Prompt Pribadi (simpanan akun, terpisah Prompt Tool) ===== */
var gpDaftar=[],gpEditId=null,gpTotal=0,gpCariTimer=null;
async function gpSimpanKeAkun(judul,isi,jenis,statusEl){
if(statusEl)statusEl.textContent='Menyimpan ke Gudang Prompt Pribadi…';
try{var r=await fetch('/api/web/prompt-pribadi',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({judul:judul,isi:isi,jenis:jenis||'gambar'})});
var d=await r.json().catch(function(){return{}});
if(!r.ok)throw new Error(d.error||'Gagal menyimpan.');
if(statusEl)statusEl.textContent='Tersimpan di Gudang Prompt Pribadi akunmu.';
}catch(e){if(statusEl)statusEl.textContent=e.message||'Gagal menyimpan ke akun.'}}
function gpIsiModel(){var sel=el('pmGpModel');if(!sel||!modelsWeb.length)return;
var kini=sel.value;
sel.innerHTML='<option value="">Tanpa model khusus</option>'+modelsWeb.map(function(m){
return '<option value="'+esc(m.key)+'">'+esc(m.nama)+' · '+esc(jenisModel(m))+'</option>'}).join('');
sel.value=kini}
async function muatGudangPribadi(){gpIsiModel();
var q=el('pmGpCari').value.trim(),jenis=el('pmGpFilterJenis').value;
var fav=el('pmGpHanyaFavorit').checked?'1':'0';
el('pmGpJumlah').textContent='Memuat gudang prompt kamu…';
try{var r=await fetch('/api/web/prompt-pribadi?q='+encodeURIComponent(q)+'&jenis='+encodeURIComponent(jenis==='semua'?'':jenis)+'&favorit='+fav,{cache:'no-store',credentials:'same-origin'});
var d=await r.json().catch(function(){return{}});
if(!r.ok)throw new Error(d.error||'Gagal memuat gudang prompt.');
gpDaftar=d.prompt||[];gpTotal=d.total||0;renderGp();
}catch(e){el('pmGpJumlah').textContent=e.message||'Gagal memuat gudang prompt.'}}
function renderGp(){var box=el('pmGpList');if(!box)return;
var daftar=gpDaftar.slice(),urut=el('pmGpUrut').value;
if(urut==='baru')daftar.sort(function(a,b){return (b.updated||0)-(a.updated||0)});
else if(urut==='judul')daftar.sort(function(a,b){return String(a.judul).localeCompare(String(b.judul))});
el('pmGpJumlah').textContent=daftar.length?('Menampilkan '+daftar.length+' dari '+gpTotal+' prompt pribadi kamu.'):(gpTotal?'Tidak ada prompt yang cocok dengan pencarian/filter.':'Gudang masih kosong. Simpan prompt pertamamu dari form di atas atau tombol Simpan di Prompt Tool.');
box.innerHTML=daftar.map(function(x){var m=x.model_key?ptModel(x.model_key):null;
return '<div class="pm-pt-simpan-kartu"><b>'+(x.favorit?'<span style="color:#c9a45c">★</span> ':'')+esc(x.judul)+'</b> <span class="pm-gudang-meta">'+esc(labelJenisKarya(x.jenis))+(m?' · '+esc(m.nama):'')+(x.rasio?' · '+esc(x.rasio):'')+' · '+new Date((x.updated||0)*1000).toLocaleString('id-ID')+'</span><p>'+esc(x.isi)+'</p><div class="pm-row" style="margin:0"><button type="button" class="pm-btn" data-gp-pakai="'+esc(x.id)+'">Pakai di Studio</button><button type="button" class="pm-btn2" data-gp-favorit="'+esc(x.id)+'">'+(x.favorit?'★ Favorit':'☆ Favorit')+'</button><button type="button" class="pm-btn2" data-gp-salin="'+esc(x.id)+'">Salin</button><button type="button" class="pm-btn2" data-gp-edit="'+esc(x.id)+'">Edit</button><button type="button" class="pm-btn2" data-gp-hapus="'+esc(x.id)+'">Hapus</button></div></div>'}).join('');
function cari(id){return gpDaftar.filter(function(x){return x.id===id})[0]||null}
box.querySelectorAll('[data-gp-pakai]').forEach(function(b){b.onclick=function(){var x=cari(b.dataset.gpPakai);if(!x)return;
if(x.jenis==='gambar'||x.jenis==='video')ptSetMode(x.jenis);
if(x.model_key&&ptModel(x.model_key))ptKeStudio(x.isi,x.model_key,x.rasio);
else keStudio(x.isi,x.jenis==='gambar'?'gambar':x.jenis==='musik'?'musik':x.jenis==='motion'?'motion':'video');
if(x.rasio)ptSetSelect('pmRasio',x.rasio)}});
box.querySelectorAll('[data-gp-salin]').forEach(function(b){b.onclick=function(){var x=cari(b.dataset.gpSalin);if(x)salinTeks(x.isi,el('pmGpStatus'),'Prompt tersalin.')}});
box.querySelectorAll('[data-gp-favorit]').forEach(function(b){b.onclick=async function(){var x=cari(b.dataset.gpFavorit);if(!x)return;
try{var r=await fetch('/api/web/prompt-pribadi/favorite',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({id:x.id,favorit:!x.favorit})});
var d=await r.json().catch(function(){return{}});if(!r.ok)throw new Error(d.error||'Gagal mengubah favorit.');
muatGudangPribadi()}catch(e){el('pmGpStatus').textContent=e.message}}});
box.querySelectorAll('[data-gp-edit]').forEach(function(b){b.onclick=function(){var x=cari(b.dataset.gpEdit);if(!x)return;
gpEditId=x.id;el('pmGpJudul').value=x.judul;el('pmGpJenis').value=x.jenis;
gpIsiModel();el('pmGpModel').value=x.model_key||'';el('pmGpRasio').value=x.rasio||'';
el('pmGpIsi').value=x.isi;el('pmGpFavorit').checked=!!x.favorit;
el('pmGpFormJudul').textContent='Edit prompt';el('pmGpSimpan').textContent='Simpan perubahan';
el('pmGpStatus').textContent='Mengedit "'+x.judul+'".';
el('pmGpJudul').scrollIntoView({behavior:'smooth',block:'center'})}});
box.querySelectorAll('[data-gp-hapus]').forEach(function(b){b.onclick=async function(){var x=cari(b.dataset.gpHapus);if(!x)return;
if(!confirm('Hapus prompt "'+x.judul+'" dari Gudang Prompt Pribadi?'))return;
try{var r=await fetch('/api/web/prompt-pribadi/delete',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({id:x.id})});
var d=await r.json().catch(function(){return{}});if(!r.ok)throw new Error(d.error||'Gagal menghapus.');
if(gpEditId===x.id)gpFormBaru();
el('pmGpStatus').textContent='Prompt dihapus.';muatGudangPribadi()}catch(e){el('pmGpStatus').textContent=e.message}}})}
function gpFormBaru(){gpEditId=null;el('pmGpJudul').value='';el('pmGpIsi').value='';
el('pmGpJenis').value='gambar';el('pmGpModel').value='';el('pmGpRasio').value='';
el('pmGpFavorit').checked=false;el('pmGpFormJudul').textContent='Simpan prompt baru';
el('pmGpSimpan').textContent='Simpan ke Gudang'}
el('pmGpBaru').onclick=function(){gpFormBaru();el('pmGpStatus').textContent='Form dikosongkan.'};
el('pmGpSimpan').onclick=async function(){
var isi=el('pmGpIsi').value.trim();
if(!isi){el('pmGpStatus').textContent='Isi prompt wajib diisi.';el('pmGpIsi').focus();return}
var data={judul:el('pmGpJudul').value.trim(),isi:isi,jenis:el('pmGpJenis').value,
model_key:el('pmGpModel').value,rasio:el('pmGpRasio').value,favorit:el('pmGpFavorit').checked};
el('pmGpSimpan').disabled=true;
try{var url=gpEditId?'/api/web/prompt-pribadi/update':'/api/web/prompt-pribadi';
if(gpEditId)data.id=gpEditId;
var r=await fetch(url,{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify(data)});
var d=await r.json().catch(function(){return{}});if(!r.ok)throw new Error(d.error||'Gagal menyimpan.');
el('pmGpStatus').textContent=gpEditId?'Perubahan tersimpan di Gudang Prompt Pribadi.':'Prompt tersimpan di Gudang Prompt Pribadi.';
gpFormBaru();muatGudangPribadi()}catch(e){el('pmGpStatus').textContent=e.message}
el('pmGpSimpan').disabled=false};
el('pmGpCari').oninput=function(){clearTimeout(gpCariTimer);gpCariTimer=setTimeout(muatGudangPribadi,350)};
el('pmGpFilterJenis').onchange=muatGudangPribadi;
el('pmGpHanyaFavorit').onchange=muatGudangPribadi;
el('pmGpUrut').onchange=renderGp;
/* Katalog model Prompt Tool */
function renderPtKatalog(){var box=el('pmPtKatGrid');if(!box)return;
var q=(el('pmPtKatCari').value||'').toLowerCase().trim();
var jenis=el('pmPtKatJenis').value,tier=el('pmPtKatTier').value;
var daftar=modelsWeb.filter(function(m){
if(jenis!=='semua'&&jenisModel(m)!==jenis)return false;
if(tier!=='semua'&&(m.tier==='premium'?'premium':'standar')!==tier)return false;
return !q||(m.nama+' '+(m.deskripsi||'')).toLowerCase().indexOf(q)>=0});
el('pmPtKatJumlah').textContent=modelsWeb.length?
daftar.length+' dari '+modelsWeb.length+' model katalog PIN MEDIA.':'Katalog model belum termuat.';
box.innerHTML=daftar.map(function(m){
return '<div class="pm-pt-kat"><b>'+esc(m.nama)+'</b><span class="pm-gudang-meta">'+esc(labelJenisKarya(jenisModel(m)))+' · '+labelTier(m.tier)+(m.durasi?' · '+m.durasi+' dtk':'')+' · generate mulai '+fmt(hargaMulai(m))+' kredit</span><small>'+esc(m.deskripsi||'Model katalog PIN MEDIA.')+'</small><div class="pm-row"><button type="button" class="pm-btn" data-pt-kat-builder="'+esc(m.key)+'">Pakai di Builder</button><button type="button" class="pm-btn2" data-pt-kat-studio="'+esc(m.key)+'">Studio</button></div></div>'}).join('');
box.querySelectorAll('[data-pt-kat-builder]').forEach(function(b){b.onclick=function(){
var m=ptModel(b.dataset.ptKatBuilder);if(!m)return;
ptSetMode(jenisModel(m)==='gambar'?'gambar':'video');
ptSetSelect('pmPtModel',m.key);ptPerbaruiModel();ptTab('builder');
el('pmPtSubjek').focus()}});
box.querySelectorAll('[data-pt-kat-studio]').forEach(function(b){b.onclick=function(){
pilihModel(b.dataset.ptKatStudio,true)}})}
el('pmPtKatCari').oninput=renderPtKatalog;
el('pmPtKatJenis').onchange=renderPtKatalog;
el('pmPtKatTier').onchange=renderPtKatalog;
/* Alur Lengkap: gambar -> video -> naskah */
function ptWaktu(detik){var m=Math.floor(detik/60),d=detik%60;
return (m<10?'0':'')+m+':'+(d<10?'0':'')+d}
function buatAlurPromptTool(){var ide=el('pmPtAlurIde').value.trim()||'topik menarik untuk penonton';
var jenis=el('pmPtAlurJenis').value,durasi=+el('pmPtAlurDurasi').value||30;
var gaya=el('pmPtAlurGaya').value;
var cta=el('pmPtAlurCta').value.trim()||'Simpan video ini dan ikuti untuk lanjutannya';
var mg=ptModel(el('pmPtAlurModelGambar').value),mv=ptModel(el('pmPtAlurModelVideo').value);
var judul=[ide.charAt(0).toUpperCase()+ide.slice(1),
'Yang Jarang Dibahas: '+ide,'Tonton Sampai Habis — '+ide];
var hook=['Berhenti scroll. '+ide+' — bagian terakhir yang paling penting.',
'Kebanyakan orang salah soal ini: '+ide+'.',
'Dalam '+durasi+' detik, ini yang perlu kamu tahu tentang '+ide+'.'];
var promptGambar='Gambar 9:16, adegan pembuka tentang '+ide+', gaya '+gaya+
', subjek jelas di tengah, cahaya alami lembut, komposisi vertikal rapi, detail tinggi, tanpa teks, tanpa watermark';
var promptVideo='Video 9:16 durasi '+durasi+' detik dari gambar acuan, tentang '+ide+
', gaya '+gaya+', gerakan kamera dolly-in perlahan lalu B-roll relevan berganti tiap 2-3 detik, gerak natural dan konsisten, teks besar mudah dibaca, tanpa distorsi, tanpa watermark';
var pola={edukasi:['Fakta pembuka yang mengejutkan','Penjelasan inti dengan contoh visual','Bukti atau perbandingan singkat','Kesimpulan yang mudah diingat'],
tips:['Kesalahan yang sering terjadi','Cara benar langkah pertama','Cara benar langkah kedua','Hasil akhir dan tips bonus'],
motivasi:['Kondisi sulit di awal','Titik balik','Usaha kecil yang konsisten','Hasil dan pesan penutup'],
cerita:['Buka di tengah kejadian','Konflik memuncak','Pilihan sulit tokoh','Akhir yang membekas'],
produk:['Masalah yang dirasakan penonton','Produk muncul sebagai solusi','Demo pemakaian nyata','Hasil dan ajakan mencoba'],
sejarah:['Momen bersejarah dibuka','Latar dan tokoh utama','Peristiwa penentu','Warisan yang terasa sampai sekarang'],
horor:['Suasana sunyi yang janggal','Tanda pertama yang mengganggu','Ketegangan memuncak','Penutup menggantung yang bikin penasaran']}[jenis]||[];
var jumlahAdegan=durasi<=15?3:(durasi<=30?4:(durasi<=45?5:6));
var perAdegan=durasi/jumlahAdegan,adegan=[];
for(var i=0;i<jumlahAdegan;i++){var mulai=Math.round(i*perAdegan),selesai=Math.round((i+1)*perAdegan);
var isi=pola[i%pola.length]||('Poin '+(i+1));
adegan.push({mulai:mulai,selesai:selesai,isi:isi,
visual:'Visual '+gaya+' relevan dengan "'+isi.toLowerCase()+'" tentang '+ide+', vertikal 9:16, berganti halus',
vo:i===0?hook[0]:(i===jumlahAdegan-1?cta+'.':isi+' — sampaikan singkat, satu ide per kalimat, bahasa Indonesia natural.'),
teks:i===0?ide:(i===jumlahAdegan-1?cta:isi)})}
var naskah=adegan.map(function(a,i){
return 'Adegan '+(i+1)+' ['+ptWaktu(a.mulai)+'–'+ptWaktu(a.selesai)+'] '+a.isi+
'\\nVisual: '+a.visual+'\\nVoiceover/dialog: "'+a.vo+'"\\nTeks di layar: '+a.teks}).join('\\n\\n');
var caption=judul[0]+' — tonton sampai habis. '+cta+'.\\n'+
(kataHashtag(jenis+' '+ide)+' #kontenai #pinmedia').trim();
ptAlur={ide:ide,durasi:durasi,judul:judul,hook:hook,promptGambar:promptGambar,
promptVideo:promptVideo,naskah:naskah,caption:caption,adegan:adegan,
modelGambar:mg?mg.key:'',modelVideo:mv?mv.key:''};
el('pmPtAlurJudul').value=judul.map(function(x,i){return (i+1)+'. '+x}).join('\\n');
el('pmPtAlurHook').value=hook.map(function(x,i){return (i+1)+'. '+x}).join('\\n');
el('pmPtAlurPromptGambar').value=promptGambar;
el('pmPtAlurPromptVideo').value=promptVideo;
el('pmPtAlurNaskah').value=naskah;
el('pmPtAlurCaption').value=caption;
el('pmPtAlurBox').style.display='block';
el('pmPtAlurStatus').textContent='Paket lengkap jadi, gratis dan lokal. Generate gambar dulu, lalu pakai hasilnya sebagai acuan video; naskah siap dibaca/diisi suara.';
return ptAlur}
function ptAlurPaket(){var a=ptAlur||buatAlurPromptTool();
return 'PAKET PROMPT TOOL PIN MEDIA (gratis)\\nIde: '+a.ide+'\\nDurasi: '+a.durasi+' detik\\n\\n[Judul]\\n'+
el('pmPtAlurJudul').value+'\\n\\n[Hook]\\n'+el('pmPtAlurHook').value+
'\\n\\n[Prompt Gambar]\\n'+el('pmPtAlurPromptGambar').value+
'\\n\\n[Prompt Video]\\n'+el('pmPtAlurPromptVideo').value+
'\\n\\n[Naskah]\\n'+a.naskah+'\\n\\n[Caption]\\n'+a.caption}
el('pmPtAlurBuat').onclick=buatAlurPromptTool;
el('pmPtAlurPakaiGambar').onclick=function(){var a=ptAlur||buatAlurPromptTool();
ptSetMode('gambar');ptKeStudio(el('pmPtAlurPromptGambar').value,a.modelGambar,'9:16')};
el('pmPtAlurPakaiVideo').onclick=function(){var a=ptAlur||buatAlurPromptTool();
ptSetMode('video');ptKeStudio(el('pmPtAlurPromptVideo').value,a.modelVideo,'9:16')};
el('pmPtAlurSalin').onclick=function(){salinTeks(ptAlurPaket(),el('pmPtAlurStatus'),'Paket lengkap tersalin.')};
el('pmPtAlurSimpan').onclick=function(){var a=ptAlur||buatAlurPromptTool();
ptSimpan('Paket Alur · '+a.ide,ptAlurPaket(),'video',el('pmPtAlurStatus'))};
el('pmPtAlurUnduh').onclick=function(){ptUnduh('paket-prompt-tool-pinmedia.txt',ptAlurPaket())};
el('pmPtAlurSrt').onclick=function(){var a=ptAlur||buatAlurPromptTool();
function srtWaktu(d){return '00:'+ptWaktu(d)+',000'}
var srt=a.adegan.map(function(x,i){return (i+1)+'\\n'+srtWaktu(x.mulai)+' --> '+srtWaktu(x.selesai)+'\\n'+x.teks}).join('\\n\\n');
ptUnduh('subtitle-prompt-tool.srt',srt)};
/* Improve & Cek */
var PT_CEK=[['Subjek','subjek utama belum jelas',['subjek','pria','wanita','perempuan','laki','anak','kucing','produk','karakter','orang','barista','kota','pemandangan']],
['Aksi/gerakan','tambah aksi atau gerakan subjek',['bergerak','berjalan','berlari','menuang','tersenyum','menari','terbang','duduk','berdiri','memegang','aksi','gerakan']],
['Latar/setting','sebut lokasi atau latar',['di ','latar','kafe','jalan','kamar','hutan','pantai','kota','studio','dapur','kantor']],
['Gaya visual','tambah gaya visual',['sinematik','realistis','anime','kartun','3d','ilustrasi','dokumenter','gaya']],
['Pencahayaan','sebut pencahayaan',['cahaya','golden hour','neon','studio','mendung','pencahayaan','bayangan']],
['Kamera','sebut sudut/gerakan kamera',['kamera','close-up','wide','drone','dolly','lensa','eye-level','pov','handheld']],
['Mood/warna','tambah mood atau palet warna',['mood','hangat','dingin','palet','warna','dramatis','ceria','moody']],
['Rasio','sebut rasio hasil',['9:16','16:9','1:1','4:5','3:4','vertikal','landscape']],
['Durasi','sebut durasi (untuk video)',['detik','durasi']],
['Kualitas','tambah penanda kualitas',['detail','tajam','kualitas','profesional','4k','hd']],
['Konsistensi','tambah konsistensi subjek',['konsisten','sama persis','tanpa berubah']],
['Negative','tambah negative prompt',['negative','tanpa watermark','tanpa teks','jangan']],
['Komposisi','sebut komposisi/framing',['komposisi','framing','tengah','rule of thirds','close-up','wide']]];
function ptAnalisis(teks,mode){var t=' '+String(teks||'').toLowerCase()+' ';
var hasil=PT_CEK.map(function(c){var ada=c[2].some(function(k){return t.indexOf(k)>=0});
if(c[0]==='Durasi'&&mode==='gambar')ada=true;
return {nama:c[0],saran:c[1],ada:ada}});
var skor=Math.round(hasil.filter(function(x){return x.ada}).length/hasil.length*100);
return {hasil:hasil,skor:skor}}
function ptCekPrompt(){var mode=el('pmPtImpMode').value;
var a=ptAnalisis(el('pmPtImpInput').value,mode);
el('pmPtImpSkor').textContent='Skor '+a.skor+'/100';
el('pmPtImpSkorBar').style.width=a.skor+'%';
var kurang=a.hasil.filter(function(x){return !x.ada});
el('pmPtImpSaran').innerHTML=kurang.length?kurang.map(function(x){
return '<li><b>'+esc(x.nama)+'</b>: '+esc(x.saran)+'</li>'}).join('')
:'<li>Prompt sudah lengkap. Tinggal generate di Studio.</li>';
el('pmPtImpStatus').textContent='Cek selesai, gratis dan lokal.';
return a}
el('pmPtImpMode').onchange=function(){ptIsiModel('pmPtImpModel',el('pmPtImpMode').value)};
el('pmPtImpCek').onclick=ptCekPrompt;
el('pmPtImpLengkapi').onclick=function(){var mode=el('pmPtImpMode').value;
var dasar=el('pmPtImpInput').value.trim()||'subjek utama yang menarik';
var a=ptCekPrompt();var tambah=[];
a.hasil.forEach(function(x){if(x.ada)return;
tambah.push({'Subjek':'subjek utama jelas di tengah','Aksi/gerakan':'bergerak natural',
'Latar/setting':'di latar yang relevan dan rapi','Gaya visual':'gaya sinematik',
'Pencahayaan':'cahaya alami lembut','Kamera':'kamera eye-level, lensa 35mm',
'Mood/warna':'mood hangat, palet warna harmonis','Rasio':'rasio 9:16',
'Durasi':'durasi 10 detik','Kualitas':'detail tajam, kualitas profesional',
'Konsistensi':'subjek konsisten tanpa berubah','Negative':'tanpa watermark, tanpa teks acak',
'Komposisi':'komposisi rapi, framing seimbang'}[x.nama])});
var hasil=(mode==='video'?'Video ':'Gambar ')+dasar+
(tambah.length?', '+tambah.join(', '):'');
el('pmPtImpHasil').value=hasil;
var b=ptAnalisis(hasil,mode);
el('pmPtImpSkor').textContent='Skor '+b.skor+'/100';
el('pmPtImpSkorBar').style.width=b.skor+'%';
el('pmPtImpStatus').textContent='Prompt dilengkapi otomatis, gratis. Periksa lalu pakai di Studio.'};
el('pmPtImpSalin').onclick=function(){
if(!el('pmPtImpHasil').value)el('pmPtImpLengkapi').onclick();
salinTeks(el('pmPtImpHasil').value,el('pmPtImpStatus'),'Prompt hasil improve tersalin.')};
el('pmPtImpPakai').onclick=function(){
if(!el('pmPtImpHasil').value)el('pmPtImpLengkapi').onclick();
ptSetMode(el('pmPtImpMode').value);
ptKeStudio(el('pmPtImpHasil').value,el('pmPtImpModel').value,'9:16')};
el('pmPtImpSimpan').onclick=function(){
if(!el('pmPtImpHasil').value)el('pmPtImpLengkapi').onclick();
ptSimpan('Prompt Improve',el('pmPtImpHasil').value,el('pmPtImpMode').value,el('pmPtImpStatus'))};
/* Karakter Prompt Tool */
function buatKarakterPromptTool(){var nama=el('pmPtKarNama').value.trim()||'Karakter';
var wajah=el('pmPtKarWajah').value.trim(),rambut=el('pmPtKarRambut').value.trim();
var outfit=el('pmPtKarOutfit').value.trim(),ciri=el('pmPtKarCiri').value.trim();
var gaya=el('pmPtKarGaya').value;
var inti=[nama,wajah,rambut,outfit,ciri].filter(Boolean).join(', ');
var terkunci='Karakter terkunci: '+inti+', gaya '+gaya+
'. Wajah, rambut, outfit, dan ciri khas sama persis di semua hasil, tanpa berubah.';
var pose=['berdiri percaya diri, eye-level','duduk santai sambil tersenyum',
'close-up wajah, ekspresi penasaran','berjalan ke arah kamera',
'memegang produk dengan dua tangan','menoleh ke samping, cahaya golden hour'];
var hasil='KARTU KARAKTER — '+nama+'\\n'+terkunci+
'\\n\\n[Locked character — English]\\nLocked character: '+inti+', '+(PT_EN[gaya]||gaya)+
' style. Same face, hair, outfit, and signature details in every result, unchanged.'+
'\\n\\n[6 prompt pose gambar]\\n'+pose.map(function(p,i){
return (i+1)+'. Gambar 4:5, '+terkunci+' Pose: '+p+', cahaya alami lembut, detail tinggi.'}).join('\\n')+
'\\n\\n[2 prompt adegan video]\\n'+
'1. Video 9:16, '+terkunci+' Adegan: menyapa kamera lalu tersenyum, dolly-in perlahan, gerak natural.\\n'+
'2. Video 9:16, '+terkunci+' Adegan: berjalan di lokasi baru sambil menoleh ke kamera, handheld natural, gerak konsisten.';
ptKar={nama:nama,terkunci:terkunci,hasil:hasil};
el('pmPtKarHasil').value=hasil;
el('pmPtKarBox').style.display='block';
el('pmPtKarStatus').textContent='Kartu karakter jadi, gratis dan lokal. Tempel kalimat terkunci di setiap prompt agar konsisten.';
return ptKar}
el('pmPtKarBuat').onclick=buatKarakterPromptTool;
el('pmPtKarSalin').onclick=function(){var k=ptKar||buatKarakterPromptTool();
salinTeks(k.hasil,el('pmPtKarStatus'),'Kartu karakter tersalin.')};
el('pmPtKarSimpan').onclick=function(){var k=ptKar||buatKarakterPromptTool();
ptSimpan('Karakter · '+k.nama,k.hasil,'gambar',el('pmPtKarStatus'))};
el('pmPtKarUnduh').onclick=function(){var k=ptKar||buatKarakterPromptTool();
ptUnduh('karakter-'+k.nama.toLowerCase().replace(/[^a-z0-9]+/g,'-')+'.txt',k.hasil)};
el('pmPtKarMuat').onclick=function(){var k=ptKar||buatKarakterPromptTool();
ptSetMode('gambar');ptSetSelect('pmPtModel',el('pmPtKarModelGambar').value);
ptPerbaruiModel();el('pmPtSubjek').value=k.terkunci;ptTab('builder');buatPromptTool()};
function muatPromptTool(){ptIsiSemuaModel();muatGudang();renderPtSimpanan();
if(!modelsWeb.length){muatKatalog().then(function(){ptIsiSemuaModel()}).catch(function(){})}}
window.pmPromptTool={buat:buatPromptTool,alur:buatAlurPromptTool,
analisis:ptAnalisis,karakter:buatKarakterPromptTool};

/* ===== Studio Karakter ===== */
var karakterCache=[],karakterAktifId=null,karakterAksi='pembuat',karakterModelKey='g_nb3v17',karakterFotoKedua=null,karakterTools=null,karakterPoll=null;
function karakterAktif(){return karakterCache.filter(function(k){return k.id===karakterAktifId})[0]||null}
function modelKarakterList(){if(karakterTools&&karakterTools.model&&karakterTools.model.length)return karakterTools.model;
return modelsWeb.filter(function(m){return ['g_nb3v17','g_gpt26','g_nb21','g_sd55','g_nb3v7','g_sd50p','g_nbp'].indexOf(m.key)>=0})}
function modelKarakterAktif(){var list=modelKarakterList();return list.filter(function(m){return m.key===karakterModelKey})[0]||list[0]||null}
function aksiKarakterAktif(){var list=(karakterTools&&karakterTools.aksi)||[];return list.filter(function(a){return a.key===karakterAksi})[0]||list[0]||{key:'sheet',label:'Character Sheet',rasio:'16:9'}}
function varianKarakterAktif(){var m=modelKarakterAktif();if(!m)return null;var res=el('pmKarResolusi').value||null;
var cocok=(m.varian||[]).filter(function(v){return !res||!v.resolusi||v.resolusi===res});
cocok.sort(function(a,b){return (b.tersedia-a.tersedia)||((b.resolusi===res)-(a.resolusi===res))||a.harga-b.harga});
return cocok[0]||{harga:0,tersedia:false}}
function estimasiKarakter(){var m=modelKarakterAktif(),v=varianKarakterAktif(),a=aksiKarakterAktif();if(!m||!v)return;
var jumlah=+el('pmKarJumlah').value||1,total=v.harga*jumlah;
el('pmKarBiaya').textContent=v.tersedia?fmt(total):'—';
el('pmKarBiayaRinci').textContent=v.tersedia?(a.label+' · '+m.nama+' · '+fmt(v.harga)+' kredit/hasil × '+jumlah+' hasil'+(v.perkiraan?' · harga perkiraan, selisih akhir mengikuti pemakaian nyata':'')):(a.label+' · '+m.nama+' · varian sedang tidak tersedia, pilih model lain');
el('pmKarSaldo').textContent=fmt(saldoWeb);
var k=karakterAktif(),butuhKedua=!!a.foto_kedua,perluKarakter=a.key!=='pembuat';
el('pmKarGenerate').disabled=(perluKarakter&&!k)||!v.tersedia||(sudahMasuk&&total>saldoWeb)||(butuhKedua&&!karakterFotoKedua);
el('pmKarGenerate').textContent=(perluKarakter&&!k)?'Simpan / pilih karakter dulu':(!v.tersedia?'Model tidak tersedia':(butuhKedua&&!karakterFotoKedua?'Upload foto kedua dulu':(!sudahMasuk?'Masuk untuk Generate · '+fmt(total)+' kredit':(total>saldoWeb?'Saldo tidak cukup':'Generate '+a.label+' · '+fmt(total)+' kredit'))));}

var karPilihan={},karCustom={},karGembok={},karKategoriBuka=null;
try{var karSimpan=JSON.parse(localStorage.getItem('pm-karakter-pembuat')||'{}');
karPilihan=karSimpan.pilihan||{};karCustom=karSimpan.custom||{};karGembok=karSimpan.gembok||{}}catch(e){}
function kategoriKarakterList(){return (karakterTools&&karakterTools.kategori)||[]}
function nilaiKategori(k){if(karCustom[k.key])return karCustom[k.key];
return k.opsi.indexOf(karPilihan[k.key])>=0?karPilihan[k.key]:k.opsi[0]}
function simpanPembuatKarakter(){try{localStorage.setItem('pm-karakter-pembuat',
JSON.stringify({pilihan:karPilihan,custom:karCustom,gembok:karGembok}))}catch(e){}}
var IKON_GEMBOK='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>';
var IKON_BUKA='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 7.8-1.3"/></svg>';
function renderKategoriKarakter(){var list=kategoriKarakterList();
if(!list.length){el('pmKarKategori').innerHTML='<p class="pm-sub">Kategori dimuat dari katalog…</p>';return}
el('pmKarKategori').innerHTML=list.map(function(k){var kunci=!!karGembok[k.key];
return '<div class="pm-kar-kat'+(kunci?' terkunci':'')+'" data-kar-kat="'+esc(k.key)+'" role="button" tabindex="0" aria-label="Pilih '+esc(k.label)+'"><small>'+esc(k.label)+(karCustom[k.key]?' · custom':'')+'</small><b>'+esc(nilaiKategori(k))+'</b>'
+'<button type="button" class="pm-kar-gembok'+(kunci?' aktif':'')+'" data-kar-gembok="'+esc(k.key)+'" aria-label="'+(kunci?'Buka gembok ':'Gembok ')+esc(k.label)+'" title="Gembok anti-acak">'+(kunci?IKON_GEMBOK:IKON_BUKA)+'</button></div>'}).join('');
el('pmKarKategori').querySelectorAll('[data-kar-kat]').forEach(function(c){
c.onclick=function(e){if(e.target.closest('[data-kar-gembok]'))return;bukaPopupKategori(c.dataset.karKat)};
c.onkeydown=function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();bukaPopupKategori(c.dataset.karKat)}}});
el('pmKarKategori').querySelectorAll('[data-kar-gembok]').forEach(function(b){
b.onclick=function(e){e.stopPropagation();var k=b.dataset.karGembok;
if(karGembok[k])delete karGembok[k];else karGembok[k]=true;
simpanPembuatKarakter();renderKategoriKarakter()}});
el('pmKarRingkasan').innerHTML=list.map(function(k){
return '<span><b>'+esc(k.label)+':</b> '+esc(nilaiKategori(k))+(karGembok[k.key]?' 🔒':'')+'</span>'}).join('');
var n=list.filter(function(k){return karGembok[k.key]}).length;
el('pmKarGembokInfo').textContent=n?n+' kategori terkunci, tidak ikut acak':'Mode gembok: bebas acak (0 terkunci)';
el('pmKarRasioCepat').querySelectorAll('[data-kar-rasio]').forEach(function(b){
b.className=b.dataset.karRasio===el('pmKarRasio').value?'aktif':''});
document.querySelectorAll('[data-kar-tool]').forEach(function(b){
b.className=b.dataset.karTool===karakterAksi?'aktif':''});}
function bukaPopupKategori(key){var k=kategoriKarakterList().filter(function(x){return x.key===key})[0];
if(!k)return;karKategoriBuka=key;
el('pmKarPopupJudul').textContent=k.label;
el('pmKarPopupSub').textContent=karGembok[key]?'Kategori ini terkunci gembok anti-acak.':'Pilih satu, atau tulis custom di bawah.';
el('pmKarPopupCustom').value=karCustom[key]||'';
el('pmKarPopupGembok').textContent=karGembok[key]?'Buka Gembok':'Gembok Anti-Acak';
el('pmKarPopupOpsi').innerHTML=k.opsi.map(function(o){
return '<button type="button" data-kar-opsi="'+esc(o)+'" class="'+(!karCustom[key]&&nilaiKategori(k)===o?'pilih':'')+'"><span>'+esc(o)+'</span><span class="pm-row-cek">✓</span></button>'}).join('');
el('pmKarPopupOpsi').querySelectorAll('[data-kar-opsi]').forEach(function(b){
b.onclick=function(){karPilihan[key]=b.dataset.karOpsi;delete karCustom[key];
simpanPembuatKarakter();renderKategoriKarakter();tutupPopupKategori()}});
el('pmKarPopup').classList.add('buka');}
function tutupPopupKategori(){el('pmKarPopup').classList.remove('buka');karKategoriBuka=null}
el('pmKarPopupTutup').onclick=tutupPopupKategori;
el('pmKarPopup').addEventListener('click',function(e){if(e.target===el('pmKarPopup'))tutupPopupKategori()});
document.addEventListener('keydown',function(e){if(e.key==='Escape')tutupPopupKategori()});
el('pmKarPopupPakai').onclick=function(){if(!karKategoriBuka)return;
var v=el('pmKarPopupCustom').value.trim().slice(0,120);
if(v)karCustom[karKategoriBuka]=v;else delete karCustom[karKategoriBuka];
simpanPembuatKarakter();renderKategoriKarakter();tutupPopupKategori()};
el('pmKarPopupReset').onclick=function(){if(!karKategoriBuka)return;
delete karPilihan[karKategoriBuka];delete karCustom[karKategoriBuka];
simpanPembuatKarakter();renderKategoriKarakter();bukaPopupKategori(karKategoriBuka)};
el('pmKarPopupGembok').onclick=function(){if(!karKategoriBuka)return;
if(karGembok[karKategoriBuka])delete karGembok[karKategoriBuka];else karGembok[karKategoriBuka]=true;
simpanPembuatKarakter();renderKategoriKarakter();bukaPopupKategori(karKategoriBuka)};
el('pmKarRemix').onclick=function(){kategoriKarakterList().forEach(function(k){
if(karGembok[k.key])return;delete karCustom[k.key];
karPilihan[k.key]=k.opsi[Math.floor(Math.random()*k.opsi.length)]});
simpanPembuatKarakter();renderKategoriKarakter();
el('pmKarStatus').textContent='Auto-Remix selesai. Kategori bergembok tidak berubah.'};
el('pmKarReset').onclick=function(){karPilihan={};karCustom={};karGembok={};
el('pmKarRasio').value='3:4';simpanPembuatKarakter();renderKategoriKarakter();estimasiKarakter();
el('pmKarStatus').textContent='Setelan Pembuat Karakter direset.'};
el('pmKarRasioCepat').querySelectorAll('[data-kar-rasio]').forEach(function(b){
b.onclick=function(){el('pmKarRasio').value=b.dataset.karRasio;renderKategoriKarakter();estimasiKarakter()}});
var karLipatOtomatis=false;
function aturTampilanKarakter(){var pembuat=karakterAksi==='pembuat';
if(pembuat)karLipatOtomatis=false;
else if(!karLipatOtomatis){el('pmKarSayaDetails').open=true;el('pmKarLanjutanDetails').open=true;karLipatOtomatis=true}
el('pmKarPembuat').style.display=pembuat?'':'none';
el('pmKarDetailIsi').style.display=pembuat?'none':'';
el('pmKarPakaiRow').style.display=pembuat?'none':''}
document.querySelectorAll('[data-kar-tool]').forEach(function(b){
b.onclick=function(){karakterAksi=b.dataset.karTool;var a=aksiKarakterAktif();
if(a.rasio)el('pmKarRasio').value=a.rasio;
if(karakterAksi!=='pembuat'){el('pmKarSayaDetails').open=true;el('pmKarLanjutanDetails').open=true}
renderKarakterTools()}});
function ringkasanPembuatTeks(){return kategoriKarakterList().map(function(k){
return k.label+': '+nilaiKategori(k)}).join('; ')}
function renderKarakterTools(){var aksi=(karakterTools&&karakterTools.aksi)||[];
el('pmKarAksi').innerHTML=aksi.map(function(a){return '<button type="button" data-kar-aksi="'+esc(a.key)+'" class="'+(a.key===karakterAksi?'aktif':'')+'"><b>'+esc(a.label)+'</b><small>'+esc(a.deskripsi)+'<br>mulai '+fmt(a.harga_mulai)+' kredit/hasil</small></button>'}).join('');
el('pmKarAksi').querySelectorAll('[data-kar-aksi]').forEach(function(b){b.onclick=function(){karakterAksi=b.dataset.karAksi;var a=aksiKarakterAktif();if(a.rasio)el('pmKarRasio').value=a.rasio;renderKarakterTools()}});
var list=modelKarakterList();if(list.length&&!list.some(function(m){return m.key===karakterModelKey}))karakterModelKey=list[0].key;
el('pmKarModel').innerHTML=list.map(function(m){return '<button type="button" data-kar-model="'+esc(m.key)+'" class="'+(m.key===karakterModelKey?'aktif':'')+'">'+ikonModel(m.nama)+'<b>'+esc(m.nama)+'</b><br><small>'+esc(labelTier(m.tier))+' · mulai '+fmt(m.harga)+' kredit</small></button>'}).join('');
el('pmKarModel').querySelectorAll('[data-kar-model]').forEach(function(b){b.onclick=function(){karakterModelKey=b.dataset.karModel;renderKarakterTools()}});
var m=modelKarakterAktif(),res=m?[...new Set((m.varian||[]).map(function(v){return v.resolusi}).filter(Boolean))]:[];
var resKini=el('pmKarResolusi').value;
el('pmKarResolusi').innerHTML=res.length?res.map(function(x){return '<option value="'+esc(x)+'"'+(x===resKini?' selected':'')+'>'+esc(String(x).toUpperCase())+'</option>'}).join(''):'<option value="">Standar model</option>';
el('pmKarResolusi').disabled=!res.length;
var a=aksiKarakterAktif();el('pmKarDropKedua').style.display=a.foto_kedua?'block':'none';
el('pmKarLabelKedua').textContent=a.label_foto_kedua||'Foto kedua';
el('pmKarAturanKedua').textContent='Wajib untuk '+a.label+': JPG/PNG/WEBP maks 20 MB.';
renderKategoriKarakter();aturTampilanKarakter();estimasiKarakter();}
function renderKarakterList(){el('pmKarList').innerHTML=karakterCache.length?karakterCache.map(function(k){
var visual=k.cover_url?'<img src="'+esc(k.cover_url)+'" alt="'+esc(k.nama)+'" loading="lazy">':'<span class="pm-kar-awal">'+esc((k.nama||'K').charAt(0).toUpperCase())+'</span>';
return '<button type="button" class="pm-kar-card'+(k.id===karakterAktifId?' aktif':'')+'" data-kar-pilih="'+esc(k.id)+'">'+visual+'<div><b>'+esc(k.nama)+'</b><br><small>'+esc(k.peran||k.ciri||'Karakter tersimpan')+'<br>'+fmt(k.jumlah_aset||0)+' hasil · '+(k.punya_foto?'berfoto acuan':'prompt identitas')+'</small></div></button>'}).join('')
:'<p class="pm-sub">Belum ada karakter. Upload foto atau isi identitas lalu Simpan Karakter.</p>';
el('pmKarList').querySelectorAll('[data-kar-pilih]').forEach(function(b){b.onclick=function(){pilihKarakter(b.dataset.karPilih,true)}});}
function renderKarakterDetail(){var k=karakterAktif();
if(!k){el('pmKarDetailIsi').innerHTML='<p class="pm-sub">Pilih karakter di Karakter Saya dulu untuk sheet, variasi, dan swap.</p>';
el('pmKarHasil').innerHTML='<p class="pm-sub">Belum ada hasil karakter.</p>';estimasiKarakter();return}
var visual=k.cover_url?'<img src="'+esc(k.cover_url)+'" alt="'+esc(k.nama)+'">':'<span class="pm-kar-detail-awal">'+esc((k.nama||'K').charAt(0).toUpperCase())+'</span>';
el('pmKarDetailIsi').innerHTML='<div class="pm-kar-detail-head">'+visual+'<div><b style="font-size:1.15rem">'+esc(k.nama)+'</b><p class="pm-sub" style="margin:4px 0">'+esc(k.peran||'')+'</p><small style="color:#a89e8a">'+esc(k.ciri||k.prompt||'')+'</small><div class="pm-row" style="margin:10px 0 0"><button type="button" class="pm-btn2" id="pmKarHapus">Hapus karakter</button></div></div></div>';
el('pmKarHapus').onclick=async function(){if(!confirm('Hapus karakter '+k.nama+'? Hasil generate di Riwayat/Aset tidak dihapus.'))return;
var r=await apiPost('/api/web/characters/delete',{character_id:k.id});if(!r.ok){el('pmKarStatus').textContent=r.data.error||'Hapus gagal.';return}
karakterAktifId=null;el('pmKarStatus').textContent='Karakter dihapus. Hasil lama tetap ada di Aset Saya.';muatKarakter()};
var aset=k.aset||[];
el('pmKarHasil').innerHTML=aset.length?aset.map(function(x){
var visual=x.url?'<img src="'+esc(x.url)+'" alt="'+esc(x.label)+'" loading="lazy">':'<span class="pm-kar-awal" style="aspect-ratio:4/5">'+esc(labelStatusOrder(x.status))+'</span>';
return '<article>'+visual+'<div class="isi"><b>'+esc(x.label)+'</b><br><small>'+esc(labelStatusOrder(x.status))+' · '+fmt(x.harga||0)+' kredit</small><div class="pm-row">'
+(x.url?'<a class="pm-btn2" href="'+esc(x.url)+'" target="_blank" rel="noopener" style="text-decoration:none">Buka</a><a class="pm-btn2" href="'+esc(x.url)+'" download target="_blank" rel="noopener" style="text-decoration:none">Unduh</a><button type="button" class="pm-btn2" data-kar-cover="'+esc(x.order_id)+'">Jadikan cover</button><button type="button" class="pm-btn2" data-kar-posting="'+esc(x.order_id)+'">Posting</button>':'')
+'</div></div></article>'}).join(''):'<p class="pm-sub">Belum ada hasil. Buat Character Sheet dulu agar identitas makin konsisten.</p>';
el('pmKarHasil').querySelectorAll('[data-kar-cover]').forEach(function(b){b.onclick=async function(){
var r=await apiPost('/api/web/characters/cover',{character_id:k.id,order_id:b.dataset.karCover});
el('pmKarGenStatus').textContent=r.ok?'Cover karakter diperbarui. Referensi berikutnya memakai hasil ini.':(r.data.error||'Cover gagal diganti.');
if(r.ok)muatKarakter()}});
el('pmKarHasil').querySelectorAll('[data-kar-posting]').forEach(function(b){b.onclick=function(){buka('posting')}});
estimasiKarakter();}
function isiFormKarakter(k){el('pmKarNama').value=k?k.nama||'':'';el('pmKarPeran').value=k?k.peran||'':'';
el('pmKarCiri').value=k?k.ciri||'':'';el('pmKarGaya').value=k?k.gaya||'':'';
el('pmKarOutfitAwal').value=k?k.outfit||'':'';el('pmKarSuasana').value=k?k.latar||'':'';
el('pmKarPrompt').value=k?k.prompt||'':'';
el('pmKarFotoList').innerHTML=k&&k.reference_url?'<div class="pm-upload-item"><img src="'+esc(k.reference_url)+'" alt=""><span><b>Foto acuan tersimpan</b><br><small style="color:#a89e8a">Upload foto baru untuk mengganti</small></span></div>':'';}
function pilihKarakter(id,isiForm){karakterAktifId=id;var k=karakterAktif();if(isiForm)isiFormKarakter(k);
renderKarakterList();renderKarakterDetail();renderKarakterTools();}
async function muatKarakter(){if(!sudahMasuk){karakterCache=[];el('pmKarList').innerHTML='<p class="pm-sub">Mode Guest: lihat alat Studio Karakter dulu. Masuk untuk menyimpan karakter dan generate.</p>';renderKarakterDetail();renderKarakterTools();return}try{var r=await fetch('/api/web/characters',{cache:'no-store',credentials:'same-origin'});
if(!r.ok){el('pmKarList').innerHTML='<p class="pm-sub">Masuk dulu untuk memakai Studio Karakter.</p>';return}
var d=await r.json();karakterCache=d.karakter||[];karakterTools=d.katalog||karakterTools;
if(d.saldo!==undefined)saldoWeb=d.saldo;
if(!karakterCache.some(function(k){return k.id===karakterAktifId}))karakterAktifId=karakterCache.length?karakterCache[0].id:null;
var k=karakterAktif();if(k)isiFormKarakter(k);
renderKarakterList();renderKarakterDetail();renderKarakterTools();
var jalan=karakterCache.some(function(k){return (k.aset||[]).some(function(x){return x.status==='dibuat'||x.status==='processing'})});
if(jalan&&!karakterPoll){var cek=0;karakterPoll=setInterval(function(){cek++;muatKarakter();
if(cek>=60){clearInterval(karakterPoll);karakterPoll=null}},10000)}
if(!jalan&&karakterPoll){clearInterval(karakterPoll);karakterPoll=null}
}catch(e){el('pmKarList').innerHTML='<p class="pm-sub">Karakter gagal dimuat.</p>'}}
function dataFormKarakter(){return {nama:el('pmKarNama').value,peran:el('pmKarPeran').value,
ciri:el('pmKarCiri').value,gaya:el('pmKarGaya').value,outfit:el('pmKarOutfitAwal').value,
latar:el('pmKarSuasana').value,prompt:el('pmKarPrompt').value}}
el('pmKarSimpan').onclick=async function(){if(wajibMasuk('menyimpan karakter'))return;var data=dataFormKarakter();if(!data.prompt.trim()&&kategoriKarakterList().length)data.prompt=ringkasanPembuatTeks();
if(data.nama.trim().length<2){el('pmKarStatus').textContent='Isi nama karakter dulu.';el('pmKarNama').focus();return}
el('pmKarStatus').textContent='Menyimpan karakter…';
var r=karakterAktifId?await apiPost('/api/web/characters/update',Object.assign({character_id:karakterAktifId},data))
:await apiPost('/api/web/characters',data);
if(!r.ok){el('pmKarStatus').textContent=r.data.error||'Karakter gagal disimpan.';return}
karakterAktifId=r.data.karakter.id;el('pmKarStatus').textContent='Karakter tersimpan. Sekarang buat Character Sheet atau variasi di panel kanan.';
await muatKarakter();pilihKarakter(karakterAktifId,true);};
el('pmKarBaru').onclick=function(){karakterAktifId=null;isiFormKarakter(null);karakterFotoKedua=null;
el('pmKarFotoKeduaList').innerHTML='';el('pmKarStatus').textContent='Isi identitas lalu upload foto atau Simpan Karakter.';
renderKarakterList();renderKarakterDetail();renderKarakterTools();el('pmKarNama').focus();};
async function uploadFotoKarakter(file){if(!file||wajibMasuk('upload foto karakter'))return;
if(file.size>20*1024*1024){el('pmKarStatus').textContent='Foto karakter maksimal 20 MB.';return}
var data=dataFormKarakter();if(data.nama.trim().length<2)data.nama=file.name.replace(/\\.[^.]+$/,'').slice(0,80)||'Karakter Baru';
el('pmKarStatus').textContent='Mengunggah dan menyimpan foto karakter…';
var headers={'X-Pinmedia-Web':'1','X-File-Name':encodeURIComponent(file.name),'Content-Type':file.type||'application/octet-stream'};
Object.keys(data).forEach(function(k){headers['X-Character-'+k.charAt(0).toUpperCase()+k.slice(1)]=encodeURIComponent(data[k]||'')});
var url='/api/web/characters/upload';
if(karakterAktifId){url='/api/web/characters/photo';headers['X-Character-Id']=karakterAktifId}
var r=await fetch(url,{method:'POST',headers:headers,credentials:'same-origin',body:file});
var d={};try{d=await r.json()}catch(e){}
if(!r.ok){el('pmKarStatus').textContent=d.error||'Upload foto karakter gagal.';return}
karakterAktifId=d.karakter.id;el('pmKarStatus').textContent='Foto karakter tersimpan di PIN MEDIA. Buat Character Sheet untuk mengunci identitas.';
await muatKarakter();pilihKarakter(karakterAktifId,true);}
el('pmKarFile').onchange=function(){uploadFotoKarakter(this.files[0]);this.value=''};
[['pmKarDrop',function(f){uploadFotoKarakter(f[0])}]].forEach(function(x){var box=el(x[0]);
box.addEventListener('dragover',function(e){e.preventDefault();box.classList.add('dragover')});
box.addEventListener('dragleave',function(){box.classList.remove('dragover')});
box.addEventListener('drop',function(e){e.preventDefault();box.classList.remove('dragover');x[1](e.dataTransfer.files)});});
async function uploadFotoKeduaKarakter(file){if(!file||wajibMasuk('upload foto karakter'))return;
if(file.size>20*1024*1024){el('pmKarGenStatus').textContent='Foto kedua maksimal 20 MB.';return}
el('pmKarGenStatus').textContent='Mengunggah foto kedua…';
try{var r=await fetch('/api/web/upload',{method:'POST',headers:{'X-Pinmedia-Web':'1','X-File-Name':encodeURIComponent(file.name),'Content-Type':file.type||'application/octet-stream'},credentials:'same-origin',body:file});
var d=await r.json();if(!r.ok)throw new Error(d.error||'Upload gagal.');
karakterFotoKedua={id:d.id,nama:file.name,size:file.size,preview:URL.createObjectURL(file)};
el('pmKarFotoKeduaList').innerHTML='<div class="pm-upload-item"><img src="'+esc(karakterFotoKedua.preview)+'" alt=""><span><b>'+esc(file.name)+'</b><br><small style="color:#a89e8a">Siap dipakai swap</small></span><button type="button" id="pmKarHapusKedua">Hapus</button></div>';
el('pmKarHapusKedua').onclick=function(){karakterFotoKedua=null;el('pmKarFotoKeduaList').innerHTML='';estimasiKarakter()};
el('pmKarGenStatus').textContent='Foto kedua siap.';estimasiKarakter();
}catch(e){el('pmKarGenStatus').textContent=e.message||'Upload foto kedua gagal.'}}
el('pmKarFileKedua').onchange=function(){uploadFotoKeduaKarakter(this.files[0]);this.value=''};
var boxKedua=el('pmKarDropKedua');
boxKedua.addEventListener('dragover',function(e){e.preventDefault();boxKedua.classList.add('dragover')});
boxKedua.addEventListener('dragleave',function(){boxKedua.classList.remove('dragover')});
boxKedua.addEventListener('drop',function(e){e.preventDefault();boxKedua.classList.remove('dragover');uploadFotoKeduaKarakter(e.dataTransfer.files[0])});
['pmKarRasio','pmKarResolusi','pmKarJumlah'].forEach(function(id){el(id).onchange=estimasiKarakter});
el('pmKarGenerate').onclick=async function(){if(wajibMasuk('generate karakter'))return;var k=karakterAktif();if(!k&&karakterAksi!=='pembuat')return;
el('pmKarGenerate').disabled=true;el('pmKarGenStatus').textContent='Memulai '+aksiKarakterAktif().label+'…';tampilProsesRender('pmKarProses',{},'Studio Karakter');
var body={character_id:k?k.id:null,aksi:karakterAksi,model:karakterModelKey,pilihan:karPilihan,custom:karCustom,terkunci:Object.keys(karGembok).filter(function(x){return karGembok[x]}),
aspect_ratio:el('pmKarRasio').value,resolution:el('pmKarResolusi').value||null,
count:+el('pmKarJumlah').value||1,pose:el('pmKarPose').value,ekspresi:el('pmKarEkspresi').value,
outfit:el('pmKarOutfit').value,latar:el('pmKarLatar').value,prompt:el('pmKarTambahan').value,
images:karakterFotoKedua?[karakterFotoKedua.id]:[],
idempotency_key:Date.now()+'-'+Math.random().toString(36).slice(2)};
var r=await apiPost('/api/web/characters/generate',body);
if(!r.ok){sembunyiProsesRender('pmKarProses');el('pmKarGenStatus').textContent=r.data.error||'Generate karakter gagal.';estimasiKarakter();muat();return}
if(r.data.saldo!==undefined)saldoWeb=r.data.saldo;
el('pmKarGenStatus').textContent='Render berjalan. Hasil tampil di Hasil karakter, Riwayat, dan Aset Saya.';tampilProsesRender('pmKarProses',r.data,'Studio Karakter');karakterPollProses(r.data);
await muatKarakter();muat();};
var karPollTimer=null;
function karakterPollProses(d){
var ids=(d&&(d.order_ids||(d.order_id?[d.order_id]:[])))||[];
if(!ids.length||karPollTimer)return;
var sisa={};ids.forEach(function(id){sisa[id]=1});
karPollTimer=setInterval(async function(){
for(var oid in sisa){try{var o=await (await fetch('/api/web/order?id='+encodeURIComponent(oid),{cache:'no-store',credentials:'same-origin'})).json();
if(o.status==='succeeded'||o.status==='failed'){delete sisa[oid];if(o.status==='failed')el('pmKarGenStatus').textContent='Render karakter gagal, kredit dikembalikan.'}
else tampilProsesRender('pmKarProses',o,'Studio Karakter');}catch(e){}}
if(!Object.keys(sisa).length){clearInterval(karPollTimer);karPollTimer=null;sembunyiProsesRender('pmKarProses');muatKarakter();muat()}
},10000)}
async function pakaiKarakter(tujuan){var k=karakterAktif();
if(!k){el('pmKarGenStatus').textContent='Simpan / pilih karakter dulu.';return}
el('pmKarGenStatus').textContent='Menyiapkan karakter untuk Studio…';
var r=await apiPost('/api/web/characters/use',{character_id:k.id,tujuan:tujuan});
if(!r.ok){el('pmKarGenStatus').textContent=r.data.error||'Karakter gagal disiapkan.';return}
mediaFoto=r.data.media?[r.data.media]:[];mediaVideo=null;mediaAudio=null;renderMedia();
el('pmPrompt').value=r.data.prompt||'';el('pmPrompt').oninput();
pilihModel(r.data.model,true);
if(r.data.mode){modePilih=r.data.mode;renderMode();perbaruiOpsi()}
renderMedia();
el('pmStatus').textContent='Karakter '+k.nama+' siap di Studio. '+(tujuan==='motion'?'Upload video gerakan untuk Motion Control.':'Atur adegan lalu Generate.');
el('pmPrompt').focus();}
el('pmKarPakaiGambar').onclick=function(){pakaiKarakter('gambar')};
el('pmKarPakaiVideo').onclick=function(){pakaiKarakter('video')};
el('pmKarPakaiMotion').onclick=function(){pakaiKarakter('motion')};

/* ===== Composer lokal: Faceless, Prompt AI, Remake (gratis, guest boleh) ===== */
function kataHashtag(teks){return String(teks||'').toLowerCase().replace(/[^a-z0-9\\s]/g,' ').split(/\\s+/).filter(function(w){return w.length>2}).slice(0,4).map(function(w){return '#'+w}).join(' ')}
function susunFaceless(o){o=o||{};var niche=o.niche||'edukasi',topik=String(o.topik||'').trim()||'fakta menarik yang jarang diketahui',rasio=o.rasio||'9:16',durasi=o.durasi||'30',gaya=o.gaya||'B-roll sinematik',cta=String(o.cta||'').trim()||'Simpan video ini dan ikuti untuk lanjutannya';
var hookTeks={pertanyaan:'Buka dengan pertanyaan yang memancing penasaran di 2 detik pertama',angka:'Buka dengan angka atau fakta mengejutkan di 2 detik pertama',mitos:'Buka dengan mitos populer lalu bantah di 2 detik pertama',kesalahan:'Buka dengan kesalahan umum penonton di 2 detik pertama',cerita:'Buka langsung di tengah cerita, tanpa intro panjang'}[o.hook]||'Buka dengan hook kuat di 2 detik pertama';
var prompt='Video faceless '+rasio+' durasi \u00b1'+durasi+' detik, niche '+niche+', topik: '+topik+'. Tanpa wajah dan tanpa presenter: visual '+gaya+', B-roll relevan berganti tiap 2-3 detik, teks besar mudah dibaca, subtitle kata demi kata. '+hookTeks+', lalu sampaikan poin utama satu per satu dengan contoh visual konkret, ritme cepat tapi jelas, transisi halus, pencahayaan bersih, detail tajam. Tutup dengan ajakan: "'+cta+'". Narasi bahasa Indonesia natural bila model mendukung audio.';
var caption=topik.charAt(0).toUpperCase()+topik.slice(1)+' \u2014 tonton sampai habis, bagian terakhir yang paling penting. '+cta+'.';
var hashtag=(kataHashtag(niche+' '+topik)+' #faceless #kontenai #pinmedia').trim();
return {prompt:prompt,caption:caption,hashtag:hashtag,tema:topik}}
function susunPrompt(o){o=o||{};var jenis=o.jenis||'video',rasio=o.rasio||'9:16',subjek=String(o.subjek||'').trim()||'pemandangan indah saat senja',gaya=o.gaya||'sinematik',suasana=String(o.suasana||'').trim(),neg=String(o.negative||'').trim();
var inti=subjek+', gaya '+gaya+(suasana?', '+suasana:'');
var prompt,negBawaan;
if(jenis==='gambar'){prompt='Gambar '+rasio+', '+inti+', komposisi rapi, pencahayaan terarah, detail tinggi, kualitas profesional';negBawaan='buram, distorsi, teks acak, watermark, kualitas rendah'}
else if(jenis==='motion'){prompt='Motion grafis '+rasio+', '+inti+', elemen grafis bergerak halus, teks animasi bersih dan mudah dibaca, transisi mengikuti ritme, latar kontras rapi';negBawaan='teks tidak terbaca, gerakan patah, elemen bertabrakan, watermark'}
else if(jenis==='musik'){prompt='Musik gaya '+gaya+', tema: '+subjek+(suasana?', suasana '+suasana:'')+', struktur intro-verse-chorus yang jelas, hook mudah diingat, produksi bersih, vokal bahasa Indonesia natural bila ada lirik';negBawaan='noise, vokal fals, distorsi, lirik tidak jelas'}
else{prompt='Video '+rasio+', '+inti+', gerakan kamera halus, pencahayaan sinematik, gerak natural, detail tajam, tanpa distorsi';negBawaan='buram, wajah berubah, tangan cacat, teks acak, watermark'}
return {prompt:prompt,negative:neg||negBawaan,jenis:jenis,rasio:rasio}}
function susunRemake(o){o=o||{};var rasio=o.rasio||'9:16',durasi=o.durasi||'10',acuan=String(o.acuan||'').trim()||'video acuan yang diupload',target=String(o.target||'').trim(),neg=String(o.negative||'').trim();
var instruksi={karakter:'ganti karakter utama menjadi '+(target||'karakter baru dari foto referensi')+', pertahankan gerakan, timing, dan komposisi video acuan',
gaya:'ubah gaya visual menjadi '+(target||'gaya sinematik baru')+', pertahankan subjek, gerakan, dan alur video acuan',
latar:'ganti latar menjadi '+(target||'latar baru yang bersih dan elegan')+', pertahankan subjek dan gerakannya, pencahayaan menyatu natural dengan latar baru',
gerakan:'pertahankan gerakan dan timing persis seperti video acuan, terapkan pada '+(target||'karakter pada foto referensi')}[o.jenis]||'buat ulang video acuan dengan perubahan yang diminta';
var prompt='Remake video '+rasio+' durasi \u00b1'+durasi+' detik. Acuan: '+acuan+'. Instruksi remake: '+instruksi+'. Gerak natural dan konsisten, wajah serta tangan stabil, detail tajam, tanpa watermark.';
return {prompt:prompt,negative:neg||'wajah berubah, gerakan patah, distorsi tubuh, teks acak, watermark',rasio:rasio}}
window.pmComposer={faceless:susunFaceless,prompt:susunPrompt,remake:susunRemake};
function keStudioRasio(prompt,jenis,rasio){keStudio(prompt,jenis);
if(rasio){var s=el('pmRasio');for(var i=0;i<s.options.length;i++){if(s.options[i].value===rasio){s.value=rasio;if(s.onchange)s.onchange();break}}}}
function gabungNegative(prompt,negative){return prompt+(negative?'\\nNegative prompt: '+negative:'')}
var prHasil=null,rmHasil=null;
function buatPrompt(){prHasil=susunPrompt({jenis:el('pmPrJenis').value,rasio:el('pmPrRasio').value,subjek:el('pmPrSubjek').value,gaya:el('pmPrGaya').value,suasana:el('pmPrSuasana').value,negative:el('pmPrNegative').value});
el('pmPrHasil').value=prHasil.prompt;el('pmPrHasilNegative').value=prHasil.negative;
el('pmPrHasilBox').style.display='block';el('pmPrStatus').textContent='Prompt disusun lokal & gratis. Pakai di Studio untuk generate (wajib masuk), atau salin untuk dipakai di mana saja.';return prHasil}
el('pmPrBuat').onclick=buatPrompt;
el('pmPrPakai').onclick=function(){var h=prHasil||buatPrompt();keStudioRasio(gabungNegative(el('pmPrHasil').value,el('pmPrHasilNegative').value),el('pmPrJenis').value,el('pmPrJenis').value==='musik'?'':el('pmPrRasio').value)};
el('pmPrSalin').onclick=function(){if(!prHasil)buatPrompt();salinTeks(gabungNegative(el('pmPrHasil').value,el('pmPrHasilNegative').value),el('pmPrStatus'),'Prompt tersalin.')};
function rmModes(m){return (m&&m.modes||[]).filter(function(x){return x.video&&x.video.required})}
function rmModel(){return modelsWeb.filter(function(m){return m.key===el('pmRmModel').value})[0]||null}
function rmMode(){var m=rmModel();return rmModes(m).filter(function(x){return x.mode===el('pmRmMode').value})[0]||rmModes(m)[0]||null}
function rmHargaMulai(m){var modes=rmModes(m).map(function(x){return x.mode});var v=(m.varian||[]).filter(function(x){return x.tersedia&&(x.modes||[x.mode]).some(function(z){return modes.indexOf(z)>=0})}).map(function(x){return x.harga});if(!v.length)v=(m.varian||[]).filter(function(x){return x.tersedia}).map(function(x){return x.harga});return v.length?Math.min.apply(null,v):null}
function rmModelLayak(){return modelsWeb.filter(function(m){return m.jenis==='video'&&!m.per_detik&&rmModes(m).length&&rmHargaMulai(m)!=null}).sort(function(a,b){return ((a.tier==='premium')-(b.tier==='premium'))||rmHargaMulai(a)-rmHargaMulai(b)})}
function rmVarian(){var m=rmModel(),mode=rmMode();if(!m||!mode)return null;var dur=el('pmRmDurasi').value?+el('pmRmDurasi').value:null,res=el('pmRmResolusi').value||null;
var cocok=(m.varian||[]).filter(function(v){return (v.modes||[v.mode]).indexOf(mode.mode)>=0&&(!dur||!v.durasi||v.durasi===dur)&&(!res||!v.resolusi||v.resolusi===res)});
if(!cocok.length)cocok=(m.varian||[]).filter(function(v){return (v.modes||[v.mode]).indexOf('default')>=0&&(!dur||!v.durasi||v.durasi===dur)&&(!res||!v.resolusi||v.resolusi===res)});
cocok.sort(function(a,b){return (b.tersedia-a.tersedia)||((b.durasi===dur)-(a.durasi===dur))||((b.resolusi===res)-(a.resolusi===res))||a.harga-b.harga});
return cocok[0]||null}
var rmVideo=null,rmFoto=[],rmPromptManual=false,rmIdem=null,rmSedangGenerate=false,rmPollTimer=null,rmPollIds={},rmHasilOrders={};
function rmStatus(t){el('pmRmStatus').textContent=t||''}
function rmIsiModel(pertahankan){
var daftar=rmModelLayak(),kini=pertahankan?el('pmRmModel').value:'';
el('pmRmModel').innerHTML=daftar.map(function(m){return '<option value="'+esc(m.key)+'">'+esc(m.nama)+' · '+labelTier(m.tier)+' · mulai '+fmt(rmHargaMulai(m))+' kredit</option>'}).join('');
if(daftar.some(function(m){return m.key===kini}))el('pmRmModel').value=kini;
else if(daftar.length)rmPilihRekomendasi(false);
rmIsiModeOpsi();}
function rmPilihRekomendasi(perbarui){
var daftar=rmModelLayak();if(!daftar.length)return;
var jenis=el('pmRmJenis').value;
var urutan=jenis==='gerakan'?['m_mc30std','m_mc26std','m_wanmotion','m_omni','m_mc26pro','m_mc30pro']:['m_omni','m_omniext','m_omniext15','m_mc30std','m_mc26std'];
var m=urutan.map(function(k){return daftar.filter(function(x){return x.key===k})[0]}).filter(Boolean)[0]||daftar[0];
el('pmRmModel').value=m.key;
var modes=rmModes(m),pref=jenis==='gerakan'?['default','reference','v2v']:['reference','v2v','default'];
var mode=pref.map(function(k){return modes.filter(function(x){return x.mode===k})[0]}).filter(Boolean)[0]||modes[0];
el('pmRmMode').innerHTML=modes.map(function(x){return '<option value="'+esc(x.mode)+'">'+esc(x.label||x.mode)+'</option>'}).join('');
if(mode)el('pmRmMode').value=mode.mode;
if(perbarui!==false)rmIsiModeOpsi();}
function rmIsiModeOpsi(){
var m=rmModel();if(!m){el('pmRmModelInfo').textContent='Belum ada model katalog yang menerima video acuan.';return}
var modes=rmModes(m),kini=el('pmRmMode').value;
el('pmRmMode').innerHTML=modes.map(function(x){var img=x.images||{min:0,max:0};return '<option value="'+esc(x.mode)+'">'+esc(x.label||x.mode)+' · foto '+img.min+'-'+img.max+'</option>'}).join('');
if(modes.some(function(x){return x.mode===kini}))el('pmRmMode').value=kini;
var mode=rmMode(),varian=(m.varian||[]).filter(function(v){return mode&&(v.modes||[v.mode]).indexOf(mode.mode)>=0});
if(!varian.length)varian=(m.varian||[]).filter(function(v){return (v.modes||[v.mode]).indexOf('default')>=0});
var durasi=[...new Set(varian.map(function(v){return v.durasi}).filter(Boolean))].sort(function(a,b){return a-b});
var resolusi=[...new Set(varian.map(function(v){return v.resolusi}).filter(Boolean))];
var durKini=el('pmRmDurasi').value,resKini=el('pmRmResolusi').value,rasioKini=el('pmRmRasio').value;
isiPilihan('pmRmDurasi',durasi,durasi.indexOf(+durKini)>=0?durKini:(durasi.indexOf(m.durasi)>=0?m.durasi:durasi[0]),function(x){return '±'+x+' detik'});
isiPilihan('pmRmResolusi',resolusi,resolusi.indexOf(resKini)>=0?resKini:(m.resolusi_bawaan&&resolusi.indexOf(m.resolusi_bawaan)>=0?m.resolusi_bawaan:resolusi[0]),function(x){return String(x).toUpperCase()});
el('pmRmDurasiBox').style.display=durasi.length?'block':'none';
el('pmRmResolusiBox').style.display=resolusi.length?'block':'none';
var aspek=m.aspek&&m.aspek.length?m.aspek:['original'];
isiPilihan('pmRmRasio',aspek,aspek.indexOf(rasioKini)>=0?rasioKini:(aspek.indexOf('9:16')>=0?'9:16':aspek[0]),function(x){return x==='original'?'Ikuti video acuan':x});
if(!rmPromptManual)buatRemake(true);
rmRenderMedia();rmPerbarui();}
function rmRenderMedia(){
var mode=rmMode(),img=(mode&&mode.images)||{min:0,max:0},maks=Math.min(3,img.max||0);
var kartu=[];
if(rmVideo)kartu.push('<div class="pm-rm-media-kartu"><video src="'+esc(rmVideo.preview)+'" muted playsinline controls></video><span>Video acuan · '+esc(rmVideo.nama)+'</span><button type="button" data-rm-hapus-video aria-label="Hapus video acuan">×</button></div>');
rmFoto.forEach(function(x,i){kartu.push('<div class="pm-rm-media-kartu"><img src="'+esc(x.preview)+'" alt=""><span>Foto target '+(i+1)+' · '+esc(x.nama)+'</span><button type="button" data-rm-hapus-foto="'+i+'" aria-label="Hapus foto target">×</button></div>')});
el('pmRmMediaList').innerHTML=kartu.join('');
var vid=mode&&mode.video||{},batas=[];
if(vid.min_seconds)batas.push('min '+vid.min_seconds+' detik');
if(vid.max_seconds)batas.push('maks '+vid.max_seconds+' detik');
el('pmRmMediaInfo').textContent='Video acuan wajib (MP4/WEBM/MOV maks 100 MB'+(batas.length?', '+batas.join(', '):'')+'). Foto target '+img.min+'-'+maks+' (JPG/PNG/WEBP maks 20 MB per foto).';
el('pmRmUploadFoto').disabled=!maks||rmFoto.length>=maks;
el('pmRmUploadFoto').textContent=maks?('Upload foto target ('+rmFoto.length+'/'+maks+')'):'Mode ini tanpa foto target';
var hapusVideo=el('pmRmMediaList').querySelector('[data-rm-hapus-video]');
if(hapusVideo)hapusVideo.onclick=function(){if(rmVideo&&rmVideo.preview)URL.revokeObjectURL(rmVideo.preview);rmVideo=null;rmIdem=null;rmRenderMedia();rmPerbarui()};
el('pmRmMediaList').querySelectorAll('[data-rm-hapus-foto]').forEach(function(b){b.onclick=function(){var x=rmFoto.splice(+b.dataset.rmHapusFoto,1)[0];if(x&&x.preview)URL.revokeObjectURL(x.preview);rmIdem=null;rmRenderMedia();rmPerbarui()}});}
function rmPerbarui(){
var m=rmModel(),mode=rmMode(),v=rmVarian(),jumlah=+el('pmRmJumlah').value||1;
var tg=el('pmRmTelegram');tg.disabled=!telegramTerhubung;if(!telegramTerhubung)tg.checked=false;
el('pmRmTelegramInfo').textContent=telegramTerhubung?'Hasil remake juga dikirim ke bot Telegram yang terhubung.':'Sambungkan akun bot di Profil Saya untuk mengaktifkan.';
if(!m||!mode||!v){el('pmRmHarga').textContent='Model belum tersedia';el('pmRmSaldo').textContent='Katalog model belum termuat atau varian tidak tersedia.';el('pmRmGenerate').disabled=true;return}
var hitung=hargaVideoAcuan(m,v,rmVideo,el('pmRmVideoStart')?el('pmRmVideoStart').value:0);
var total=hitung.harga*jumlah,img=mode.images||{min:0,max:0};
el('pmRmModelInfo').textContent=(mode.label||mode.mode)+' · video acuan wajib · foto target '+img.min+'-'+Math.min(3,img.max||0)+(hitung.perluAcuan?' · harga = tarif × (detik hasil + detik video acuan)':'');
el('pmRmHarga').textContent=v.tersedia?('Generate '+fmt(total)+' kredit'):'Model tidak tersedia';
var rincianRm=hitung.perluAcuan&&rmVideo&&hitung.detikAcuan?(fmt(hitung.harga)+' kredit/hasil = tarif × ('+hitung.durasiHasil+' detik hasil + '+hitung.detikAcuan+' detik video acuan) × '+jumlah+' hasil')
:hitung.perluAcuan?(fmt(v.harga)+' kredit harga dasar detik hasil; total dihitung tarif × (detik hasil + detik video acuan) setelah upload')
:(fmt(v.harga)+' kredit/hasil × '+jumlah+' hasil');
if(hitung.durasiTidakTercatat&&rmVideo)rincianRm+=' · durasi video acuan belum tercatat, upload ulang video itu';
if(hitung.lewatAkhir)rincianRm+=' · potong mulai detik melewati akhir video acuan';
el('pmRmSaldo').textContent=v.tersedia?((sudahMasuk?('Saldo kamu '+fmt(saldoWeb)+' kredit · '):'Guest bisa lihat model & harga · ')+rincianRm+(v.perkiraan?' · harga perkiraan':'')+' · gagal = kredit kembali'):'Varian sedang tidak tersedia, pilih mode/durasi/resolusi lain atau model lain. Kredit tidak dipotong.';
var btn=el('pmRmGenerate');
var terhalangAcuan=!!(hitung.perluAcuan&&rmVideo&&(hitung.durasiTidakTercatat||hitung.lewatAkhir));
btn.disabled=rmSedangGenerate||!v.tersedia||terhalangAcuan||(sudahMasuk&&total>saldoWeb);
btn.textContent=rmSedangGenerate?'Memulai generate…':(!v.tersedia?'Model tidak tersedia':terhalangAcuan?'Upload ulang video acuan':(!sudahMasuk?'Masuk untuk Generate · '+fmt(total)+' kredit':(total>saldoWeb?'Saldo tidak cukup':'Generate Remake · '+fmt(total)+' kredit')));}
function buatRemake(otomatis){
rmHasil=susunRemake({jenis:el('pmRmJenis').value,acuan:el('pmRmAcuan').value,target:el('pmRmTarget').value,negative:el('pmRmNegative').value,rasio:el('pmRmRasio').value||'9:16',durasi:el('pmRmDurasi').value||'10'});
el('pmRmHasil').value=rmHasil.prompt;el('pmRmHasilNegative').value=rmHasil.negative;
if(!otomatis)rmStatus('Prompt remake disusun ulang. Cek prompt final, lalu Generate Remake di halaman ini.');
return rmHasil}
async function rmCekDurasiVideo(file){
var mode=rmMode(),vid=mode&&mode.video||{};
if(!vid.min_seconds&&!vid.max_seconds)return;
var url=URL.createObjectURL(file);
try{var durasi=await new Promise(function(resolve,reject){var v=document.createElement('video');v.preload='metadata';v.onloadedmetadata=function(){resolve(v.duration)};v.onerror=reject;v.src=url});
if(vid.min_seconds&&durasi<vid.min_seconds)throw new Error('Video acuan terlalu pendek untuk mode ini, minimal '+vid.min_seconds+' detik.');
if(vid.max_seconds&&durasi>vid.max_seconds)throw new Error('Video acuan terlalu panjang untuk mode ini, maksimal '+vid.max_seconds+' detik. Potong dulu atau pilih model lain.');
}catch(e){if(e&&e.message&&e.message.indexOf('Video acuan')===0)throw e}
finally{URL.revokeObjectURL(url)}}
async function rmUpload(file,jenis){
if(wajibMasuk('upload media Remake'))throw new Error('Masuk dulu untuk upload media Remake.');
var batas=jenis==='video'?100:20;
if(file.size>batas*1024*1024)throw new Error(file.name+' melewati batas '+batas+' MB.');
if(jenis==='video')await rmCekDurasiVideo(file);
rmStatus('Mengunggah '+file.name+'…');
var animasi=jenis==='video'?pmUploadVideoMulai('pmRmUploadVideoAnim',file,'Mengunggah video acuan Remake'):null;
try{
if(jenis==='video'){
var hasil=await pmKirimFileXHR('/api/web/upload','POST',file,{'X-Pinmedia-Web':'1','X-File-Name':encodeURIComponent(file.name),'Content-Type':file.type||'application/octet-stream'},animasi);
if(!hasil.ok)throw new Error(hasil.data.error||'Upload gagal.');
animasi.selesai();
return {id:hasil.data.id,kind:hasil.data.kind||jenis,nama:file.name,size:file.size,duration_seconds:hasil.data.duration_seconds||null,preview:URL.createObjectURL(file)}}
var r=await fetch('/api/web/upload',{method:'POST',headers:{'X-Pinmedia-Web':'1','X-File-Name':encodeURIComponent(file.name),'Content-Type':file.type||'application/octet-stream'},credentials:'same-origin',body:file});
var d={};try{d=await r.json()}catch(e){}
if(!r.ok)throw new Error(d.error||'Upload gagal.');
return {id:d.id,kind:d.kind||jenis,nama:file.name,size:file.size,preview:URL.createObjectURL(file)}
}catch(e){if(animasi)animasi.gagal(e.message||'Upload gagal.');throw e}}
function rmKartuOrder(o){
var status=labelStatusOrder(o.status),catatan='';
if(o.status==='succeeded')catatan='Berhasil · juga ada di Riwayat dan Aset Saya.';
else if(o.status==='failed')catatan='Gagal · kredit order ini sudah dikembalikan otomatis.';
else catatan='Status lanjut di riwayat ini.';
return '<article class="pm-rm-order" id="pmRmOrder-'+esc(o.order_id)+'">'+(o.status==='succeeded'&&o.url?'<video src="'+esc(o.url)+'" controls playsinline preload="none" onloadedmetadata="pmSesuaikanMedia(this)" style="object-fit:contain"></video>':'')+'<b>'+esc(o.model||'Remake Video')+'</b> <span class="pm-status">'+esc(status)+'</span><p>'+fmt(o.harga)+' kredit'+(tanggalOrder(o)?' · '+esc(tanggalOrder(o)):'')+' · '+esc(catatan)+'</p>'+((o.status==='dibuat'||o.status==='processing')?renderProsesHtml(o,'Remake Video'):'')+(o.prompt?'<p>'+esc(o.prompt)+'</p>':'')+'<div class="pm-row" style="margin-bottom:0">'+(o.url?'<a class="pm-btn2" href="'+esc(o.url)+'" target="_blank" rel="noopener" style="text-decoration:none">Buka hasil</a><a class="pm-btn2" href="'+esc(o.url)+'" download target="_blank" rel="noopener" style="text-decoration:none">Unduh</a>':'')+'<button type="button" class="pm-btn2" data-rm-ulang="'+esc(o.order_id)+'">Buat lagi di sini</button></div></article>'}
function rmIkatUlang(box){
box.querySelectorAll('[data-rm-ulang]').forEach(function(b){b.onclick=function(){
var o=ordersCache.filter(function(x){return x.order_id===b.dataset.rmUlang})[0]||rmHasilOrders[b.dataset.rmUlang];if(!o)return;
if(o.model_key&&rmModelLayak().some(function(m){return m.key===o.model_key})){el('pmRmModel').value=o.model_key;rmIsiModeOpsi()}
el('pmRmHasil').value=o.prompt||'';rmPromptManual=true;rmIdem=null;
rmStatus('Prompt dan model lama dimuat. Upload ulang video acuan dan foto target, lalu generate.');
el('pmRmUploadVideo').scrollIntoView({behavior:'smooth',block:'center'});}})}
function rmRenderHasil(){
var daftar=Object.keys(rmHasilOrders).map(function(k){return rmHasilOrders[k]});
el('pmRmHasilBox').style.display=daftar.length?'block':'none';
el('pmRmHasilList').innerHTML=daftar.map(rmKartuOrder).join('');
rmIkatUlang(el('pmRmHasilList'))}
async function rmMuatRiwayat(){
el('pmRmRiwayat').innerHTML='<p class="pm-sub">Memuat riwayat remake…</p>';
try{var r=await fetch('/api/web/orders',{cache:'no-store',credentials:'same-origin'});
if(r.status===401){sudahMasuk=false;el('pmRmRiwayat').innerHTML='<p class="pm-sub">Masuk untuk melihat riwayat remake kamu.</p>';return}
if(!r.ok)throw new Error('orders');
var d=await r.json();sudahMasuk=true;ordersCache=d.orders||[];
var orders=ordersCache.filter(function(o){return o.source==='web-remake'});
el('pmRmRiwayat').innerHTML=orders.length?orders.slice(0,12).map(rmKartuOrder).join(''):'<p class="pm-sub">Belum ada remake dari halaman ini.</p>';
rmIkatUlang(el('pmRmRiwayat'));
var jalan=orders.filter(function(o){return o.status==='dibuat'||o.status==='processing'}).map(function(o){return o.order_id});
if(jalan.length)rmMulaiPoll(jalan);
}catch(e){el('pmRmRiwayat').innerHTML='<p class="pm-sub">Riwayat remake gagal dimuat.</p>'}}
function rmUpdateSaldo(saldo){
if(saldo===undefined||saldo===null)return;
saldoWeb=saldo;el('pmSaldo').textContent=fmt(saldo);el('pmTopKredit').textContent=fmt(saldo);el('pmSideKredit').textContent=fmt(saldo);el('pmDashKredit').textContent=fmt(saldo);rmPerbarui()}
function rmMulaiPoll(ids){
ids.forEach(function(id){rmPollIds[id]=1});
if(rmPollTimer)return;
async function cek(){
var daftar=Object.keys(rmPollIds);
for(var i=0;i<daftar.length;i++){var oid=daftar[i];
try{var o=await (await fetch('/api/web/order?id='+encodeURIComponent(oid),{cache:'no-store',credentials:'same-origin'})).json();
if(o&&o.order_id){rmHasilOrders[oid]=o;rmUpdateSaldo(o.saldo);
if(o.status==='succeeded'||o.status==='failed'){delete rmPollIds[oid];
rmStatus(o.status==='succeeded'?'Remake selesai. Hasil tampil di halaman ini dan Aset Saya.':'Remake gagal. Kredit order itu sudah dikembalikan otomatis.')}}}catch(e){}}
rmRenderHasil();
if(!Object.keys(rmPollIds).length){clearInterval(rmPollTimer);rmPollTimer=null;rmMuatRiwayat();muatDashboard();}}
cek();rmPollTimer=setInterval(cek,10000);}
async function muatRemake(){
if(modelsWeb.length&&!el('pmRmModel').options.length)rmIsiModel(false);
else if(modelsWeb.length)rmPerbarui();
if(!el('pmRmHasil').value)buatRemake(true);
rmRenderMedia();rmPerbarui();rmMuatRiwayat();}
el('pmRmJenis').onchange=function(){rmIdem=null;rmPilihRekomendasi(true);if(!rmPromptManual)buatRemake(true)};
el('pmRmModel').onchange=function(){rmIdem=null;rmIsiModeOpsi()};
el('pmRmMode').onchange=function(){rmIdem=null;rmIsiModeOpsi()};
['pmRmRasio','pmRmDurasi','pmRmResolusi','pmRmJumlah','pmRmVideoStart'].forEach(function(id){el(id).onchange=function(){rmIdem=null;if(!rmPromptManual)buatRemake(true);rmPerbarui()}});
['pmRmAcuan','pmRmTarget','pmRmNegative'].forEach(function(id){el(id).oninput=function(){rmIdem=null;if(!rmPromptManual)buatRemake(true)}});
el('pmRmHasil').oninput=function(){rmPromptManual=true;rmIdem=null};
el('pmRmHasilNegative').oninput=function(){rmIdem=null};
el('pmRmHak').onchange=function(){rmIdem=null};
el('pmRmBuat').onclick=function(){rmPromptManual=false;rmIdem=null;buatRemake(false)};
el('pmRmSalin').onclick=function(){salinTeks(gabungNegative(el('pmRmHasil').value,el('pmRmHasilNegative').value),el('pmRmStatus'),'Prompt remake tersalin.')};
el('pmRmUploadVideo').onclick=function(){if(wajibMasuk('upload video acuan'))return;el('pmRmFileVideo').click()};
el('pmRmUploadFoto').onclick=function(){if(wajibMasuk('upload foto target'))return;el('pmRmFileFoto').click()};
el('pmRmFileVideo').onchange=async function(){var file=this.files&&this.files[0];this.value='';if(!file)return;
try{var hasil=await rmUpload(file,'video');if(rmVideo&&rmVideo.preview)URL.revokeObjectURL(rmVideo.preview);rmVideo=hasil;rmIdem=null;rmRenderMedia();rmPerbarui();rmStatus('Video acuan siap. Atur prompt lalu Generate Remake.')}catch(e){rmStatus(e.message||'Upload video gagal.')}};
el('pmRmFileFoto').onchange=async function(){var files=[].slice.call(this.files||[]);this.value='';if(!files.length)return;
var mode=rmMode(),maks=Math.min(3,((mode&&mode.images&&mode.images.max)||0));
try{for(var i=0;i<files.length&&rmFoto.length<maks;i++){rmFoto.push(await rmUpload(files[i],'image'));rmRenderMedia()}
rmIdem=null;rmPerbarui();rmStatus('Foto target siap.')}catch(e){rmRenderMedia();rmPerbarui();rmStatus(e.message||'Upload foto gagal.')}};
el('pmRmGenerate').onclick=async function(){
if(rmSedangGenerate)return;
if(wajibMasuk('generate Remake Video'))return;
var m=rmModel(),mode=rmMode(),v=rmVarian(),jumlah=+el('pmRmJumlah').value||1;
if(!m||!mode||!v){rmStatus('Model Remake belum tersedia.');return}
if(!el('pmRmHak').checked){rmStatus('Centang pernyataan hak video/foto acuan dulu.');el('pmRmHak').focus();return}
if(!rmVideo){rmStatus('Upload video acuan dulu.');el('pmRmUploadVideo').focus();return}
var img=mode.images||{min:0,max:0},maks=Math.min(3,img.max||0);
if(rmFoto.length<img.min||rmFoto.length>maks){rmStatus('Mode ini butuh '+img.min+'-'+maks+' foto target.');return}
var prompt=el('pmRmHasil').value.trim();
if(prompt.length<3){rmStatus('Prompt final minimal 3 karakter.');el('pmRmHasil').focus();return}
if(!v.tersedia){rmStatus('Model/varian sedang tidak tersedia. Kredit tidak dipotong.');return}
if(hargaVideoAcuan(m,v,rmVideo,el('pmRmVideoStart').value).harga*jumlah>saldoWeb){rmStatus('Saldo tidak cukup. Top up dulu ya.');return}
if(!rmIdem)rmIdem='remake-'+Date.now()+'-'+Math.random().toString(36).slice(2);
rmSedangGenerate=true;rmPerbarui();rmStatus('Memulai remake '+m.nama+'…');
var body={model:m.key,mode:mode.mode,prompt:gabungNegative(prompt,el('pmRmHasilNegative').value.trim()),
aspect_ratio:el('pmRmRasio').value||'9:16',duration:el('pmRmDurasi').value?+el('pmRmDurasi').value:null,
resolution:el('pmRmResolusi').value||null,count:jumlah,images:rmFoto.map(function(x){return x.id}),
video:rmVideo.id,video_start:el('pmRmVideoStart').value?+el('pmRmVideoStart').value:null,hak:true,send_to_telegram:!!(telegramTerhubung&&el('pmRmTelegram').checked),
idempotency_key:rmIdem};
try{
var r=await fetch('/api/web/remake/generate',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify(body)});
var d={};try{d=await r.json()}catch(e){}
if(!r.ok){rmStatus(d.error||'Generate Remake gagal dimulai.');if(d.saldo!==undefined)rmUpdateSaldo(d.saldo);return}
rmIdem=null;rmUpdateSaldo(d.saldo);
var ids=d.order_ids||[d.order_id];
(d.orders||[]).forEach(function(o){if(o&&o.order_id)rmHasilOrders[o.order_id]=o});
ids.forEach(function(id){if(!rmHasilOrders[id])rmHasilOrders[id]={order_id:id,model:m.nama,model_key:m.key,harga:d.harga_per_hasil||v.harga,status:'processing',prompt:body.prompt,source:'web-remake'}});
rmRenderHasil();
rmStatus('Remake berjalan ('+ids.length+' hasil). Hasil tampil di halaman ini; gagal = kredit kembali otomatis.'+(d.kirim_telegram?' Hasil juga dikirim ke Telegram.':''));
rmMulaiPoll(ids);rmMuatRiwayat();
}catch(e){rmStatus('Koneksi terputus saat memulai remake. Klik Generate lagi dengan data yang sama untuk cek tanpa potong dobel.')}
finally{rmSedangGenerate=false;rmPerbarui()}};
/* ===== Referral web di panel Kreator & Afiliasi ===== */
function renderReferral(d){d=d||{};var info=d.referral||{};
var link=d.link_referral_web||info.link_referral_web||info.link_web||'';
var uid=d.uid||info.uid||uidWeb;
if(!link&&uid)link=location.origin+location.pathname+'?ref='+(uid<0?'PMW'+Math.abs(uid):'PM'+uid);
link=String(link||'').replace(/([?&]ref=)-([0-9]+)/,'$1PMW$2').replace(/([?&]ref=)([0-9]+)/,'$1PM$2');
el('pmRefLink').value=link||'';
el('pmRefLink').placeholder=link?'':'Link referral belum tersedia, muat ulang halaman ini.';
var total=[d.total_bawaan,d.referral_total,d.jumlah_bawaan,d.bawaan,info.total_bawaan,info.total,info.jumlah_bawaan].filter(function(x){return x!=null&&x!==''})[0];
el('pmRefTotal').textContent=total==null?'-':fmt(total);
var bot=d.link_referral_bot||info.link_referral_bot||info.link_bot||'';
el('pmRefBotBox').style.display=bot?'inline':'none';el('pmRefBot').textContent=bot;}
el('pmRefSalin').onclick=function(){var link=el('pmRefLink').value;
if(!link){el('pmRefStatus').textContent='Link referral belum tersedia.';return}
el('pmRefLink').select();salinTeks(link,el('pmRefStatus'),'Link referral web tersalin. Bagikan ke temanmu ya.')}
el('pmMasuk').onclick=async function(){pesan('Memeriksa kode...');
var r=await fetch('/api/web/login',{method:'POST',headers:H,body:JSON.stringify({code:el('pmKode').value.trim()})});
var d=await r.json();if(!r.ok){pesan(d.error||'Kode salah.',7);return}
el('studio-web').classList.remove('pm-login-buka');pesan('Berhasil masuk.',4);muat();};
el('pmSambungBot').onclick=async function(){var st=el('pmSambungBotStatus');st.textContent='Menyambungkan akun...';
var r=await fetch('/api/web/link-bot',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({code:el('pmKodeBot').value.trim()})});
var d=await r.json();if(!r.ok){st.textContent=d.error||'Kode salah.';return}
st.textContent=d.pesan||'Akun tersambung.';el('pmKodeBot').value='';await muat();muatProfil();muatDashboard();};
var modeAuth='masuk';var captchaToken='',turnstileWidget=null;
var otpTerkirimEmail='',otpSedangKirim=false,otpSedangVerifikasi=false,otpAutoTerakhir='';
function pasangTurnstile(siteKey){if(!siteKey||turnstileWidget!==null)return;
var box=el('pmTurnstile');box.style.display='block';
function render(){if(!window.turnstile||turnstileWidget!==null)return;
turnstileWidget=window.turnstile.render(box,{sitekey:siteKey,theme:'dark',
callback:function(t){captchaToken=t},'expired-callback':function(){captchaToken=''},
'error-callback':function(){captchaToken=''}})}
if(window.turnstile){render();return}
var sc=document.createElement('script');
sc.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
sc.async=true;sc.defer=true;sc.onload=render;document.head.appendChild(sc)}
function resetTurnstile(){captchaToken='';
if(window.turnstile&&turnstileWidget!==null)window.turnstile.reset(turnstileWidget)}
function setModeAuth(m){modeAuth=m;
el('pmTabMasuk').className=m==='masuk'?'pm-btn':'pm-btn2';
el('pmTabDaftar').className=m==='daftar'?'pm-btn':'pm-btn2';
el('pmNama').style.display=m==='daftar'?'block':'none';
el('pmAuthJudul').textContent=m==='masuk'
?'Masuk: isi email terdaftar, kami kirim kode OTP 6 angka.'
:'Daftar Akun: isi nama + email, kami kirim kode OTP untuk verifikasi.';
el('pmOtpKirim').textContent=m==='masuk'?'Kirim Kode OTP':'Daftar & Kirim Kode OTP';
if(!otpTerkirimEmail)el('pmOtpKodeBox').style.display='none';}
el('pmTabMasuk').onclick=function(){setModeAuth('masuk')};
el('pmTabDaftar').onclick=function(){setModeAuth('daftar')};
window.pmOpenAuth=function(m){masukApp();el('pmPageTitle').textContent='Masuk Studio';
if(sudahMasuk){el('studio-web').classList.remove('pm-login-buka');buka('dashboard');return}
var sudahTerbuka=authTerbuka();
el('studio-web').classList.add('pm-login-buka');
if(!sudahTerbuka){setModeAuth(m==='daftar'?'daftar':'masuk');el('pmOtpBox').style.display='block';
var tg=el('pmOtpToggle');if(tg)tg.setAttribute('aria-expanded','true');
setTimeout(function(){if(!authTerbuka())return;
var target=otpTerkirimEmail?el('pmOtpKode'):el('pmEmail');
if(target)target.focus({preventScroll:true})},80)}};
function tutupAuth(){if(sudahMasuk){el('studio-web').classList.remove('pm-login-buka');buka('dashboard');return}
el('studio-web').classList.remove('pm-login-buka');pesan('');
history.replaceState(null,'','#/dashboard');buka('dashboard',true)}
el('pmAuthTutup').onclick=tutupAuth;
document.querySelectorAll('[data-guest-masuk]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();window.pmOpenAuth('masuk')})});
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('[data-open-auth]');if(!a)return;e.preventDefault();
history.replaceState(null,'','#studio-web');window.pmOpenAuth(a.dataset.openAuth);});
var otpJedaTimer=null;
function jedaKirimUlang(detik){var b=el('pmOtpUlang'),k=el('pmOtpKirim');if(!b)return;clearInterval(otpJedaTimer);
var sisa=Math.max(0,detik|0);
function gambar(){b.disabled=sisa>0||otpSedangKirim;if(k)k.disabled=sisa>0||otpSedangKirim;
b.textContent=sisa>0?'Kirim ulang kode ('+sisa+' dtk)':'Kirim ulang kode'}
gambar();
if(sisa>0)otpJedaTimer=setInterval(function(){sisa--;gambar();
if(sisa<=0)clearInterval(otpJedaTimer);},1000);}
async function kirimOtp(){if(otpSedangKirim)return;
var email=el('pmEmail').value.trim();
if(otpTerkirimEmail&&email.toLowerCase()===otpTerkirimEmail.toLowerCase()&&el('pmOtpUlang').disabled){
pesan('Kode OTP sudah terkirim ke email itu. Cek inbox/Spam, atau tunggu hitung mundur untuk kirim ulang.');return}
otpSedangKirim=true;el('pmOtpKirim').disabled=true;el('pmOtpUlang').disabled=true;
pesan('Mengirim kode OTP...',15);
try{
var r=await fetch('/api/web/otp/request',{method:'POST',headers:H,
body:JSON.stringify({mode:modeAuth,email:email,nama:el('pmNama').value.trim(),website:el('pmWebsite').value,captcha_token:captchaToken})});
var d=await r.json();resetTurnstile();
if(!r.ok){pesan(d.error||'Gagal mengirim OTP.',7);
otpSedangKirim=false;
if(d.retry_after)jedaKirimUlang(Math.min(d.retry_after,60));
else{el('pmOtpKirim').disabled=false;el('pmOtpUlang').disabled=false}
return}
otpTerkirimEmail=email;otpAutoTerakhir='';el('pmOtpKode').value='';
pesan(d.pesan||'Kode OTP terkirim. Cek email kamu, termasuk folder Spam/Promosi.',6);
el('pmOtpKodeBox').style.display='flex';
otpSedangKirim=false;jedaKirimUlang(d.jeda_kirim_ulang||60);
el('pmOtpKode').focus({preventScroll:true});
}catch(e){otpSedangKirim=false;el('pmOtpKirim').disabled=false;el('pmOtpUlang').disabled=false;
pesan('Gagal mengirim OTP. Cek koneksi lalu coba lagi.',7)}}
el('pmOtpKirim').onclick=kirimOtp;
el('pmOtpUlang').onclick=kirimOtp;
el('pmOtpKode').addEventListener('input',function(){this.value=this.value.replace(/[^0-9]/g,'').slice(0,6);
if(this.value.length<6)otpAutoTerakhir='';
else if(this.value!==otpAutoTerakhir&&!otpSedangVerifikasi){otpAutoTerakhir=this.value;el('pmOtpVerifikasi').click()}});
el('pmOtpVerifikasi').onclick=async function(){if(otpSedangVerifikasi)return;
var kode=el('pmOtpKode').value.trim();
if(kode.length!==6){pesan('Isi kode OTP 6 angka dari email kamu.');return}
otpSedangVerifikasi=true;el('pmOtpVerifikasi').disabled=true;
pesan('Memverifikasi...',15);
try{
var r=await fetch('/api/web/otp/verify',{method:'POST',headers:H,
body:JSON.stringify({email:el('pmEmail').value.trim(),code:kode})});
var d=await r.json();
if(!r.ok){otpSedangVerifikasi=false;el('pmOtpVerifikasi').disabled=false;
otpAutoTerakhir='';el('pmOtpKode').select();
pesan(d.error||'Kode OTP salah.',7);return}
otpTerkirimEmail='';otpAutoTerakhir='';el('pmOtpKode').value='';
el('pmOtpKodeBox').style.display='none';clearInterval(otpJedaTimer);
el('studio-web').classList.remove('pm-login-buka');
pesan('Berhasil masuk. Selamat datang di PIN MEDIA AI.',4);
await muat();
}catch(e){otpSedangVerifikasi=false;el('pmOtpVerifikasi').disabled=false;
pesan('Verifikasi gagal. Cek koneksi lalu coba lagi.',7)}};
async function keluar(){try{await fetch('/api/web/logout',{method:'POST',headers:H,body:'{}'})}catch(e){}location.reload();}
el('pmKeluar').onclick=keluar;
document.addEventListener('click',function(e){var b=e.target.closest?e.target.closest('[data-logout]'):null;if(b){e.preventDefault();keluar();}});
el('pmGen').onclick=async function(){if(wajibMasuk('generate'))return;var m=modelAktif(),a=aturanAktif();if(!m||!a)return;
var img=a.images||{min:0,max:0};
if(fotoTerisi().length<img.min||fotoTerisi().length>img.max){el('pmStatus').textContent='Mode ini butuh '+img.min+'-'+img.max+' foto referensi.';return}
if(a.video&&a.video.required&&!mediaVideo){el('pmStatus').textContent='Mode ini wajib memakai video referensi.';return}
if(a.audio&&a.audio.required&&!mediaAudio){el('pmStatus').textContent='Mode ini wajib memakai audio referensi.';return}
if(a.prompt==='required'&&el('pmPrompt').value.trim().length<3){el('pmStatus').textContent='Tulis prompt minimal 3 karakter.';el('pmPrompt').focus();return}
el('pmGen').disabled=true;el('pmStatus').textContent='Memulai generate '+m.nama+'…';
el('pmHasil').innerHTML=renderProsesHtml({},'Studio Kreasi');el('pmHasilMeta').innerHTML='';el('pmHasilAksi').innerHTML='';hasilOrderAktif=null;
var idem=Date.now()+'-'+Math.random().toString(36).slice(2);
var body={model:modelPilih,prompt:promptFinalStudio(),aspect_ratio:el('pmRasio').value||'9:16',
mode:modePilih,duration:el('pmDurasi').value?+el('pmDurasi').value:null,
resolution:el('pmResolusi').value||null,count:+el('pmJumlah').value||1,
images:fotoTerisi().map(function(x){return x.id}),send_to_telegram:!!(telegramTerhubung&&el('pmKirimTelegram').checked),
video:mediaVideo?mediaVideo.id:null,audio:mediaAudio?mediaAudio.id:null,video_start:mediaVideo&&el('pmVideoStart').value?+el('pmVideoStart').value:null,audio_start:mediaAudio&&el('pmAudioStart').value?+el('pmAudioStart').value:null,
idempotency_key:idem};
var r=await fetch('/api/web/generate',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify(body)});
var d=await r.json();
if(!r.ok){el('pmStatus').textContent=d.error||'Gagal.';el('pmHasil').textContent='Hasil generate tampil di sini.';perbaruiEstimasi();muat();return}
saldoWeb=d.saldo;el('pmSaldo').textContent=fmt(d.saldo);el('pmTopKredit').textContent=fmt(d.saldo);el('pmSideKredit').textContent=fmt(d.saldo);
var ids=d.order_ids||[d.order_id];
el('pmStatus').textContent='Render berjalan ('+ids.length+' hasil). Halaman boleh ditinggal — cek Riwayat.'+(d.kirim_telegram?' Hasil juga dikirim ke Telegram.':'');
el('pmHasil').innerHTML='<div class="pm-hasil-grid">'+ids.map(function(id,i){return '<div class="pm-card" id="pmHasil-'+esc(id)+'"><b>Hasil '+(i+1)+'</b>'+renderProsesHtml({},'Studio Kreasi')+'</div>'}).join('')+'</div>';
var selesai={};
var iv=setInterval(async function(){for(var i=0;i<ids.length;i++){var oid=ids[i];if(selesai[oid])continue;
var s2=await (await fetch('/api/web/order?id='+encodeURIComponent(oid))).json();
if(s2.saldo!==undefined){saldoWeb=s2.saldo;el('pmSaldo').textContent=fmt(s2.saldo);el('pmTopKredit').textContent=fmt(s2.saldo);el('pmSideKredit').textContent=fmt(s2.saldo)}
var box=document.getElementById('pmHasil-'+oid);
if(s2.status==='succeeded'){selesai[oid]=1;var j=jenisKarya(s2);
var hasilOrder={order_id:oid,model:m.nama,model_key:modelPilih,jenis:studioJenis==='musik'?'musik':j,harga:hargaPilih,prompt:body.prompt,url:s2.url,dibuat:Math.floor(Date.now()/1000),status:'succeeded'};
ordersCache.unshift(hasilOrder);
if(box)box.innerHTML=mediaHasilHtml(hasilOrder)+'<div class="pm-aksi-hasil">'+aksiHasilHtml(hasilOrder)+'</div>';
tampilHasilOrder(hasilOrder);}
else if(s2.status==='failed'){selesai[oid]=1;if(box)box.innerHTML='Generate gagal, kredit hasil ini sudah dikembalikan.';}else if(box){box.innerHTML='<b>Hasil render</b>'+renderProsesHtml(s2,'Studio Kreasi')}}
if(Object.keys(selesai).length>=ids.length){clearInterval(iv);perbaruiEstimasi();
el('pmStatus').textContent='Selesai. Hasil juga ada di Riwayat dan Aset Saya.';
muatDashboard();muatRiwayatRender();}},10000);};

async function apiPost(url,data){if(wajibMasuk('melakukan aksi ini'))return {ok:false,status:401,data:{error:'Masuk dulu untuk melanjutkan.'}};var r=await fetch(url,{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify(data||{})});var d={};try{d=await r.json()}catch(e){}return {ok:r.ok,status:r.status,data:d}}
function videoLazyHtml(url,controls,rasio){
var kelas=rasio==='9:16'?' pm-media-potret':rasio==='16:9'?' pm-media-lanskap':rasio==='1:1'?' pm-media-persegi':'';
if(!controls)return '<video class="pm-video-lazy'+kelas+'" data-src="'+esc(url)+'" muted playsinline preload="none" onloadedmetadata="pmSesuaikanMedia(this)"></video>';
return '<div class="pm-video-wrap'+kelas+'"><video class="pm-video-lazy" data-src="'+esc(url)+'" controls playsinline preload="none" onloadedmetadata="pmSesuaikanMedia(this)"></video>'
+'<button type="button" class="pm-video-play" data-video-play aria-label="Putar video"><span>▶ Putar video'+(rasio?' · '+esc(rasio):'')+'</span></button></div>'}
var pmVideoObserver=null;
function pasangVideoLazy(root){
var daftar=(root||document).querySelectorAll('.pm-video-lazy:not([data-lazy-ikat])');
daftar.forEach(function(v){v.dataset.lazyIkat='1';
v.addEventListener('play',function(){var b=v.parentElement&&v.parentElement.querySelector('[data-video-play]');if(b)b.hidden=true});
v.addEventListener('loadedmetadata',function(){pmSesuaikanMedia(v);
if(v.paused&&v.readyState>=1){try{v.currentTime=Math.min(1,Math.max(.1,(v.duration||1)/4))}catch(e){}}});
if(pmVideoObserver)pmVideoObserver.observe(v);else muatPosterVideo(v)});
(root||document).querySelectorAll('[data-video-play]:not([data-ikat])').forEach(function(b){b.dataset.ikat='1';
b.onclick=function(){var v=b.parentElement.querySelector('video');if(!v)return;
if(!v.src){v.src=v.dataset.src;v.preload='auto';v.load()}
b.hidden=true;var p=v.play();if(p&&p.catch)p.catch(function(){b.hidden=false})}})}
function muatPosterVideo(v){if(!v||v.src||!v.dataset.src)return;
v.preload='metadata';v.src=v.dataset.src+(v.dataset.src.indexOf('#')>=0?'':'#t=1');v.load()}
if(window.IntersectionObserver){pmVideoObserver=new IntersectionObserver(function(es){
es.forEach(function(e){if(e.isIntersecting){muatPosterVideo(e.target);pmVideoObserver.unobserve(e.target)}})},{rootMargin:'240px 0px'})}
if(window.MutationObserver){var pmVideoJadwal=false;
new MutationObserver(function(){if(pmVideoJadwal)return;pmVideoJadwal=true;
setTimeout(function(){pmVideoJadwal=false;pasangVideoLazy(document)},0)})
.observe(document.documentElement,{childList:true,subtree:true})}
function mediaSosial(x){var j=x.jenis;if(j==='video')return videoLazyHtml(x.url,true,x.rasio||'');if(j==='musik')return '<div class="pm-social-audio"><div style="text-align:center"><div style="font-size:2.4rem;color:#e6c887">♪</div><audio src="'+esc(x.url)+'" controls preload="none"></audio></div></div>';return '<img src="'+esc(x.url)+'" alt="'+esc(x.judul)+'" loading="lazy">'}
var galeriCache={},galeriUrutan=0,galeriCariTimer=null,kreatorProfilUid=null;
function badgeVerified(terverifikasi){return terverifikasi?' <span class="pm-verified" title="Kreator terverifikasi PIN MEDIA">✓ Terverifikasi</span>':''}
function bahanFormulaHtml(x){var daftar=x.formula_media||[];if(!daftar.length)return '';if(x.terkunci)return '<p class="pm-sub">Bahan media asli: '+fmt(x.formula_media_count||daftar.length)+' bahan — terbuka setelah unlock.</p>';return '<div><b>Bahan Media Asli Template</b><div class="pm-bahan-grid">'+daftar.map(function(b){var media=b.jenis==='video'?videoLazyHtml(b.url||'',true,''):b.jenis==='musik'||b.jenis==='audio'?'<audio src="'+esc(b.url||'')+'" controls preload="none" style="width:100%"></audio>':'<img src="'+esc(b.url||'')+'" alt="'+esc(b.label)+'" loading="lazy">';return '<figure>'+media+'<figcaption>'+esc(b.label)+'</figcaption></figure>'}).join('')+'</div></div>'}
function metaFormulaHtml(x){var m=modelsWeb.filter(function(v){return v.key===x.model_key})[0];
var item=['Model: '+(x.model||(m&&m.nama)||x.model_key||'PIN MEDIA'),
'Rasio: '+(x.rasio||'tidak tercatat'),
'Durasi: '+(x.durasi?fmt(x.durasi)+' detik':'tidak tercatat')];
if(x.resolusi)item.push('Resolusi: '+String(x.resolusi).toUpperCase());
if(x.mode_generate&&x.mode_generate!=='default')item.push('Mode: '+x.mode_generate);
if(x.harga)item.push('Generate asli: '+fmt(x.harga)+' kredit');
return '<div class="pm-formula-meta">'+item.map(function(v){return '<span>'+esc(v)+'</span>'}).join('')+'</div>'}
function kartuSosial(x,opsi){opsi=opsi||{};galeriCache[x.order_id]=x;var harga=x.formula_harga||0;
var badge=harga?('<span class="pm-status">'+fmt(harga)+' kredit · '+(x.terkunci?'Terkunci':'Terbuka')+'</span>'):'<span class="pm-status">Gratis</span>';
var formula=x.terkunci?'<details class="pm-formula-detail"><summary>Detail Formula · Terkunci</summary><div class="pm-formula-isi">'+metaFormulaHtml(x)+'<p class="pm-sub">Beli untuk membuka prompt, panduan kreator, bahan referensi, salin prompt, dan 1-Click Remix ke Studio. Kreator menerima 80% royalti poin.</p>'+bahanFormulaHtml(x)+'<button class="pm-btn" data-beli-formula="'+esc(x.order_id)+'">Buka Formula &amp; Remix ('+fmt(harga)+' kredit)</button></div></details>'
:'<details class="pm-formula-detail"><summary>Detail Formula · '+(harga?'Sudah dibuka':'Gratis')+'</summary><div class="pm-formula-isi">'+metaFormulaHtml(x)+(x.prompt?'<p style="white-space:pre-wrap">'+esc(x.prompt)+'</p>':'<p class="pm-sub">Prompt tidak tersedia.</p>')+(x.formula_guide?'<p><b>Panduan Kreator</b><br><span style="white-space:pre-wrap">'+esc(x.formula_guide)+'</span></p>':'')+bahanFormulaHtml(x)+'<div class="pm-row"><button class="pm-btn" data-remix-formula="'+esc(x.order_id)+'">1-Click Remix ke Studio</button><button class="pm-btn2" data-salin-formula="'+esc(x.order_id)+'">Salin Prompt</button></div></div></details>';
var kreator=opsi.profil?'<b>'+esc(x.kreator)+'</b>':'<button class="pm-link" data-kreator="'+x.uid+'" style="background:none;border:0;cursor:pointer;font:inherit;padding:0">'+esc(x.kreator)+'</button>';
var follow=(!x.milik_sendiri&&!opsi.profil)?'<button class="pm-btn2" data-follow="'+x.uid+'">'+(x.mengikuti_kreator?'Diikuti':'Ikuti')+'</button>':'';
return '<article class="pm-social-card">'+mediaSosial(x)+'<div class="pm-social-body"><b>'+esc(x.judul)+'</b> '+badge+' <span class="pm-status">'+esc(labelKategoriFormula(x.formula_kategori||'reguler'))+'</span><p class="pm-sub" style="margin:6px 0">'+esc(x.caption||'')+'</p>'+kreator+badgeVerified(x.kreator_verified)+' <small style="color:#a89e8a">· '+esc(labelJenisKarya(x.jenis))+' · '+fmt(x.likes)+' suka · '+fmt(x.komentar)+' komentar · '+fmt(x.penjualan||0)+' terjual</small>'+formula+'<div class="pm-social-actions"><button class="pm-btn2" data-like="'+esc(x.order_id)+'">'+(x.disukai?'Disukai':'Suka')+'</button><button class="pm-btn2" data-simpan-galeri="'+esc(x.order_id)+'" data-disimpan="'+(x.disimpan?'1':'0')+'">'+(x.disimpan?'Tersimpan':'Simpan')+'</button><button class="pm-btn2" data-komentar="'+esc(x.order_id)+'" data-komentar-target="komentar-'+esc(x.order_id)+(opsi.profil?'-profil':'')+'">Komentar</button>'+follow+(x.milik_sendiri?'':'<button class="pm-btn2" data-lapor="'+esc(x.order_id)+'">Lapor</button>')+'<a class="pm-btn2" href="'+esc(x.url)+'" target="_blank" rel="noopener" style="text-decoration:none">Buka</a></div><div id="komentar-'+esc(x.order_id)+(opsi.profil?'-profil':'')+'"></div></div></article>'}
async function remixFormula(x){if(wajibMasuk('remix formula'))return;
el('pmPrompt').value=x.prompt||'';el('pmPrompt').oninput();
var m=modelsWeb.filter(function(v){return v.key===x.model_key})[0];
if(m)pilihModel(x.model_key,true);else bukaStudioJenis(x.jenis||'video');
if(m&&x.mode_generate&&(m.modes||[]).some(function(v){return v.mode===x.mode_generate})){modePilih=x.mode_generate;renderMode();perbaruiOpsi()}
if(x.rasio&&[].some.call(el('pmRasio').options,function(o){return o.value===x.rasio})){el('pmRasio').value=x.rasio;el('pmRasio').onchange()}
if(x.durasi&&[].some.call(el('pmDurasi').options,function(o){return +o.value===+x.durasi})){el('pmDurasi').value=String(x.durasi);el('pmDurasi').onchange()}
if(x.resolusi&&[].some.call(el('pmResolusi').options,function(o){return o.value===x.resolusi})){el('pmResolusi').value=x.resolusi;el('pmResolusi').onchange()}
mediaFoto=[];mediaVideo=null;mediaAudio=null;renderMedia();
var bahan=(x.formula_media||[]).filter(function(b){return b.order_id&&b.url});
if(!bahan.length&&x.url)bahan=[{order_id:x.order_id,url:x.url,jenis:x.jenis,label:'Karya utama'}];
var a=aturanAktif(),maksFoto=Math.min(3,((a&&a.images&&a.images.max)||0)),foto=0,gagal=0;
el('pmStatus').textContent=bahan.length?'Remix dimuat. Mengimpor foto/bahan referensi formula…':'Remix dimuat. Formula ini tidak punya bahan referensi.';
for(var i=0;i<bahan.length;i++){var b=bahan[i];
var kind=b.jenis==='gambar'?'image':b.jenis==='musik'?'audio':b.jenis;
if(kind==='image'&&foto>=maksFoto)continue;
if(kind==='video'&&!(a&&a.video))continue;
if(kind==='audio'&&!(a&&a.audio))continue;
var animasiRemix=kind==='video'?pmUploadVideoMulai('pmStudioUploadVideoAnim',{name:b.label||'Video formula',size:0},'Mengimpor video formula'):null;
if(animasiRemix)animasiRemix.atur(null,'mengambil dan memproses video…');
var r=await apiPost('/api/web/reference/import',{kind:kind,order_id:b.order_id,formula_order_id:x.order_id});
if(!r.ok){if(animasiRemix)animasiRemix.gagal('Video formula gagal diimpor.');gagal++;continue}
if(animasiRemix)animasiRemix.selesai();
var item={id:r.data.id,kind:r.data.kind||kind,nama:b.label||r.data.nama||'Referensi formula',duration_seconds:r.data.duration_seconds||null,preview:b.url||r.data.preview||''};
if(kind==='image')mediaFoto[foto++]=item;else if(kind==='video')mediaVideo=item;else mediaAudio=item}
renderMedia();perbaruiEstimasi();
var siap=foto+(mediaVideo?1:0)+(mediaAudio?1:0);
var teks=siap?('Remix siap: prompt, model, pengaturan, dan '+siap+' referensi formula sudah dimuat. Ganti referensi bila mau, lalu Generate Sekarang.'):'Remix siap: prompt dan model dimuat, tetapi tidak ada referensi yang cocok untuk mode ini.';
if(gagal)teks+=' '+gagal+' bahan gagal diimpor.';
el('pmStatus').textContent=teks;pesan(teks,5)}
function ikatGaleri(box){pasangVideoLazy(box);
box.querySelectorAll('[data-beli-formula]').forEach(function(b){b.onclick=async function(){var x=galeriCache[b.dataset.beliFormula];if(!confirm('Beli formula ini '+fmt(x.formula_harga)+' kredit? Kreator menerima 80% royalti poin, PIN MEDIA 20%.'))return;b.disabled=true;var r=await apiPost('/api/web/formula/buy',{order_id:b.dataset.beliFormula,idem:'web-'+b.dataset.beliFormula+'-'+Date.now()});if(!r.ok){pesan(r.data.error||'Pembelian gagal.',6);b.disabled=false;return}pesan('Formula terbuka. Saldo '+fmt(r.data.saldo)+' kredit.',5);muat();if(kreatorProfilUid)lihatKreator(kreatorProfilUid);else muatGaleri()}});
box.querySelectorAll('[data-salin-formula]').forEach(function(b){b.onclick=function(){var x=galeriCache[b.dataset.salinFormula];salinTeks((x&&x.prompt)||'',null,'Prompt tersalin.')}});
box.querySelectorAll('[data-remix-formula]').forEach(function(b){b.onclick=async function(){b.disabled=true;try{await remixFormula(galeriCache[b.dataset.remixFormula])}finally{b.disabled=false}}});
box.querySelectorAll('[data-like]').forEach(function(b){b.onclick=async function(){var r=await apiPost('/api/web/like',{order_id:b.dataset.like});if(r.ok){b.textContent=r.data.disukai?'Disukai':'Suka';var x=galeriCache[b.dataset.like];if(x)x.disukai=r.data.disukai}}});
box.querySelectorAll('[data-simpan-galeri]').forEach(function(b){b.onclick=async function(){var simpan=b.dataset.disimpan!=='1';var r=await apiPost('/api/web/assets/save',{order_id:b.dataset.simpanGaleri,simpan:simpan});if(r.ok){b.dataset.disimpan=simpan?'1':'0';b.textContent=simpan?'Tersimpan':'Simpan';pesan(simpan?'Karya disimpan ke Aset Saya.':'Simpanan dilepas.',3)}}});
box.querySelectorAll('[data-follow]').forEach(function(b){b.onclick=async function(){var r=await apiPost('/api/web/follow',{uid:+b.dataset.follow});if(!r.ok)return;
document.querySelectorAll('[data-follow="'+b.dataset.follow+'"]').forEach(function(x){x.textContent=r.data.mengikuti?'Diikuti':'Ikuti'});
Object.values(galeriCache).forEach(function(x){if(String(x.uid)===b.dataset.follow)x.mengikuti_kreator=r.data.mengikuti});
pesan(r.data.mengikuti?'Kreator diikuti. Filter Diikuti sekarang menampilkan karyanya.':'Kreator tidak lagi diikuti.',4);
if(el('pmGaleriMengikuti').checked&&!kreatorProfilUid)muatGaleri()}});
box.querySelectorAll('[data-lapor]').forEach(function(b){b.onclick=async function(){var alasan=prompt('Alasan laporan:');if(!alasan)return;var r=await apiPost('/api/web/report',{order_id:b.dataset.lapor,alasan:alasan});pesan(r.data.pesan||r.data.error||'Laporan terkirim.',5)}});
box.querySelectorAll('[data-kreator]').forEach(function(b){b.onclick=function(){lihatKreator(+b.dataset.kreator)}});
box.querySelectorAll('[data-komentar]').forEach(function(b){b.onclick=async function(){var oid=b.dataset.komentar,box2=el(b.dataset.komentarTarget);var d=await (await fetch('/api/web/comments?oid='+encodeURIComponent(oid),{credentials:'same-origin'})).json();
box2.innerHTML='<div style="margin-top:12px">'+((d.komentar||[]).length?d.komentar.map(function(k){return '<p class="pm-baris"><b>'+esc(k.kreator)+'</b>'+badgeVerified(k.kreator_verified)+' '+esc(k.body)+'</p>'}).join(''):'<p class="pm-sub">Belum ada komentar.</p>')+'<div class="pm-row"><input class="pm-input" maxlength="500" placeholder="Tulis komentar…" style="flex:1"><button class="pm-btn">Kirim</button></div></div>';
var input=box2.querySelector('input'),btn=box2.querySelector('button');btn.onclick=async function(){var r=await apiPost('/api/web/comments',{order_id:oid,body:input.value});if(!r.ok){pesan(r.data.error||'Komentar gagal.',5);return}b.onclick()};input.focus()}})}
function filterGaleriAktif(){return !!(el('pmGaleriCari').value.trim()||el('pmGaleriJenis').value!=='semua'||el('pmGaleriAkses').value!=='semua'||el('pmGaleriKategori').value!=='semua'||el('pmGaleriMengikuti').checked)}
function resetGaleri(){el('pmGaleriCari').value='';el('pmGaleriJenis').value='semua';el('pmGaleriUrut').value='baru';el('pmGaleriAkses').value='semua';el('pmGaleriKategori').value='semua';el('pmGaleriMengikuti').checked=false;muatGaleri()}
async function muatGaleri(){var urutan=++galeriUrutan;
var q=encodeURIComponent(el('pmGaleriCari').value||''),jenis=el('pmGaleriJenis').value,urut=el('pmGaleriUrut').value,ikut=el('pmGaleriMengikuti').checked,akses=el('pmGaleriAkses').value,kategori=el('pmGaleriKategori').value;
try{var d=await (await fetch('/api/web/gallery?q='+q+'&jenis='+jenis+'&urut='+urut+'&mengikuti='+(ikut?'1':'0')+'&akses='+akses+'&kategori='+kategori,{credentials:'same-origin',cache:'no-store'})).json();
if(urutan!==galeriUrutan)return;
if(d.perlu_login){el('pmGaleriMengikuti').checked=false;wajibMasuk('melihat kreator yang diikuti');
el('pmGaleri').innerHTML='<div class="pm-dash-empty"><b>Masuk dulu untuk filter Diikuti.</b><p class="pm-sub">Setelah masuk, hanya karya kreator yang kamu ikuti yang tampil.</p></div>';return}
sudahMasuk=sudahMasuk||ikut;
if((d.karya||[]).length){el('pmGaleri').innerHTML='<div class="pm-social-grid">'+d.karya.map(function(x){return kartuSosial(x)}).join('')+'</div>'}
else if(ikut){el('pmGaleri').innerHTML='<div class="pm-dash-empty"><b>Belum ada karya dari kreator yang kamu ikuti.</b><p class="pm-sub">Ikuti kreator dari kartu karya, atau reset filter untuk melihat semua galeri.</p><button type="button" class="pm-btn" data-reset-galeri>Reset filter</button></div>'}
else if(filterGaleriAktif()){el('pmGaleri').innerHTML='<div class="pm-dash-empty"><b>Tidak ada karya yang cocok dengan pencarian/filter ini.</b><p class="pm-sub">Coba kata lain, atau reset semua filter.</p><button type="button" class="pm-btn" data-reset-galeri>Reset filter</button></div>'}
else{el('pmGaleri').innerHTML='<div class="pm-dash-empty"><b>Belum ada karya publik.</b><p class="pm-sub">Posting karyamu dari menu Posting Karya.</p></div>'}
ikatGaleri(el('pmGaleri'));
el('pmGaleri').querySelectorAll('[data-reset-galeri]').forEach(function(b){b.onclick=resetGaleri});
}catch(e){if(urutan===galeriUrutan)el('pmGaleri').innerHTML='<div class="pm-dash-empty"><b>Galeri gagal dimuat.</b><p class="pm-sub">Periksa koneksi lalu coba lagi.</p><button type="button" class="pm-btn" data-coba-galeri>Coba lagi</button></div>';
var c=el('pmGaleri').querySelector('[data-coba-galeri]');if(c)c.onclick=muatGaleri}}
el('pmGaleriCari').oninput=function(){clearTimeout(galeriCariTimer);galeriCariTimer=setTimeout(muatGaleri,250)};
['pmGaleriJenis','pmGaleriUrut','pmGaleriMengikuti','pmGaleriAkses','pmGaleriKategori'].forEach(function(id){el(id).onchange=muatGaleri});
el('pmGaleriReset').onclick=resetGaleri;
async function lihatKreator(uid){kreatorProfilUid=uid;
el('pmGaleriToolbar').style.display='none';el('pmGaleri').style.display='none';
el('pmGaleriKreator').innerHTML='<div class="pm-dash-empty">Memuat profil kreator…</div>';
try{var d=await (await fetch('/api/web/creator?uid='+uid,{credentials:'same-origin',cache:'no-store'})).json();
var awal=String(d.nama||'P').trim().charAt(0).toUpperCase()||'P';
var avatar=d.avatar_url?'<img src="'+esc(d.avatar_url)+'" alt="">':esc(awal);
var cover=d.cover_url?'<img src="'+esc(d.cover_url)+'" alt="">':'';
var milikSendiri=!!(d.karya||[]).length&&(d.karya||[]).every(function(x){return x.milik_sendiri});
el('pmGaleriKreator').innerHTML='<section class="pm-kreator-profil"><div class="pm-kreator-cover">'+cover+'</div><div class="pm-kreator-head">'
+'<div class="pm-kreator-avatar">'+avatar+'</div><h3 style="margin:10px 0 4px">'+esc(d.nama)+badgeVerified(d.verified)+'</h3>'
+'<p class="pm-sub" style="margin:0">'+esc(d.bio||'Kreator PIN MEDIA AI.')+' · Paket '+esc(d.paket)+'</p>'
+'<div class="pm-kreator-stats"><div><b>'+fmt(d.pengikut)+'</b><small>Pengikut</small></div><div><b>'+fmt(d.mengikuti_count!=null?d.mengikuti_count:d.mengikuti)+'</b><small>Mengikuti</small></div><div><b>'+fmt(d.diposting)+'</b><small>Karya</small></div><div><b>'+fmt(d.likes)+'</b><small>Suka</small></div></div>'
+'<p class="pm-sub">'+fmt(d.penjualan||0)+' formula terjual · '+fmt(d.royalti_poin||0)+' poin royalti kreator</p>'
+'<div class="pm-row">'+(milikSendiri?'<span class="pm-status">Profil kamu</span>':'<button class="pm-btn" id="pmKreatorFollow">'+(d.mengikuti?'Diikuti ✓':'Ikuti kreator')+'</button>')
+'<button class="pm-btn2" id="pmKreatorTutup">← Kembali ke Galeri</button></div></div></section>'
+((d.karya||[]).length?'<div class="pm-social-grid">'+d.karya.map(function(x){return kartuSosial(x,{profil:true})}).join('')+'</div>':'<div class="pm-dash-empty">Kreator ini belum memposting karya publik.</div>');
ikatGaleri(el('pmGaleriKreator'));
el('pmKreatorTutup').onclick=function(){kreatorProfilUid=null;el('pmGaleriKreator').innerHTML='';el('pmGaleriToolbar').style.display='';el('pmGaleri').style.display='';muatGaleri()};
var fb=el('pmKreatorFollow');if(fb)fb.onclick=async function(){var r=await apiPost('/api/web/follow',{uid:uid});if(r.ok){pesan(r.data.mengikuti?'Kreator diikuti.':'Kreator tidak lagi diikuti.',4);lihatKreator(uid)}};
}catch(e){el('pmGaleriKreator').innerHTML='<div class="pm-dash-empty"><b>Profil kreator gagal dimuat.</b><br><button type="button" class="pm-btn" id="pmKreatorTutup">← Kembali ke Galeri</button></div>';
el('pmKreatorTutup').onclick=function(){kreatorProfilUid=null;el('pmGaleriKreator').innerHTML='';el('pmGaleriToolbar').style.display='';el('pmGaleri').style.display='';muatGaleri()}}}
async function isiPilihanKarya(id){var orders=(await ambilOrders()).filter(function(o){return o.status==='succeeded'&&o.url});
el(id).innerHTML=orders.length?orders.map(function(o){return '<option value="'+esc(o.order_id)+'">'+esc(o.model)+' · '+esc(labelJenisKarya(jenisKarya(o)))+' · '+esc(o.status_posting?labelStatusOrder(o.status_posting):'belum diposting')+' · '+esc((o.prompt||'').slice(0,60))+'</option>'}).join(''):'<option value="">Belum ada karya berhasil</option>';return orders}
function renderPostingSaya(box,daftar,terjadwalSaja){var list=terjadwalSaja?daftar.filter(function(x){return x.status==='scheduled'}):daftar;
box.innerHTML=list.length?'<div class="pm-social-grid">'+list.map(function(x){return '<article class="pm-social-card">'+mediaSosial(x)+'<div class="pm-social-body"><b>'+esc(x.judul)+'</b><p class="pm-sub">'+esc(labelStatusOrder(x.status))+(x.publish_at?' · '+new Date(x.publish_at*1000).toLocaleString('id-ID'):'')+' · '+fmt(x.likes)+' suka</p><button class="pm-btn2" data-batal-posting="'+esc(x.order_id)+'">Batalkan posting</button></div></article>'}).join('')+'</div>':'<div class="pm-dash-empty">Belum ada '+(terjadwalSaja?'jadwal auto post':'posting')+'.</div>';
box.querySelectorAll('[data-batal-posting]').forEach(function(b){b.onclick=async function(){if(!confirm('Batalkan posting karya ini dari galeri?'))return;await apiPost('/api/web/posts/delete',{order_id:b.dataset.batalPosting});muatPosting();muatAuto()}})}
async function muatPosting(){await isiPilihanKarya('pmPostingPilih');await isiPilihanKarya('pmPostingBahan');var d=await (await fetch('/api/web/my-posts')).json();renderPostingSaya(el('pmPostingSaya'),d.posting||[],false)}
async function muatAuto(){await isiPilihanKarya('pmAutoPilih');var d=await (await fetch('/api/web/my-posts')).json();renderPostingSaya(el('pmAutoSaya'),d.posting||[],true)}
async function kirimPosting(pilih,judul,caption,jadwal,status){var oid=el(pilih).value;if(!oid){el(status).textContent='Pilih karya berhasil dulu.';return}
var publishAt=el(jadwal).value?Math.floor(new Date(el(jadwal).value).getTime()/1000):null;
var payload={order_id:oid,judul:el(judul).value,caption:el(caption).value,publish_at:publishAt};if(pilih==='pmPostingPilih'){payload.formula_harga=el('pmPostingAkses').value==='berbayar'?+el('pmPostingHarga').value:0;payload.formula_prompt=el('pmPostingFormula').value;payload.formula_guide=el('pmPostingGuide').value;payload.formula_kategori=el('pmPostingKategori').value;payload.formula_media=Array.prototype.map.call(el('pmPostingBahan').selectedOptions,function(o){return o.value}).slice(0,5)}var r=await apiPost('/api/web/posts',payload);
el(status).textContent=r.ok?(publishAt?'Auto post galeri terjadwal.':'Karya sudah terbit di Galeri Kreator.'):(r.data.error||'Posting gagal.');
if(r.ok){muatPosting();muatAuto()}}
el('pmPostingAkses').onchange=function(){el('pmPostingHarga').disabled=this.value!=='berbayar'};
el('pmPostingBtn').onclick=function(){kirimPosting('pmPostingPilih','pmPostingJudul','pmPostingCaption','pmPostingJadwal','pmPostingStatus')};
el('pmAutoBtn').onclick=function(){kirimPosting('pmAutoPilih','pmAutoJudul','pmAutoCaption','pmAutoJadwal','pmAutoStatus')};
var EDITING=[['Transformasi foto','g_nb3v17','Ubah foto ini menjadi versi premium sinematik, pertahankan subjek dan komposisi utama'],['Ganti latar foto','g_nb3v17','Pertahankan subjek, ganti latar menjadi studio elegan hitam hangat dengan cahaya emas lembut'],['Upscale gambar HD','g_upscale',''],['Upscale wajah','g_upscale_face',''],['Upscale Pro','g_upscale_pro',''],['Upscale Pro Ultra','g_upscale_ultra',''],['Upscale video','m_vupscale',''],['Remake video','m_omni','Buat ulang gerakan video acuan dengan karakter dan gaya baru, gerakan tetap natural'],['Motion Control','m_mc30std','Gerakkan karakter mengikuti video acuan'],['Foto ke video','m_muse','Hidupkan foto ini dengan gerakan kamera perlahan dan detail sinematik']];
el('pmEditingGrid').innerHTML=EDITING.map(function(x,i){return '<button class="pm-model" data-editing="'+i+'" style="text-align:left"><b>'+esc(x[0])+'</b><br><small>Upload media & atur hasil di Studio</small></button>'}).join('');
document.querySelectorAll('[data-editing]').forEach(function(b){b.onclick=function(){var x=EDITING[+b.dataset.editing];el('pmPrompt').value=x[2];el('pmPrompt').oninput();pilihModel(x[1],true)}});
el('pmDownloadBtn').onclick=async function(){var btn=el('pmDownloadBtn');if(btn.disabled)return;try{var hostDl=new URL(el('pmDownloadUrl').value.trim()).hostname.toLowerCase();if(hostDl==='youtube.com'||hostDl.endsWith('.youtube.com')||hostDl==='youtu.be'||hostDl.endsWith('.youtu.be')){el('pmDownloadStatus').textContent='YouTube/Shorts sementara tidak tersedia karena YouTube menolak alamat server PIN MEDIA. Kami tidak memakai cookies atau akun login untuk melewatinya. TikTok, Instagram Reels, Facebook Reels, dan tautan file langsung tetap bisa dicoba.';return}}catch(e){}if(!el('pmDownloadHak').checked){el('pmDownloadStatus').textContent='Centang pernyataan hak dulu ya.';return}btn.disabled=true;el('pmDownloadStatus').textContent='Mengunduh dan menyimpan ke Riwayat & Aset Saya…';
try{var r=await apiPost('/api/web/downloader',{url:el('pmDownloadUrl').value,judul:el('pmDownloadJudul').value,hak:el('pmDownloadHak').checked});
el('pmDownloadStatus').innerHTML=r.ok?'Berhasil'+(r.data.platform_label?' dari '+esc(r.data.platform_label):'')+' disimpan ke Riwayat & Aset Saya. <a class="pm-link" href="'+esc(r.data.url)+'?download=1">Unduh file</a> · <button type="button" class="pm-link" data-goto="aset" style="background:none;border:0;cursor:pointer;font:inherit;padding:0">Buka Aset Saya</button>':esc(r.data.error||'Downloader gagal.');if(r.ok){el('pmDownloadHak').checked=false;muatDashboard()}}finally{btn.disabled=false}};
async function muatApiKeys(){var d=await (await fetch('/api/web/api-keys')).json();
el('pmApiKeys').innerHTML=(d.api_keys||[]).length?d.api_keys.map(function(k){return '<p class="pm-baris"><b>'+esc(k.nama)+'</b> · '+esc(k.prefix)+' · '+(k.dicabut?'dicabut':'aktif')+((k.ip_allowlist&&k.ip_allowlist.length)?' · IP: '+esc(k.ip_allowlist.join(', ')):'')+(k.terakhir_dipakai?' · terakhir '+new Date(k.terakhir_dipakai*1000).toLocaleString('id-ID'):'')+(!k.dicabut?' <button class="pm-btn2" data-cabut-key="'+k.id+'">Cabut</button>':'')+'</p>'}).join(''):'<p class="pm-sub">Belum ada API key.</p>';
el('pmApiKeys').querySelectorAll('[data-cabut-key]').forEach(function(b){b.onclick=async function(){if(!confirm('Cabut API key ini? Aplikasi yang memakainya langsung berhenti.'))return;await apiPost('/api/web/api-keys/revoke',{id:+b.dataset.cabutKey});muatApiKeys()}})}
el('pmApiBuat').onclick=async function(){var r=await apiPost('/api/web/api-keys',{nama:el('pmApiNama').value,ip_allowlist:el('pmApiAllowlist').value});
if(!r.ok){el('pmApiBaru').textContent=r.data.error||'API key gagal dibuat.';return}
el('pmApiBaru').innerHTML='<p><b>Simpan sekarang, hanya tampil sekali:</b></p><pre class="pm-code">'+esc(r.data.api_key)+'</pre>';muatApiKeys()};
async function muatWebhooks(){var box=el('pmWebhookList');if(!box)return;try{var d=await (await fetch('/api/web/webhooks')).json();
box.innerHTML=(d.webhooks||[]).length?d.webhooks.map(function(w){return '<p class="pm-baris"><b>#'+w.id+'</b> '+esc(w.url)+' · '+esc((w.events||[]).join(', '))+' · '+(w.aktif?'aktif':'dicabut')+(w.status_terakhir?' · terakhir HTTP '+w.status_terakhir:'')+(w.error_terakhir?' · '+esc(w.error_terakhir):'')+(w.aktif?' <button class="pm-btn2" data-test-webhook="'+w.id+'">Tes</button> <button class="pm-btn2" data-cabut-webhook="'+w.id+'">Cabut</button>':'')+'</p>'}).join(''):'<p class="pm-sub">Belum ada webhook.</p>';
box.querySelectorAll('[data-cabut-webhook]').forEach(function(b){b.onclick=async function(){if(!confirm('Cabut webhook ini?'))return;await apiPost('/api/web/webhooks/revoke',{id:+b.dataset.cabutWebhook});muatWebhooks()}});
box.querySelectorAll('[data-test-webhook]').forEach(function(b){b.onclick=async function(){var r=await apiPost('/api/web/webhooks/test',{id:+b.dataset.testWebhook});alert(r.ok?'Webhook.test diantrekan.':'Tes gagal: '+(r.data.error||''));setTimeout(muatWebhooks,3000)}});
}catch(e){box.innerHTML='<p class="pm-sub">Webhook belum bisa dimuat.</p>'}}
if(el('pmWebhookBuat'))el('pmWebhookBuat').onclick=async function(){var r=await apiPost('/api/web/webhooks',{url:el('pmWebhookUrl').value});
if(!r.ok){el('pmWebhookBaru').textContent=r.data.error||'Webhook gagal dibuat.';return}
el('pmWebhookBaru').innerHTML='<p><b>Secret webhook — simpan sekarang, hanya tampil sekali:</b></p><pre class="pm-code">'+esc(r.data.secret)+'</pre>';muatWebhooks()};
if(el('pmLedgerMuat'))el('pmLedgerMuat').onclick=async function(){var jenis=el('pmLedgerJenis').value;
var d=await (await fetch('/api/web/ledger?jenis='+jenis+'&limit=50')).json();
el('pmLedgerList').innerHTML='<p class="pm-sub">Saldo '+jenis+': <b>'+fmt(d.saldo||0)+'</b></p>'+((d.ledger||[]).length?d.ledger.map(function(x){return '<p class="pm-baris">'+new Date(x.ts*1000).toLocaleString('id-ID')+' · <b>'+(x.jumlah>0?'+':'')+fmt(x.jumlah)+'</b> · '+esc(x.keterangan||'')+(x.ref?' · ref '+esc(x.ref):'')+(x.saldo_setelah!==null&&x.saldo_setelah!==undefined?' · saldo sesudah '+fmt(x.saldo_setelah):'')+'</p>'}).join(''):'<p class="pm-sub">Belum ada mutasi.</p>')};
if(el('pmUploadLinkBuat'))el('pmUploadLinkBuat').onclick=async function(){var r=await apiPost('/api/web/upload-links',{kind:el('pmUploadKind').value,expires_minutes:+el('pmUploadMenit').value||15});
if(!r.ok){el('pmUploadLinkHasil').textContent=r.data.error||'Upload link gagal dibuat.';return}
el('pmUploadLinkHasil').innerHTML='<p><b>Halaman upload (sekali pakai, berlaku sampai '+new Date(r.data.expires*1000).toLocaleString('id-ID')+'):</b></p><pre class="pm-code">'+esc(r.data.url)+'</pre><p class="pm-sub">PUT file mentah ke:</p><pre class="pm-code">'+esc(r.data.upload_url)+'</pre>'};
var invoicePollTimer=null,invoicePollHitung=0,invoiceIdemPending={};
function labelStatusInvoice(x){return {menunggu:'Menunggu pembayaran',lunas:'Lunas — kredit/paket masuk',kedaluwarsa:'Kedaluwarsa',gagal:'Gagal',ditolak:'Ditolak',perlu_cek:'Sedang dicek ke gateway',refund_perlu_cek:'Refund perlu dicek admin'}[x.status]||x.status}
function kartuInvoice(x){
var expiry=x.kedaluwarsa&&['menunggu','perlu_cek'].indexOf(x.status)>=0?'<p class="pm-sub">Berlaku sampai '+new Date(x.kedaluwarsa*1000).toLocaleString('id-ID')+' · <b data-expiry="'+x.kedaluwarsa+'">menghitung…</b></p>':'';
var qr=x.qr_url?'<div class="pm-invoice-qr"><img src="'+esc(x.qr_url)+'" alt="QRIS invoice '+esc(x.ref)+'"><div><b>Scan QRIS Rp'+fmt(x.jumlah_rp)+'</b><p class="pm-sub">Pakai e-wallet/m-banking lain. Bila dari HP yang sama, screenshot QR lalu bayar dari galeri aplikasi pembayaran. Jangan ubah nominal.</p></div></div>':'';
var aksi='';
if(x.payment_url)aksi+='<a class="pm-btn" href="'+esc(x.payment_url)+'" target="_blank" rel="noopener" style="text-decoration:none">Bayar QRIS</a>';
if(x.metode==='qris'&&['menunggu','perlu_cek','kedaluwarsa'].indexOf(x.status)>=0)aksi+='<button class="pm-btn2" data-cek-invoice="'+esc(x.ref)+'">Cek status</button>';
if(x.whatsapp_admin&&['menunggu','perlu_cek','refund_perlu_cek'].indexOf(x.status)>=0)aksi+='<a class="pm-btn2" href="'+esc(x.whatsapp_admin)+'" target="_blank" rel="noopener" style="text-decoration:none">'+(x.metode==='qris'?'Hubungi admin':'Kirim bukti ke admin')+'</a>';
return '<div class="pm-invoice"><b>'+esc(x.ref)+'</b> · '+(x.metode==='qris'?'QRIS'+(x.gateway?' '+esc(x.gateway):''):'Manual')+' · Rp'+fmt(x.jumlah_rp)+' · '+fmt(x.kredit||x.jumlah_rp)+' kredit'+(x.paket?' · paket '+esc(x.paket):'')+' · <b>'+esc(labelStatusInvoice(x))+'</b>'+expiry+'<p class="pm-sub">'+esc(x.instruksi||'')+'</p>'+qr+(aksi?'<div class="pm-invoice-actions">'+aksi+'</div>':'')+'</div>'}
function perbaruiHitungMundurInvoice(){document.querySelectorAll('[data-expiry]').forEach(function(n){var sisa=+n.dataset.expiry-Math.floor(Date.now()/1000);if(sisa<=0){n.textContent='kedaluwarsa — muat ulang status';return}var m=Math.floor(sisa/60),d=sisa%60;n.textContent='sisa '+m+' menit '+String(d).padStart(2,'0')+' detik'})}
setInterval(perbaruiHitungMundurInvoice,1000);
async function cekInvoice(ref,tombol){if(tombol){tombol.disabled=true;tombol.textContent='Mengecek…'}try{var r=await apiPost('/api/web/invoices/'+encodeURIComponent(ref)+'/check',{});if(r.ok&&r.data.invoice){el('pmTopupStatus').innerHTML='Invoice <b>'+esc(ref)+'</b>: '+esc(labelStatusInvoice(r.data.invoice))+(r.data.invoice.status==='lunas'?' · saldo '+fmt(r.data.saldo)+' kredit.':'');await muatTopup();if(r.data.invoice.status==='lunas')muat()}else el('pmTopupStatus').textContent=(r.data&&r.data.error)||'Cek status gagal.'}catch(e){el('pmTopupStatus').textContent='Cek status gagal, coba lagi.'}}
function jadwalPollInvoice(invoices){if(invoicePollTimer){clearInterval(invoicePollTimer);invoicePollTimer=null}var menunggu=(invoices||[]).filter(function(x){return x.metode==='qris'&&['menunggu','perlu_cek'].indexOf(x.status)>=0});if(!menunggu.length)return;invoicePollHitung=0;invoicePollTimer=setInterval(async function(){invoicePollHitung++;try{if(invoicePollHitung%3===0){await apiPost('/api/web/invoices/'+encodeURIComponent(menunggu[0].ref)+'/check',{})}var d=await (await fetch('/api/web/invoices',{cache:'no-store',credentials:'same-origin'})).json();var kini=(d.invoice||[]).filter(function(x){return menunggu.some(function(y){return y.ref===x.ref})});if(kini.some(function(x){return ['lunas','kedaluwarsa','gagal'].indexOf(x.status)>=0})){clearInterval(invoicePollTimer);invoicePollTimer=null;await muatTopup();muat()}}catch(e){}},15000)}
async function muatTopup(){try{var r=await fetch('/api/web/invoices',{cache:'no-store',credentials:'same-origin'});if(!r.ok)return;var d=await r.json();var q=d.qris||{};
el('pmQrisInfo').innerHTML=d.qris_aktif?'<b>QRIS otomatis aktif</b> ('+esc(q.provider||'')+' '+esc(q.mode||'')+'). Bayar tepat nominal, kredit/paket masuk sendiri setelah gateway mengonfirmasi — tanpa kirim bukti. QRIS mulai Rp'+fmt(q.nominal_min||10000)+'; nominal Rp5.000 memakai invoice manual. Invoice QRIS berlaku ±'+fmt(q.expiry_menit||60)+' menit.':'Top up dan paket memakai <b>invoice manual terverifikasi admin</b>. QRIS otomatis belum aktif; jangan transfer sebelum invoice dibuat.';
el('pmBuyerBox').style.display=d.qris_aktif?'block':'none';
if(d.email&&!el('pmBuyerEmail').value)el('pmBuyerEmail').value=d.email;
if(d.telepon&&!el('pmBuyerPhone').value)el('pmBuyerPhone').value=d.telepon;
el('pmTopupQrisJudul').style.display=d.qris_aktif?'block':'none';
el('pmTopupQrisBtns').style.display=d.qris_aktif?'flex':'none';
el('pmTopupQrisBtns').innerHTML=(d.nominal_qris||[]).map(function(n){return '<button class="pm-btn" data-topup-qris="'+n+'">QRIS Rp'+fmt(n)+'</button>'}).join('');
el('pmTopupBtns').innerHTML=(d.nominal||[]).map(function(n){return '<button class="pm-btn2" data-topup-manual="'+n+'">Manual Rp'+fmt(n)+'</button>'}).join('');
var paket=d.paket||{};el('pmPaketBtns').innerHTML=Object.keys(paket).map(function(k){var x=paket[k];return '<div class="pm-card" style="text-align:left"><small>'+esc(x.nama)+'</small><div class="pm-angka">Rp'+fmt(x.harga_rp)+'</div><p class="pm-sub">'+fmt(x.kredit)+' kredit · '+x.hari+' hari · storage '+fmt(Math.round(x.storage_bytes/1073741824))+' GB</p><div class="pm-invoice-actions">'+(d.qris_aktif?'<button class="pm-btn" data-paket-qris="'+k+'">Bayar QRIS</button>':'')+'<button class="pm-btn2" data-paket-manual="'+k+'">Invoice Manual</button></div></div>'}).join('');
el('pmInvoiceSaya').innerHTML=(d.invoice||[]).length?d.invoice.map(kartuInvoice).join(''):'<p class="pm-sub">Belum ada invoice.</p>';
perbaruiHitungMundurInvoice();jadwalPollInvoice(d.invoice||[]);
document.querySelectorAll('[data-topup-manual]').forEach(function(b){b.onclick=function(){buatInvoice({jumlah:+b.dataset.topupManual},b)}});
document.querySelectorAll('[data-paket-manual]').forEach(function(b){b.onclick=function(){buatInvoice({paket:b.dataset.paketManual},b)}});
document.querySelectorAll('[data-topup-qris]').forEach(function(b){b.onclick=function(){buatInvoice({jumlah:+b.dataset.topupQris,metode:'qris'},b)}});
document.querySelectorAll('[data-paket-qris]').forEach(function(b){b.onclick=function(){buatInvoice({paket:b.dataset.paketQris,metode:'qris'},b)}});
document.querySelectorAll('[data-cek-invoice]').forEach(function(b){b.onclick=function(){cekInvoice(b.dataset.cekInvoice,b)}});
}catch(e){}}
async function buatInvoice(data,tombol){
if(data.metode==='qris'){data.email=el('pmBuyerEmail').value.trim();data.telepon=el('pmBuyerPhone').value.trim();if(!data.email){el('pmTopupStatus').textContent='Isi email pembeli dulu untuk invoice QRIS.';el('pmBuyerEmail').focus();return}if(!data.telepon){el('pmTopupStatus').textContent='Isi nomor HP pembeli dulu untuk invoice QRIS.';el('pmBuyerPhone').focus();return}}
var kunci=JSON.stringify(data);if(!invoiceIdemPending[kunci])invoiceIdemPending[kunci]=Date.now()+'-'+Math.random().toString(36).slice(2);
data.idempotency_key=invoiceIdemPending[kunci];
if(tombol)tombol.disabled=true;
el('pmTopupStatus').textContent='Membuat invoice…';
try{var r=await apiPost('/api/web/topup',data);
if(r.ok){delete invoiceIdemPending[kunci];el('pmTopupStatus').innerHTML='Invoice <b>'+esc(r.data.ref)+'</b> dibuat. '+(r.data.metode==='qris'?'Scan QRIS di daftar invoice di bawah; kredit masuk otomatis setelah terkonfirmasi.':'Ikuti instruksi manual di daftar invoice di bawah.');await muatTopup();var kartu=document.querySelector('[data-cek-invoice="'+r.data.ref+'"]');if(kartu)kartu.closest('.pm-invoice').scrollIntoView({behavior:'smooth',block:'center'})}
else{el('pmTopupStatus').textContent=(r.data&&r.data.error)||'Invoice gagal dibuat.';await muatTopup()}
}catch(e){el('pmTopupStatus').textContent='Koneksi gagal saat membuat invoice. Klik tombol yang sama untuk mencoba dengan invoice yang sama, jangan buat nominal lain dulu.'}
if(tombol)tombol.disabled=false}
async function uploadProfil(jenis,file){if(!file)return;var r=await fetch('/api/web/profile/'+jenis,{method:'POST',headers:{'X-Pinmedia-Web':'1','Content-Type':file.type||'application/octet-stream'},credentials:'same-origin',body:file});
var d=await r.json();if(!r.ok){alert(d.error||'Upload profil gagal.');return}muatProfil();muat()}
el('pmAvatarFile').onchange=function(){uploadProfil('avatar',this.files[0]);this.value=''};
el('pmCoverFile').onchange=function(){uploadProfil('cover',this.files[0]);this.value=''};

fetch('/api/web/auth-config',{cache:'no-store',credentials:'same-origin'}).then(function(r){return r.json()}).then(function(d){
if(d.google){el('pmGoogle').style.display='flex';el('pmGoogleOff').style.display='none'}else{el('pmGoogle').style.display='none';el('pmGoogleOff').style.display='block'}
if(!d.otp_email)el('pmOtpToggle').textContent='Pakai email / OTP (segera hadir)';
if(d.turnstile_site_key)pasangTurnstile(d.turnstile_site_key);
}).catch(function(){/* tombol Google sudah diatur server-side */});
function ruteDariHash(awal){
var h=location.hash||'';
if(h.indexOf('#/admin/')===0){masukApp();if(el('pmModeSwitch').style.display==='flex'){setMode('admin');bukaAdmin(slugKeView(h.slice(8),true)||'ringkasan',true)}return}
var view=slugKeView(h.replace(/^#\\//,''));
if(view){masukApp();if(el('studio-web').classList.contains('pm-admin'))setMode('user');buka(view,true)}
else if(h==='#studio-web'){masukApp();buka('dashboard',true)}
else{keluarApp();document.title='PIN MEDIA AI — Studio Video & Gambar AI'}
}
window.addEventListener('hashchange',function(){ruteDariHash(false)});
window.addEventListener('popstate',function(){ruteDariHash(false)});
var q=new URLSearchParams(location.search);
if(q.get('pm_auth_error')){pesan(q.get('pm_auth_error'),7);var ae=el('pmAuthError');ae.textContent=q.get('pm_auth_error');ae.style.display='block';
q.delete('pm_auth_error');history.replaceState(null,'',location.pathname+(q.toString()?'?'+q.toString():'')+location.hash)}

/* ===== Dropdown custom PIN MEDIA =====
   Mengganti popup <select> native (abu-abu, font besar dari sistem
   HP/browser) di SEMUA menu dengan panel hitam/ivory/emas font
   kecil. <select> asli tetap jadi sumber nilai: .value, opsi yang
   diganti program (isiPilihan/innerHTML), disabled, dan event
   input/change berperilaku sama seperti sebelumnya. Dropdown yang
   dibuat belakangan (mis. status tiket Admin) ikut terpasang
   otomatis lewat MutationObserver. Aksesibel: tombol
   aria-haspopup=listbox, panel role=listbox/option, keyboard
   panah/Home/End/PageUp/PageDown/Esc/Tab + ketik huruf (typeahead),
   tutup saat klik luar/scroll halaman/ganti menu, panel membalik
   ke atas bila ruang bawah sempit. */
var ddTerbuka=null,ddHitung=0,ddBukaPada=0,ddLebarJendela=window.innerWidth;
function ddTutup(){if(!ddTerbuka)return;var w=ddTerbuka;ddTerbuka=null;w.classList.remove('buka','ke-atas');
var b=w.querySelector('.pm-dd-btn');if(b)b.setAttribute('aria-expanded','false')}
function ddLabelTeks(sel){var aria=sel.getAttribute('aria-label');if(aria)return aria.trim();
var lab=null;if(sel.id)lab=document.querySelector('label[for="'+sel.id+'"]');
if(!lab&&sel.closest)lab=sel.closest('label');
if(!lab)return '';
var teks='';[].forEach.call(lab.childNodes,function(n){if(n.nodeType===3)teks+=n.textContent});
return teks.replace(/\\s+/g,' ').trim()}
function ddSinkron(sel){var w=sel._pmDd;if(!w)return;
var btn=w.querySelector('.pm-dd-btn'),teks=w.querySelector('.pm-dd-teks'),list=w.querySelector('.pm-dd-list');
var opt=sel.options[sel.selectedIndex]||null;
teks.textContent=opt?opt.textContent:'—';
btn.disabled=!!sel.disabled||!sel.options.length;
if(btn.disabled&&ddTerbuka===w)ddTutup();
var sig=[].map.call(sel.options,function(o){return o.value+'\\u0001'+o.textContent+(o.disabled?'\\u0001d':'')}).join('\\u0002');
if(w._pmSig!==sig){w._pmSig=sig;
var fokusIdx=(list.contains(document.activeElement)&&document.activeElement.dataset)?+document.activeElement.dataset.indeks:-1;
list.innerHTML='';
[].forEach.call(sel.options,function(o,i){var b=document.createElement('button');
b.type='button';b.className='pm-dd-opsi';b.setAttribute('role','option');b.dataset.indeks=i;b.disabled=!!o.disabled;
var s=document.createElement('span');s.textContent=o.textContent;b.appendChild(s);
var c=document.createElement('span');c.className='pm-dd-cek';c.setAttribute('aria-hidden','true');c.textContent='✓';b.appendChild(c);
b.onclick=function(ev){ev.preventDefault();ev.stopPropagation();ddPilih(sel,i,true)};
list.appendChild(b)});
if(fokusIdx>=0&&w.classList.contains('buka')&&list.children[fokusIdx])list.children[fokusIdx].focus({preventScroll:true})}
[].forEach.call(list.children,function(b,i){var a=i===sel.selectedIndex;
b.classList.toggle('pilih',a);b.setAttribute('aria-selected',a?'true':'false')});
var lab=ddLabelTeks(sel);
btn.setAttribute('aria-label',(lab?lab+': ':'')+(opt?opt.textContent:'belum ada pilihan'));
if(lab)list.setAttribute('aria-label',lab)}
function ddPilih(sel,i,fokus){var o=sel.options[i];if(!o||o.disabled)return;
var berubah=sel.selectedIndex!==i;sel.selectedIndex=i;ddSinkron(sel);ddTutup();
if(berubah){sel.dispatchEvent(new Event('input',{bubbles:true}));
sel.dispatchEvent(new Event('change',{bubbles:true}))}
if(fokus&&sel._pmDd)sel._pmDd.querySelector('.pm-dd-btn').focus({preventScroll:true})}
function ddFokusOpsi(sel,i){var list=sel._pmDd.querySelector('.pm-dd-list');
var b=list.children[i];if(!b)return;b.focus({preventScroll:true});
list.scrollTop=Math.max(0,b.offsetTop-list.clientHeight/2+b.offsetHeight/2)}
function ddBuka(sel){var w=sel._pmDd;if(!w)return;ddSinkron(sel);
var btn=w.querySelector('.pm-dd-btn');if(btn.disabled)return;
if(ddTerbuka&&ddTerbuka!==w)ddTutup();
ddTerbuka=w;ddBukaPada=Date.now();w.classList.add('buka');btn.setAttribute('aria-expanded','true');
var rect=btn.getBoundingClientRect(),list=w.querySelector('.pm-dd-list');
var ruangBawah=Math.max(0,window.innerHeight-rect.bottom-12),ruangAtas=Math.max(0,rect.top-12);
var tinggiIdeal=Math.min(288,Math.max(120,list.scrollHeight||288));
var keAtas=ruangBawah<tinggiIdeal&&ruangAtas>ruangBawah;
w.classList.toggle('ke-atas',keAtas);
list.style.maxHeight=Math.max(120,Math.min(tinggiIdeal,keAtas?ruangAtas:ruangBawah))+'px';
var i=sel.selectedIndex;
if(i<0||!sel.options[i]||sel.options[i].disabled){i=-1;
for(var j=0;j<sel.options.length;j++){if(!sel.options[j].disabled){i=j;break}}}
if(i>=0)ddFokusOpsi(sel,i)}
function ddGeser(sel,dari,arah){var n=sel.options.length;if(!n)return;
var i=dari;for(var k=0;k<n;k++){i=(i+arah+n)%n;if(!sel.options[i].disabled){ddFokusOpsi(sel,i);return}}}
function ddPasang(sel){if(!sel||sel.multiple||sel._pmDd||sel.dataset.pmDd)return;sel.dataset.pmDd='1';
var w=document.createElement('span');w.className='pm-dd';
if(sel.style.width)w.style.width=sel.style.width;
if(sel.style.minWidth)w.style.minWidth=sel.style.minWidth;
if(sel.style.flex)w.style.flex=sel.style.flex;
var btn=document.createElement('button');btn.type='button';btn.className='pm-dd-btn';
btn.setAttribute('aria-haspopup','listbox');btn.setAttribute('aria-expanded','false');
var teks=document.createElement('span');teks.className='pm-dd-teks';btn.appendChild(teks);
var chev=document.createElement('span');chev.className='pm-dd-chev';chev.setAttribute('aria-hidden','true');
chev.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" focusable="false"><path d="m6 9 6 6 6-6"/></svg>';
btn.appendChild(chev);
var list=document.createElement('span');list.className='pm-dd-list';list.setAttribute('role','listbox');
list.id='pmDdList'+(++ddHitung);btn.setAttribute('aria-controls',list.id);
sel.parentNode.insertBefore(w,sel);w.appendChild(btn);w.appendChild(list);w.appendChild(sel);
sel.classList.add('pm-dd-native');sel.setAttribute('tabindex','-1');sel.setAttribute('aria-hidden','true');
sel._pmDd=w;
btn.onclick=function(ev){ev.preventDefault();ev.stopPropagation();if(btn.disabled)return;
if(w.classList.contains('buka'))ddTutup();else ddBuka(sel)};
btn.onkeydown=function(ev){if(ev.key==='ArrowDown'||ev.key==='ArrowUp'){ev.preventDefault();ddBuka(sel)}
else if(ev.key==='Escape'&&w.classList.contains('buka')){ev.preventDefault();ddTutup()}};
btn.addEventListener('focus',function(){ddSinkron(sel)});
var ketik='',ketikTimer=null;
list.onkeydown=function(ev){var kini=document.activeElement;
var idx=(kini&&kini.dataset)?+kini.dataset.indeks:sel.selectedIndex;
if(ev.key==='ArrowDown'){ev.preventDefault();ddGeser(sel,idx,1)}
else if(ev.key==='ArrowUp'){ev.preventDefault();ddGeser(sel,idx,-1)}
else if(ev.key==='Home'){ev.preventDefault();ddGeser(sel,-1,1)}
else if(ev.key==='End'){ev.preventDefault();ddGeser(sel,sel.options.length,-1)}
else if(ev.key==='PageDown'){ev.preventDefault();ddGeser(sel,Math.min(idx+9,sel.options.length-1),1)}
else if(ev.key==='PageUp'){ev.preventDefault();ddGeser(sel,Math.max(idx-9,0),-1)}
else if(ev.key==='Escape'){ev.preventDefault();ddTutup();btn.focus({preventScroll:true})}
else if(ev.key==='Tab'){ddTutup()}
else if(ev.key&&ev.key.length===1&&!ev.ctrlKey&&!ev.metaKey&&!ev.altKey){
ketik+=ev.key.toLowerCase();clearTimeout(ketikTimer);
ketikTimer=setTimeout(function(){ketik=''},650);
for(var j=0;j<sel.options.length;j++){var o=sel.options[(idx+1+j)%sel.options.length];
if(!o.disabled&&o.textContent.trim().toLowerCase().indexOf(ketik)===0){
ddFokusOpsi(sel,(idx+1+j)%sel.options.length);break}}}};
sel.addEventListener('change',function(){ddSinkron(sel)});
/* Nilai yang diubah program (sel.value= / selectedIndex=) langsung
   tersinkron ke tampilan custom, tanpa menunggu event. */
try{var proto=Object.getPrototypeOf(sel);
['value','selectedIndex'].forEach(function(prop){
var d=Object.getOwnPropertyDescriptor(proto,prop);if(!d||!d.set||!d.get)return;
Object.defineProperty(sel,prop,{configurable:true,enumerable:true,
get:function(){return d.get.call(sel)},
set:function(v){d.set.call(sel,v);ddSinkron(sel)}})})}catch(e){}
/* Opsi/disabled yang diganti program ikut tersinkron. */
if(window.MutationObserver)new MutationObserver(function(){ddSinkron(sel)})
.observe(sel,{childList:true,attributes:true,attributeFilter:['disabled']});
/* Klik teks label membuka dropdown custom, bukan select tersembunyi. */
var labels=[];
if(sel.id)labels=[].slice.call(document.querySelectorAll('label[for="'+sel.id+'"]'));
var induk=sel.closest?sel.closest('label'):null;
if(induk&&labels.indexOf(induk)<0)labels.push(induk);
labels.forEach(function(lab){lab.addEventListener('click',function(ev){
if(ev.target.closest&&ev.target.closest('.pm-dd'))return;
ev.preventDefault();btn.focus({preventScroll:true});if(!btn.disabled)ddBuka(sel)})});
ddSinkron(sel)}
function ddPasangSemua(){document.querySelectorAll('#studio-web select:not([data-pm-dd])')
.forEach(function(sel){ddPasang(sel)})}
ddPasangSemua();
if(window.MutationObserver){var ddJadwal=false;
new MutationObserver(function(){if(ddJadwal)return;ddJadwal=true;
setTimeout(function(){ddJadwal=false;ddPasangSemua();
if(ddTerbuka&&!document.contains(ddTerbuka))ddTutup()},0)})
.observe(el('studio-web'),{childList:true,subtree:true})}
document.addEventListener('mousedown',function(ev){
if(ddTerbuka&&!ddTerbuka.contains(ev.target))ddTutup()},true);
document.addEventListener('touchstart',function(ev){
if(ddTerbuka&&!ddTerbuka.contains(ev.target))ddTutup()},{capture:true,passive:true});
document.addEventListener('scroll',function(ev){
/* Scroll halaman (termasuk auto-scroll fokus/browser) tidak menutup
   dropdown selama tombolnya masih terlihat; panel mengikuti tombol
   dan arah buka dihitung ulang. Tutup hanya bila tombol keluar layar. */
if(!ddTerbuka||(ev.target&&ddTerbuka.contains(ev.target)))return;
var btn=ddTerbuka.querySelector('.pm-dd-btn'),rect=btn.getBoundingClientRect();
if(rect.bottom<0||rect.top>window.innerHeight){ddTutup();return}
var list=ddTerbuka.querySelector('.pm-dd-list');
var ruangBawah=Math.max(0,window.innerHeight-rect.bottom-12),ruangAtas=Math.max(0,rect.top-12);
var tinggiIdeal=Math.min(288,Math.max(120,list.scrollHeight||288));
var keAtas=ruangBawah<tinggiIdeal&&ruangAtas>ruangBawah;
ddTerbuka.classList.toggle('ke-atas',keAtas);
list.style.maxHeight=Math.max(120,Math.min(tinggiIdeal,keAtas?ruangAtas:ruangBawah))+'px'},true);
window.addEventListener('resize',function(){
/* URL bar HP yang muncul/hilang hanya mengubah tinggi: jangan tutup. */
if(window.innerWidth!==ddLebarJendela){ddLebarJendela=window.innerWidth;ddTutup()}});
window.addEventListener('hashchange',ddTutup);

muat();})();
</script>
"""
