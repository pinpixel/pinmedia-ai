#!/usr/bin/env python3
"""Dashboard web PIN MEDIA AI (simulasi final).

Sidebar seperti Muller dengan semua menu, tema hitam hangat +
gading + emas champagne. Fitur yang backend-nya belum siap di web
ditandai "Segera hadir" secara jujur dan tidak diklaim jalan:
Posting Karya, Auto Post, AI Editing, Remake Video, Motion Grafis
(upload web), Galeri Kreator, Video Downloader, Integrasi
Kalodata, Developer API.

Yang benar-benar jalan di web: login Google + OTP email
(tab Masuk/Daftar) + kode bot,
Studio Kreasi (generate Muller), Studio Karakter & Video Faceless
& Buat Prompt AI & Gudang Prompt (penyusun prompt -> Studio),
Riwayat, Aset Saya (hasil sukses), Kreator & Afiliasi (poin,
tukar, cair), Top up & Langganan (QRIS bila gateway aktif, selain
itu segera hadir/manual admin), Daftar Harga Model (katalog Muller standar x1,40 /
premium x1,30, auto-update). Tampilan user dan konsol admin
terpisah lewat pengalih Pengguna/Admin (khusus admin).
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
.pm-wrap:not(.pm-masuk) .pm-saldo,.pm-wrap:not(.pm-masuk) .pm-mode,.pm-wrap:not(.pm-masuk) .pm-bottom{display:none!important}
.pm-sub-masuk{display:none}
.pm-wrap.pm-masuk .pm-sub-masuk{display:block}
.pm-wrap.pm-masuk .pm-sub-tamu{display:none}
@media(max-width:760px){.pm-wrap{margin:24px 0 84px;border-radius:18px}.pm-top{padding:14px}.pm-saldo{font-size:.82rem}.pm-layout{flex-direction:column}.pm-side{display:none;flex:none;max-height:none;border-right:0;border-bottom:1px solid #2c2619}.pm-side.buka{display:flex}.pm-main{padding:18px 14px 28px;min-width:0}.pm-grid{grid-template-columns:1fr 1fr}.pm-wrap.pm-masuk:not(.pm-admin) .pm-bottom{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:80;gap:2px;padding:8px 8px calc(8px + env(safe-area-inset-bottom));background:rgba(12,10,8,.94);border-top:1px solid #2c2619;backdrop-filter:blur(10px)}.pm-bottom button{flex:1;border:0;background:transparent;color:#a89e8a;font:inherit;font-size:.68rem;font-weight:700;padding:6px 1px;border-radius:12px;cursor:pointer}.pm-bottom button.aktif{background:#c9a45c;color:#221a08}.pm-bottom span{display:block;font-size:1.15rem;margin-bottom:2px}}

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
.pm-dash-karya img,.pm-dash-karya video{width:100%;aspect-ratio:4/3;object-fit:cover;display:block;background:#201b13}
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
<button type="button" class="pm-credit-pill" id="pmCreditPill" title="Top up kredit"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> <b id="pmTopKredit">-</b> Kredit</button>
<button type="button" class="pm-top-avatar" id="pmTopAvatar" title="Profil Saya" aria-label="Buka Profil Saya">P</button>
</div>
<div class="pm-side-scrim" id="pmSideScrim" aria-hidden="true"></div>

<div id="pmLogin">
<div class="pm-auth">
<p style="font-family:monospace;font-size:.66rem;letter-spacing:.26em;color:#c9a45c;margin:0 0 8px">MASUK ATAU DAFTAR</p>
<h3>Selamat datang di studio.</h3>
<p class="pm-sub">Masuk pakai akun Google, atau kode OTP yang dikirim ke email kamu. Akun baru otomatis dibuat saat pertama masuk.</p>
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
<button id="pmOtpKirim" class="pm-btn">Kirim Kode OTP</button>
<div id="pmOtpKodeBox" style="display:none;flex-direction:column;gap:10px">
<input id="pmOtpKode" class="pm-input" inputmode="numeric" maxlength="6" autocomplete="one-time-code" placeholder="Kode OTP 6 angka" style="text-align:center;letter-spacing:.4em;font-size:1.2rem">
<button id="pmOtpVerifikasi" class="pm-btn">Verifikasi &amp; Masuk Studio</button>
<button id="pmOtpUlang" class="pm-btn2">Kirim ulang kode</button></div>
</div>
<p class="pm-sub" style="margin-top:14px;font-size:.88rem">Kode dikirim dari email resmi <b>noreply@pinmedia.biz.id</b>, berlaku 10 menit, sekali pakai.</p>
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
<div style="display:flex;align-items:center;gap:12px;padding:4px 8px 14px"><span class="pm-logo">PM</span><span><b style="font-family:Fraunces,Georgia,serif;font-size:1.13rem;letter-spacing:.02em">PIN MEDIA</b><small style="display:block;color:#a89e8a;font-size:.75rem">Studio AI · dashboard</small></span></div>
<div class="pm-card" style="background:#201b13;margin:0 0 6px">
<p style="margin:0;font-size:.75rem;color:#a89e8a"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Saldo kredit</p>
<p style="margin:4px 0 0;font-family:Fraunces,Georgia,serif;font-size:1.5rem"><span id="pmSideKredit">-</span> <small style="font-family:inherit;font-size:.9rem;color:#a89e8a">kredit</small></p>
<p style="margin:2px 0 0;font-size:.75rem;color:#a89e8a"><span id="pmSidePoin">-</span> poin</p>
<button class="pm-btn" data-goto="topup" style="width:100%;margin-top:12px;padding:9px 16px;border-radius:999px;font-size:.9rem">+ Top up kredit</button>
</div>
<h5>Workspace</h5>
<button class="pm-menu aktif" data-view="dashboard"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg> Dashboard</button>
<button class="pm-menu" data-view="studio"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/></svg> Studio Kreasi</button>
<button class="pm-menu" data-view="karakter"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M3.5 20c.6-3.2 2.8-5 5.5-5 1.1 0 2.1.3 3 1"/><path d="m14.5 13.5 5-5 2 2-5 5-2.6.6z"/></svg> Studio Karakter <span class="pm-badge">Baru</span></button>
<button class="pm-menu" data-view="riwayat"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg> Riwayat</button>
<button class="pm-menu" data-view="aset"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg> Aset Saya</button>
<button class="pm-menu" data-view="posting"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg> Posting Karya <span class="pm-badge">Segera</span></button>
<button class="pm-menu" data-view="autopost"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m17 3 3 3-3 3"/><path d="M20 6H8a4 4 0 0 0-4 4v1"/><path d="m7 21-3-3 3-3"/><path d="M4 18h12a4 4 0 0 0 4-4v-1"/></svg> Auto Post <span class="pm-badge">Segera</span></button>
<button class="pm-menu" data-view="editing"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M8.2 7.6 20 19M8.2 16.4 20 5"/></svg> AI Editing <span class="pm-badge">Segera</span></button>
<button class="pm-menu" data-view="prompt"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg> Buat Prompt AI</button>
<button class="pm-menu" data-view="faceless"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16v6c0 5-3.6 8.5-8 8.5S4 16 4 11z"/><circle cx="8.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><circle cx="15.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><path d="M9.5 15.5c.8.7 4.2.7 5 0"/></svg> Video Faceless</button>
<button class="pm-menu" data-view="remake"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 3v5h-5"/></svg> Remake Video <span class="pm-badge">Segera</span></button>
<button class="pm-menu" data-view="motion"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 9c3-5 6 5 9 0s6 5 9 0"/><path d="M3 16c3-5 6 5 9 0s6 5 9 0"/></svg> Motion Grafis <span class="pm-badge">Segera</span></button>
<button class="pm-menu" data-view="gudang"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 4a2 2 0 0 1 2-2h13v18H7a2 2 0 0 0-2 2z"/><path d="M5 20a2 2 0 0 1 2-2h13"/></svg> Gudang Prompt</button>
<button class="pm-menu" data-view="galeri"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg> Galeri Kreator <span class="pm-badge">Segera</span></button>
<h5>Akun</h5>
<button class="pm-menu" data-view="profil"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c1-4 4-6 7.5-6s6.5 2 7.5 6"/></svg> Profil Saya</button>
<button class="pm-menu" data-view="afiliasi"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Kreator &amp; Afiliasi</button>
<button class="pm-menu" data-view="topup"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg> Top up &amp; Langganan</button>
<button class="pm-menu" data-view="harga"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.1" fill="currentColor" stroke="none"/></svg> Daftar Harga Model</button>
<button class="pm-menu" data-view="downloader"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 4v11"/><path d="m6.5 10.5 5.5 5.5 5.5-5.5"/><path d="M4 21h16"/></svg> Video Downloader <span class="pm-badge">Segera</span></button>
<button class="pm-menu" data-view="kalodata"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 4h2l2.4 12.2A2 2 0 0 0 9.4 18h8.9a2 2 0 0 0 2-1.6L22 8H6"/><circle cx="10" cy="21" r="1"/><circle cx="18" cy="21" r="1"/></svg> Integrasi Kalodata <span class="pm-badge">Segera</span></button>
<button class="pm-menu" data-view="devapi"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m8 6-5 6 5 6M16 6l5 6-5 6"/></svg> Developer API <span class="pm-badge">Segera</span></button>
<div class="pm-profil" id="pmSideProfil" role="button" tabindex="0" title="Buka halaman Profil Saya" style="cursor:pointer"><span class="pm-avatar" id="pmSideAvatar">P</span><span style="min-width:0"><b id="pmProfilNama">Kreator PIN MEDIA</b><br><span id="pmProfilEmail" style="font-size:.75rem"></span></span></div>
<a class="pm-menu" href="#beranda" data-ke-landing style="text-decoration:none"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 12H5"/><path d="m11 6-6 6 6 6"/></svg> Kembali ke landing</a>
<button class="pm-menu" id="pmKeluar"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 21H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h7"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/></svg> Log out</button>
</nav>

<div class="pm-main">
<div data-panel="dashboard" data-page="dashboard" role="region" aria-label="Halaman Dashboard">
<div class="pm-dash-hero"><div style="display:flex;flex-wrap:wrap;gap:12px;align-items:flex-start;justify-content:space-between">
<div><p class="pm-dash-kicker">Dashboard Kreator</p><h3>Selamat datang kembali<span id="pmSapaNama"></span></h3>
<p class="pm-sub" style="max-width:36em">Semua alat kreasi dan katalog model ada di sini. Kredit khusus generate, poin dari referral &amp; karya — 1 kredit = Rp1, 1 poin = Rp1.</p></div>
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
<div class="pm-quick" aria-label="Aksi cepat dashboard"><button type="button" data-goto="studio"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/><path d="m10.5 13.2 4 2.3-4 2.3z"/></svg></span><span><b>Buat Video</b><br><small>Video AI dari prompt</small></span></button><button type="button" data-goto="studio"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg></span><span><b>Buat Gambar</b><br><small>Gambar AI berkualitas</small></span></button><button type="button" data-goto="karakter"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M3.5 20c.6-3.2 2.8-5 5.5-5 1.1 0 2.1.3 3 1"/><path d="m14.5 13.5 5-5 2 2-5 5-2.6.6z"/></svg></span><span><b>Karakter AI</b><br><small>Wajah konsisten</small></span></button><button type="button" data-goto="prompt"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg></span><span><b>Prompt AI</b><br><small>Ide jadi prompt siap</small></span></button><button type="button" data-goto="faceless"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16v6c0 5-3.6 8.5-8 8.5S4 16 4 11z"/><circle cx="8.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><circle cx="15.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><path d="M9.5 15.5c.8.7 4.2.7 5 0"/></svg></span><span><b>Video Faceless</b><br><small>Konten tanpa wajah</small></span></button><button type="button" data-goto="motion"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 9c3-5 6 5 9 0s6 5 9 0"/><path d="M3 16c3-5 6 5 9 0s6 5 9 0"/></svg></span><span><b>Motion Grafis</b><br><small>Gerak & animasi teks</small></span></button><button type="button" data-goto="aset"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg></span><span><b>Aset Saya</b><br><small>Hasil siap unduh</small></span></button><button type="button" data-goto="topup"><span class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg></span><span><b>Top Up</b><br><small>Isi kredit studio</small></span></button></div>
<div class="pm-card">
<h4 style="margin:0 0 12px"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg> Buat karya baru</h4>
<textarea id="pmCepatPrompt" class="pm-input" rows="2" placeholder="Jelaskan karya yang mau dibuat…" aria-label="Tulis prompt untuk karya baru"></textarea>
<div class="pm-row" style="margin-bottom:0"><button class="pm-btn" id="pmCepatBuat">Buat sekarang</button><span style="color:#a89e8a;font-size:.9rem">Prompt terbawa ke Studio Kreasi, harga model terlihat sebelum generate.</span></div>
</div>
<div class="pm-section-head"><div><h4><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m3 17 6-6 4 4 8-8"/><path d="M15 7h6v6"/></svg> Model populer</h4><p>Model pilihan dengan ikon brand asli dan harga kredit transparan.</p></div><button class="pm-link" data-goto="harga" style="background:none;border:0;cursor:pointer;font:inherit">Semua model</button></div>
<div class="pm-grid" id="pmDashPopuler" style="margin-top:12px"><p class="pm-sub">Memuat model…</p></div>
<div class="pm-section-head"><div><h4><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg> Semua alat</h4><p>Fitur kreasi, akun, dan katalog dalam satu studio.</p></div></div>
<div class="pm-grid"><button class="pm-model" data-goto="studio" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/></svg></span><br><b>Studio Kreasi</b><br><small style="color:#a89e8a">Generate video & gambar</small></button><button class="pm-model" data-goto="karakter" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M3.5 20c.6-3.2 2.8-5 5.5-5 1.1 0 2.1.3 3 1"/><path d="m14.5 13.5 5-5 2 2-5 5-2.6.6z"/></svg></span><br><b>Studio Karakter</b><br><small style="color:#a89e8a">Karakter konsisten</small></button><button class="pm-model" data-goto="prompt" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg></span><br><b>Buat Prompt AI</b><br><small style="color:#a89e8a">Ide jadi prompt siap</small></button><button class="pm-model" data-goto="faceless" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16v6c0 5-3.6 8.5-8 8.5S4 16 4 11z"/><circle cx="8.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><circle cx="15.5" cy="10.5" r="1" fill="currentColor" stroke="none"/><path d="M9.5 15.5c.8.7 4.2.7 5 0"/></svg></span><br><b>Video Faceless</b><br><small style="color:#a89e8a">Konten tanpa wajah</small></button><button class="pm-model" data-goto="gudang" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 4a2 2 0 0 1 2-2h13v18H7a2 2 0 0 0-2 2z"/><path d="M5 20a2 2 0 0 1 2-2h13"/></svg></span><br><b>Gudang Prompt</b><br><small style="color:#a89e8a">Prompt siap pakai</small></button><button class="pm-model" data-goto="riwayat" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg></span><br><b>Riwayat</b><br><small style="color:#a89e8a">Semua generate kamu</small></button><button class="pm-model" data-goto="aset" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 19V6a2 2 0 0 1 2-2h4l2 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg></span><br><b>Aset Saya</b><br><small style="color:#a89e8a">Hasil siap unduh</small></button><button class="pm-model" data-goto="afiliasi" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg></span><br><b>Kreator & Afiliasi</b><br><small style="color:#a89e8a">Poin & referral</small></button><button class="pm-model" data-goto="topup" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M13 2.5 4.5 13.5H11L9.5 21.5 19 10h-6.5z"/></svg></span><br><b>Top up & Langganan</b><br><small style="color:#a89e8a">Isi kredit & paket</small></button><button class="pm-model" data-goto="harga" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.1" fill="currentColor" stroke="none"/></svg></span><br><b>Daftar Harga Model</b><br><small style="color:#a89e8a">Harga semua model</small></button><button class="pm-model" data-goto="galeri" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg></span><br><b>Galeri Kreator</b><br><small style="color:#a89e8a">Karya kreator lain</small></button><button class="pm-model" data-goto="devapi" style="text-align:left"><span style="font-size:1.2rem"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m8 6-5 6 5 6M16 6l5 6-5 6"/></svg></span><br><b>Developer API</b><br><small style="color:#a89e8a">API untuk developer</small></button></div>

<div class="pm-promo">
<p class="pm-dash-kicker">Promo Paket Bulanan</p>
<h4>Kredit lebih banyak untuk kreator aktif</h4>
<p>Paket bulanan segera hadir. Top up kredit tetap bisa dipakai tanpa langganan wajib — 1 kredit = Rp1.</p>
<div class="pm-paket">
<button type="button" data-goto="topup"><span><small>Standar</small><b>Rp75.000</b><span>75.750 kredit / bulan</span></span><span>›</span></button>
<button type="button" class="populer" data-goto="topup"><span><small>Pro · Populer</small><b>Rp299.000</b><span>308.000 kredit / bulan</span></span><span>›</span></button>
<button type="button" data-goto="topup"><span><small>Ultra</small><b>Rp500.000</b><span>530.000 kredit / bulan</span></span><span>›</span></button>
</div>
<div class="pm-row" style="margin-bottom:0"><button type="button" class="pm-btn" data-goto="topup">Lihat Top Up &amp; Paket</button><span style="color:#a89e8a;font-size:.88rem">QRIS otomatis segera hadir; saat ini top up lewat admin.</span></div>
</div>
<div class="pm-dash-bawah">
<div><div style="display:flex;align-items:center;justify-content:space-between"><h4 style="margin:0"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg> Karya terbarumu</h4><button class="pm-link" data-goto="aset" style="background:none;border:0;cursor:pointer;font:inherit">Lihat semua aset</button></div><div id="pmDashKaryaList" style="margin-top:12px">Memuat...</div></div>
<div><div style="display:flex;align-items:center;justify-content:space-between"><h4 style="margin:0"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg> Aktivitas terakhir</h4><button class="pm-link" data-goto="riwayat" style="background:none;border:0;cursor:pointer;font:inherit">Lihat riwayat</button></div><div id="pmDashAktivitas" class="pm-dash-aktivitas" style="margin-top:12px">Memuat...</div></div>
</div>
</div>

<div data-panel="studio" data-page="studio-kreasi" role="region" aria-label="Halaman Studio Kreasi" style="display:none">
<h3>Studio Kreasi</h3>
<p class="pm-sub">1 Pilih model, 2 tulis prompt, 3 generate. Kredit terpotong saat mulai dan kembali otomatis bila gagal.</p>
<div id="pmModels" class="pm-grid"></div>
<textarea id="pmPrompt" class="pm-input" rows="4" maxlength="1000" placeholder="Deskripsikan gambar/video yang ingin dibuat..."></textarea>
<div class="pm-row">
<select id="pmRasio" class="pm-input" style="width:auto"><option>9:16</option><option>16:9</option><option>1:1</option></select>
<span id="pmBiaya" style="font-family:monospace"></span>
<button id="pmGen" class="pm-btn" style="margin-left:auto">Generate</button></div>
<p id="pmStatus" style="line-height:1.6"></p>
<div id="pmHasil" class="pm-hasil">Hasil generate tampil di sini.</div>
</div>

<div data-panel="karakter" data-page="studio-karakter" role="region" aria-label="Halaman Studio Karakter" style="display:none">
<h3>Studio Karakter</h3>
<p class="pm-sub">Susun karaktermu, lalu generate sebagai gambar di Studio Kreasi.</p>
<div style="display:flex;flex-direction:column;gap:10px;max-width:520px">
<input id="pmKarNama" class="pm-input" maxlength="80" placeholder="Nama / peran karakter (mis. barista muda)">
<input id="pmKarCiri" class="pm-input" maxlength="200" placeholder="Ciri khas (rambut, pakaian, ekspresi)">
<input id="pmKarSuasana" class="pm-input" maxlength="200" placeholder="Suasana / latar (kafe hangat, cahaya sore)">
<button class="pm-btn" id="pmKarBuat">Buat Karakter di Studio</button></div>
</div>

<div data-panel="riwayat" data-page="riwayat" role="region" aria-label="Halaman Riwayat" style="display:none">
<h3>Riwayat</h3><p class="pm-sub">Semua generate web kamu, terbaru di atas.</p>
<div id="pmRiwayat">Memuat...</div>
</div>

<div data-panel="aset" data-page="aset-saya" role="region" aria-label="Halaman Aset Saya" style="display:none">
<h3>Aset Saya</h3><p class="pm-sub">Hasil generate yang berhasil, siap dibuka dan diunduh.</p>
<div id="pmAset">Memuat...</div>
</div>

<div data-panel="posting" data-page="posting-karya" role="region" aria-label="Halaman Posting Karya" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg></div><h3>Posting Karya</h3><p class="pm-sub">Segera hadir. Publikasi karya ke Galeri Kreator belum aktif di web; hasilmu tetap aman di Aset Saya.</p></div></div>
<div data-panel="autopost" data-page="auto-post" role="region" aria-label="Halaman Auto Post" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m17 3 3 3-3 3"/><path d="M20 6H8a4 4 0 0 0-4 4v1"/><path d="m7 21-3-3 3-3"/><path d="M4 18h12a4 4 0 0 0 4-4v-1"/></svg></div><h3>Auto Post</h3><p class="pm-sub">Segera hadir. Penjadwalan posting otomatis belum aktif.</p></div></div>
<div data-panel="editing" data-page="ai-editing" role="region" aria-label="Halaman Ai Editing" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M8.2 7.6 20 19M8.2 16.4 20 5"/></svg></div><h3>AI Editing</h3><p class="pm-sub">Segera hadir. Editing video berbasis AI belum aktif di web.</p></div></div>

<div data-panel="prompt" data-page="buat-prompt-ai" role="region" aria-label="Halaman Buat Prompt Ai" style="display:none">
<h3>Buat Prompt AI</h3>
<p class="pm-sub">Alat bantu lokal: isi subjek, gaya, dan suasana — prompt rapi disusun untukmu, lalu dipakai di Studio.</p>
<div style="display:flex;flex-direction:column;gap:10px;max-width:520px">
<input id="pmPrSubjek" class="pm-input" maxlength="200" placeholder="Subjek (mis. kucing oren memakai jas)">
<input id="pmPrGaya" class="pm-input" maxlength="120" placeholder="Gaya (sinematik, anime, foto produk)">
<input id="pmPrSuasana" class="pm-input" maxlength="200" placeholder="Suasana / detail (cahaya emas, latar kota)">
<button class="pm-btn" id="pmPrBuat">Susun &amp; Pakai di Studio</button></div>
</div>

<div data-panel="faceless" data-page="video-faceless" role="region" aria-label="Halaman Video Faceless" style="display:none">
<h3>Video Faceless</h3>
<p class="pm-sub">Tulis topik/naskah pendek, kami susun prompt video tanpa wajah untuk Studio Kreasi.</p>
<div style="display:flex;flex-direction:column;gap:10px;max-width:520px">
<textarea id="pmFlTopik" class="pm-input" rows="3" maxlength="500" placeholder="Topik atau naskah (mis. 3 fakta unik tentang kopi)"></textarea>
<button class="pm-btn" id="pmFlBuat">Buat Prompt Video di Studio</button></div>
</div>

<div data-panel="remake" data-page="remake-video" role="region" aria-label="Halaman Remake Video" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 3v5h-5"/></svg></div><h3>Remake Video</h3><p class="pm-sub">Segera hadir. Upload video referensi untuk dibuat ulang belum aktif di web.</p></div></div>
<div data-panel="motion" data-page="motion-grafis" role="region" aria-label="Halaman Motion Grafis" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 9c3-5 6 5 9 0s6 5 9 0"/><path d="M3 16c3-5 6 5 9 0s6 5 9 0"/></svg></div><h3>Motion Grafis</h3><p class="pm-sub">Segera hadir di web. Motion control foto + video referensi saat ini lewat bot Telegram.</p></div></div>

<div data-panel="gudang" data-page="gudang-prompt" role="region" aria-label="Halaman Gudang Prompt" style="display:none">
<h3>Gudang Prompt</h3><p class="pm-sub">Prompt siap pakai. Klik untuk mengisi Studio Kreasi.</p>
<div id="pmGudang" class="pm-grid"></div>
</div>

<div data-panel="galeri" data-page="galeri-kreator" role="region" aria-label="Halaman Galeri Kreator" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m12 3.5 2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/></svg></div><h3>Galeri Kreator</h3><p class="pm-sub">Segera hadir. Galeri publik karya kreator belum aktif.</p></div></div>

<div data-panel="afiliasi" data-page="kreator-afiliasi" role="region" aria-label="Halaman Kreator Afiliasi" style="display:none">
<h3>Kreator &amp; Afiliasi</h3>
<p class="pm-sub"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4"/></svg> Saldo poin <b id="pmPoinSaldo">-</b> (1 poin = Rp1) • <svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="7" width="18" height="10" rx="2"/><circle cx="12" cy="12" r="2.6"/></svg> Kredit <b id="pmPoinKredit">-</b><br>
Poin dari referral 10% top up rujukan &amp; generate berhasil. Tukar ke kredit 1:1, atau cairkan ke rupiah mulai Rp50.000. Link afiliasi pribadi saat ini lewat bot Telegram.</p>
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
<p class="pm-sub">1 kredit = Rp1, tanpa langganan wajib. Paket langganan bulanan segera hadir.</p>
<p id="pmQrisInfo" style="line-height:1.65">Top up QRIS <b>segera hadir</b> — pembayaran otomatis sedang disiapkan. Untuk sekarang isi kredit lewat admin PIN MEDIA.</p>
<div id="pmTopupBtns" style="display:none;gap:10px;flex-wrap:wrap"></div>
<p id="pmTopupStatus" style="line-height:1.6"></p>
</div>

<div data-panel="harga" data-page="daftar-harga-model" role="region" aria-label="Halaman Daftar Harga Model" style="display:none">
<h3>Daftar Harga Model</h3>
<p class="pm-sub">Harga mengikuti katalog model terbaru dan diperbarui otomatis. 1 kredit = Rp1. Model yang bisa digenerate langsung di web ditandai di Studio Kreasi; model lain lewat bot.</p>
<div id="pmHarga">Memuat...</div>
</div>

<div data-panel="downloader" data-page="video-downloader" role="region" aria-label="Halaman Video Downloader" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 4v11"/><path d="m6.5 10.5 5.5 5.5 5.5-5.5"/><path d="M4 21h16"/></svg></div><h3>Video Downloader</h3><p class="pm-sub">Segera hadir di web. Unduh video saat ini lewat bot Telegram.</p></div></div>
<div data-panel="kalodata" data-page="integrasi-kalodata" role="region" aria-label="Halaman Integrasi Kalodata" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 4h2l2.4 12.2A2 2 0 0 0 9.4 18h8.9a2 2 0 0 0 2-1.6L22 8H6"/><circle cx="10" cy="21" r="1"/><circle cx="18" cy="21" r="1"/></svg></div><h3>Integrasi Kalodata</h3><p class="pm-sub">Segera hadir. Integrasi data produk Kalodata belum aktif.</p></div></div>
<div data-panel="devapi" data-page="developer-api" role="region" aria-label="Halaman Developer Api" style="display:none"><div class="pm-card pm-segera"><div class="pm-ikon"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="m8 6-5 6 5 6M16 6l5 6-5 6"/></svg></div><h3>Developer API</h3><p class="pm-sub">Segera hadir. Kunci API untuk developer belum dibuka; generate saat ini lewat web dan bot.</p></div></div>

<div data-panel="profil" data-page="profil" role="region" aria-label="Halaman Profil Saya" style="display:none">
<div class="pm-prof">
<div class="pm-prof-cover"><img src="/hero-cine.webp" alt="" aria-hidden="true"><b>PIN MEDIA AI STUDIO</b><span>PIN MEDIA AI</span></div>
<div class="pm-prof-head">
<div class="pm-prof-avatar"><span id="pmProfilPageAvatar">P</span><span class="pm-prof-cam" aria-hidden="true"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/></svg></span></div>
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
<button type="button" data-prof-filter="gambar"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg> Gambar</button>
</div>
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
<button type="button" data-bottom="dashboard" class="aktif"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/></svg></span>Dashboard</button>
<button type="button" data-bottom="studio"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M11 3.5 12.6 8.4 17.5 10l-4.9 1.6L11 16.5 9.4 11.6 4.5 10l4.9-1.6z"/><path d="M18.5 14.5l.9 2.6 2.6.9-2.6.9-.9 2.6-.9-2.6-2.6-.9 2.6-.9z"/></svg></span>Studio</button>
<button type="button" data-bottom="aset"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg></span>Aset</button>
<button type="button" data-bottom="topup"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 7V6a2 2 0 0 1 2-2h14v3"/><path d="M3 7v11a2 2 0 0 0 2 2h16v-9H5a2 2 0 0 1-2-2z"/><circle cx="16.5" cy="15.5" r="1" fill="currentColor" stroke="none"/></svg></span>Top up</button>
<button type="button" data-bottom="afiliasi"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.7-3.4 3.2-5 6.5-5s5.8 1.6 6.5 5"/><path d="M16 4.7a3.5 3.5 0 0 1 0 6.6M18.5 15.3c1.7.7 2.7 2.2 3 4.7"/></svg></span>Referral</button>
<button type="button" id="pmBottomMenu"><span><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16"/></svg></span>Menu</button></nav>
<div id="pmAdminConsole">
<div class="pm-layout">
<nav class="pm-side" aria-label="Menu admin">
<h5>KONSOL ADMIN</h5>
<button class="pm-menu aktif" data-admin-view="ringkasan"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 20v-9M10 20V4M16 20v-7M3 21h18"/></svg> Ringkasan</button>
<button class="pm-menu" data-admin-view="order"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 3h12v18l-2-1.5L14 21l-2-1.5L10 21l-2-1.5L6 21z"/><path d="M9 8h6M9 12h6"/></svg> Order &amp; Pembayaran</button>
<button class="pm-menu" data-admin-view="pencairan"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="7" width="18" height="10" rx="2"/><circle cx="12" cy="12" r="2.6"/></svg> Pencairan Poin <span class="pm-badge" id="pmAdminCairBadge"></span></button>
<button class="pm-menu" data-admin-view="harga"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M3 3h8l10 10-8 8L3 11z"/><circle cx="7.5" cy="7.5" r="1.1" fill="currentColor" stroke="none"/></svg> Harga &amp; Margin</button>
<button class="pm-menu" data-admin-view="pengguna"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.7-3.4 3.2-5 6.5-5s5.8 1.6 6.5 5"/><path d="M16 4.7a3.5 3.5 0 0 1 0 6.6M18.5 15.3c1.7.7 2.7 2.2 3 4.7"/></svg> Pengguna</button>
<div class="pm-profil"><b>Konsol admin</b><br>PIN MEDIA AI</div>
</nav>
<div class="pm-main">
<div data-admin-panel="ringkasan" data-page="admin/ringkasan" role="region" aria-label="Halaman Admin Ringkasan"><h3>Ringkasan</h3><p class="pm-sub">Angka dari data asli web + bot.</p><div id="pmAdminRingkasan">Memuat...</div></div>
<div data-admin-panel="order" data-page="admin/order-pembayaran" role="region" aria-label="Halaman Admin Order Pembayaran" style="display:none"><h3>Order &amp; Pembayaran</h3><p class="pm-sub">Order generate terbaru dan invoice top up.</p><div id="pmAdminOrder">Memuat...</div></div>
<div data-admin-panel="pencairan" data-page="admin/pencairan-poin" role="region" aria-label="Halaman Admin Pencairan Poin" style="display:none"><h3>Pencairan Poin</h3><p class="pm-sub">Putuskan pengajuan cair: dibayar atau ditolak (poin kembali).</p><div id="pmAdminPencairan">Memuat...</div></div>
<div data-admin-panel="harga" data-page="admin/harga-margin" role="region" aria-label="Halaman Admin Harga Margin" style="display:none"><h3>Harga &amp; Margin</h3><p class="pm-sub">Biaya supplier internal + margin layanan, diperbarui otomatis. Hanya tampil di konsol admin.</p><div id="pmAdminHarga">Memuat...</div></div>
<div data-admin-panel="pengguna" data-page="admin/pengguna" role="region" aria-label="Halaman Admin Pengguna" style="display:none"><h3>Pengguna</h3><p class="pm-sub">Akun web terdaftar dan saldo teratas.</p><div id="pmAdminPengguna">Memuat...</div></div>
</div></div></div>
<p id="pmPesan" style="padding:0 20px 16px;line-height:1.6;margin:0"></p></section>
<script>
(function(){var H={'Content-Type':'application/json','X-Pinmedia-Web':'1'},modelPilih=null,hargaPilih=0,modelsWeb=[];
function el(id){return document.getElementById(id)}
function pesan(t){el('pmPesan').textContent=t||''}
function fmt(n){return Number(n).toLocaleString('id-ID')}
function esc(t){return String(t==null?'':t).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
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
var HALAMAN={dashboard:['dashboard','Dashboard'],studio:['studio-kreasi','Studio Kreasi'],karakter:['studio-karakter','Studio Karakter'],riwayat:['riwayat','Riwayat'],aset:['aset-saya','Aset Saya'],posting:['posting-karya','Posting Karya'],autopost:['auto-post','Auto Post'],editing:['ai-editing','AI Editing'],prompt:['buat-prompt-ai','Buat Prompt AI'],faceless:['video-faceless','Video Faceless'],remake:['remake-video','Remake Video'],motion:['motion-grafis','Motion Grafis'],gudang:['gudang-prompt','Gudang Prompt'],galeri:['galeri-kreator','Galeri Kreator'],afiliasi:['kreator-afiliasi','Kreator & Afiliasi'],topup:['top-up-langganan','Top up & Langganan'],harga:['daftar-harga-model','Daftar Harga Model'],downloader:['video-downloader','Video Downloader'],kalodata:['integrasi-kalodata','Integrasi Kalodata'],devapi:['developer-api','Developer API'],profil:['profil','Profil Saya']};
var HALAMAN_ADMIN={ringkasan:['ringkasan','Ringkasan Admin'],order:['order-pembayaran','Order & Pembayaran'],pencairan:['pencairan-poin','Pencairan Poin'],harga:['harga-margin','Harga & Margin'],pengguna:['pengguna','Pengguna']};
function slugKeView(slug,admin){var m=admin?HALAMAN_ADMIN:HALAMAN;for(var k in m)if(m[k][0]===slug)return k;return null}
function setHash(hash){if(location.hash!==hash)history.pushState(null,'',hash)}
var scrollHalaman={},halamanAktif=null;
function masukApp(){document.body.classList.add('pm-app')}
function keluarApp(){document.body.classList.remove('pm-app');tutupDrawer()}
function mainAktif(){return document.querySelector(el('studio-web').classList.contains('pm-admin')?'#pmAdminConsole .pm-main':'#pmStudio .pm-main')}
function simpanScroll(){var mn=mainAktif();if(mn&&halamanAktif)scrollHalaman[halamanAktif]=mn.scrollTop}
function pulihkanScroll(kunci){var mn=mainAktif();if(mn)mn.scrollTop=scrollHalaman[kunci]||0}
function tutupDrawer(){document.querySelectorAll('.pm-side').forEach(function(x){x.classList.remove('buka')});var s=el('pmSideScrim');if(s)s.classList.remove('buka');var b=el('pmAppBurger');if(b)b.setAttribute('aria-expanded','false')}
function bukaDrawer(){var side=document.querySelector(el('studio-web').classList.contains('pm-admin')?'#pmAdminConsole .pm-side':'#pmStudio .pm-side');if(!side)return;var buka=!side.classList.contains('buka');tutupDrawer();if(buka){side.classList.add('buka');el('pmSideScrim').classList.add('buka');el('pmAppBurger').setAttribute('aria-expanded','true')}}
function buka(view,lewatiHash){
if(!HALAMAN[view])view='dashboard';
masukApp();simpanScroll();halamanAktif='user:'+view;el('pmPageTitle').textContent=HALAMAN[view][1];
if(!lewatiHash)setHash('#/'+HALAMAN[view][0]);
document.title=HALAMAN[view][1]+' — PIN MEDIA AI';
document.querySelectorAll('.pm-menu[data-view]').forEach(function(b){var a=b.dataset.view===view;b.classList.toggle('aktif',a);if(a)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
document.querySelectorAll('[data-panel]').forEach(function(p){var a=p.dataset.panel===view;p.style.display=a?'block':'none';p.setAttribute('aria-hidden',a?'false':'true')});
document.querySelectorAll('[data-bottom]').forEach(function(b){var a=b.dataset.bottom===view;b.classList.toggle('aktif',a);if(a)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
tutupDrawer();pulihkanScroll(halamanAktif);
if(view==='dashboard')muatDashboard();
if(view==='riwayat')riwayat();
if(view==='aset')muatAset();
if(view==='afiliasi'||view==='topup')muatPoin();
if(view==='harga')muatHarga();
if(view==='profil')muatProfil();
}
document.querySelectorAll('.pm-menu[data-view]').forEach(function(b){b.onclick=function(){buka(b.dataset.view)}});
document.querySelectorAll('[data-goto]').forEach(function(b){b.onclick=function(){buka(b.dataset.goto)}});
document.querySelectorAll('[data-bottom]').forEach(function(b){b.onclick=function(){buka(b.dataset.bottom)}});
el('pmCepatBuat').onclick=function(){el('pmPrompt').value=el('pmCepatPrompt').value;buka('studio');el('pmPrompt').focus()};
el('pmBottomMenu').onclick=bukaDrawer;
el('pmAppBurger').onclick=bukaDrawer;
el('pmSideScrim').onclick=tutupDrawer;
el('pmCreditPill').onclick=function(){buka('topup')};
el('pmTopAvatar').onclick=function(){buka('profil')};
document.addEventListener('keydown',function(e){if(e.key==='Escape')tutupDrawer()});
function keStudio(prompt,jenis){
el('pmPrompt').value=prompt;
var cocok=modelsWeb.filter(function(m){return m.jenis===jenis})[0]||modelsWeb[0];
if(cocok){modelPilih=cocok.key;hargaPilih=cocok.harga;
document.querySelectorAll('.pmModel').forEach(function(x){x.classList.toggle('pilih',x.dataset.k===cocok.key)});
el('pmBiaya').textContent='Biaya '+fmt(hargaPilih)+' kredit';}
buka('studio');el('pmPrompt').focus();
}
async function muat(coba){try{var r=await fetch('/api/web/me',{cache:'no-store',credentials:'same-origin'});if(!r.ok){if(new URLSearchParams(location.search).get('pm_auth')==='ok'&&(coba||0)<4){setTimeout(function(){muat((coba||0)+1)},700)}else{el('studio-web').classList.remove('pm-masuk','pm-admin');document.body.classList.remove('pm-masuk');document.body.classList.add('pm-tamu')}return}var d=await r.json();
el('studio-web').classList.add('pm-masuk');el('studio-web').classList.remove('pm-admin');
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
if(d.is_admin)el('pmModeSwitch').style.display='flex';
try{var pp=sessionStorage.getItem('pm_prompt');if(pp){el('pmPrompt').value=pp;sessionStorage.removeItem('pm_prompt');}}catch(e){}
el('pmSaldo').textContent=fmt(d.saldo);el('pmPoin').textContent=fmt(d.poin||0);el('pmTopKredit').textContent=fmt(d.saldo);el('pmTopAvatar').textContent=(d.nama||d.email||'P').trim().charAt(0).toUpperCase();el('pmSideKredit').textContent=fmt(d.saldo);el('pmSidePoin').textContent=fmt(d.poin||0);el('pmSideAvatar').textContent=(d.nama||d.email||'P').trim().charAt(0).toUpperCase();
el('pmDashKredit').textContent=fmt(d.saldo);el('pmDashPoin').textContent=fmt(d.poin||0);
var m=await (await fetch('/api/web/models')).json();modelsWeb=m.models;
el('pmModels').innerHTML=m.models.map(function(x,i){return '<button data-k="'+esc(x.key)+'" data-h="'+x.harga+'" class="pmModel pm-model'+(i===0?' pilih':'')+'">'+ikonModel(x.nama)+'<b>'+esc(x.nama)+'</b><br><small>'+esc(x.jenis)+' · '+fmt(x.harga)+' kredit</small></button>'}).join('');
if(m.models.length){modelPilih=m.models[0].key;hargaPilih=m.models[0].harga;el('pmBiaya').textContent='Biaya '+fmt(hargaPilih)+' kredit';}
document.querySelectorAll('.pmModel').forEach(function(b){b.onclick=function(){modelPilih=b.dataset.k;hargaPilih=+b.dataset.h;
document.querySelectorAll('.pmModel').forEach(function(x){x.classList.remove('pilih')});b.classList.add('pilih');
el('pmBiaya').textContent='Biaya '+fmt(hargaPilih)+' kredit';};});
var populer=m.models.slice(0,8),totalModel=m.models.length;
try{var kc=await (await fetch('/api/web/catalog')).json();var semua=kc.models||[];totalModel=semua.length||totalModel;
var namaPopuler={m_kling3:'Kling 3.0',m_seed25:'Seedance 2.5',m_veolite:'Veo 3.1 Lite',g_nbp:'Nano Banana Pro',m_omni:'Omni Flash',g_gpt26:'GPT Image 2.6',m_wan:'Wan 3.0',g_sd55:'Seedream 5.5'};
var pilihan=Object.keys(namaPopuler).map(function(k){var x=semua.filter(function(y){return y.key===k})[0];if(x)x.nama=namaPopuler[k];return x}).filter(Boolean);
if(pilihan.length)populer=pilihan;}catch(e){}
el('pmDashModel').textContent=fmt(totalModel);
el('pmDashBadge').textContent=fmt(totalModel)+' model · katalog PIN MEDIA';
el('pmDashPopuler').innerHTML=populer.map(function(x){return '<div class="pm-card pm-dash-model">'+ikonModel(x.nama)+'<b>'+esc(x.nama)+'</b><div class="pm-model-meta"><span class="pm-model-jenis">'+esc(x.jenis)+(x.durasi?' · '+x.durasi+' dtk':'')+'</span><span class="pm-model-harga">'+fmt(x.harga)+' <small>kredit</small></span></div><button class="pm-btn2 pmPopulerPakai" data-k="'+esc(x.key)+'" data-web="'+(x.web===false?'0':'1')+'">'+(x.web===false?'Lihat harga · lewat bot':'Pakai model')+'</button></div>'}).join('');
document.querySelectorAll('.pmPopulerPakai').forEach(function(b){b.onclick=function(){if(b.dataset.web==='0'){buka('harga');return}var x=modelsWeb.filter(function(y){return y.key===b.dataset.k})[0];if(x){modelPilih=x.key;hargaPilih=x.harga;document.querySelectorAll('.pmModel').forEach(function(z){z.classList.toggle('pilih',z.dataset.k===x.key)});el('pmBiaya').textContent='Biaya '+fmt(hargaPilih)+' kredit';}buka('studio');el('pmPrompt').focus();}});
ruteDariHash(true);
}catch(e){}}
var profTab='diposting',profFilter='semua',profOrders=[];
function jenisKarya(o){var j=String(o.jenis||'').toLowerCase(),u=String(o.url||'').toLowerCase(),n=String(o.model||'').toLowerCase();
if(j.indexOf('video')>=0||/\\.(mp4|webm|mov)(\\?|$)/.test(u)||/video|kling|veo|omni|seedance|wan|motion/.test(n))return 'video';
return 'gambar'}
function renderKaryaProfil(){var box=el('pmProfilKaryaList');
if(profTab!=='diposting'){box.innerHTML='<div class="pm-prof-empty"><div class="ic">'+(profTab==='disimpan'?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 3h12v18l-6-4.5L6 21z"/></svg>':'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5 8h14l-1.2 13H6.2z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>')+'</div><h4 style="margin:0 0 8px">Belum ada karya '+(profTab==='disimpan'?'disimpan':'dibeli')+'</h4><p class="pm-sub" style="margin:0">Karya yang kamu '+(profTab==='disimpan'?'simpan':'beli')+' akan muncul di halaman profil ini.</p></div>';return}
var list=profOrders.filter(function(o){return o.status==='succeeded'&&o.url&&(profFilter==='semua'||jenisKarya(o)===profFilter)});
if(!list.length){box.innerHTML='<div class="pm-prof-empty"><div class="ic"><svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg></div><h4 style="margin:0 0 8px">Belum ada karya yang dipublikasikan</h4><p class="pm-sub">Karya berhasilmu akan otomatis muncul di halaman profil ini.</p><button type="button" class="pm-btn" data-prof-aset>Buka Aset Saya &amp; Publikasikan Karya</button></div>';
var b=box.querySelector('[data-prof-aset]');if(b)b.onclick=function(){buka('aset')};return}
box.innerHTML='<div class="pm-karya-grid">'+list.map(function(o){var j=jenisKarya(o);
var media=j==='video'?'<video src="'+esc(o.url)+'" muted playsinline preload="metadata"></video>':'<img src="'+esc(o.url)+'" alt="'+esc(o.model)+'" loading="lazy">';
return '<a class="pm-karya" href="'+esc(o.url)+'" target="_blank" rel="noopener">'+media+'<div><b>'+esc(o.model)+'</b><br><small>'+(j==='video'?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 5h16l-1.6 5H5.6z"/><path d="M8.5 5 10.4 10M13.5 5l1.9 5"/><rect x="3" y="10" width="18" height="10" rx="2"/></svg> Video':'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="10" r="1.6"/><path d="m4 18 5-5 3 3 4-4 4 4"/></svg> Gambar')+' · '+fmt(o.harga)+' kredit</small></div></a>'}).join('')+'</div>'}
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
el('pmProfilEditNama').onclick=function(){el('pmProfilEditBio').click()};
async function muatProfil(){try{var d=await (await fetch('/api/web/me',{cache:'no-store',credentials:'same-origin'})).json();
el('pmProfilPageNama').textContent=d.nama||'Kreator PIN MEDIA';el('pmProfilPageEmail').textContent=d.email||'';
el('pmProfilPageUid').textContent=d.uid?('PM-'+String(Math.abs(d.uid)).padStart(6,'0')):'PM-';el('pmProfilBio').textContent=d.bio||'+ Tambah deskripsi bio singkat…';el('pmProfilPaket').textContent=d.paket||'Basic';el('pmStatPengikut').textContent=fmt(d.pengikut||0);el('pmStatMengikuti').textContent=fmt(d.mengikuti||0);el('pmStatLikes').textContent=fmt(d.likes||0);
el('pmProfilAkunEmail').textContent=d.email||'-';el('pmProfilAkunNama').textContent=d.nama||'-';
el('pmProfilPageAvatar').textContent=(d.nama||d.email||'P').trim().charAt(0).toUpperCase();
el('pmProfilKredit').textContent=fmt(d.saldo);el('pmProfilPoin').textContent=fmt(d.poin||0);el('pmTopKredit').textContent=fmt(d.saldo);
var rk=d.riwayat_kredit||[];
el('pmRiwayatKredit').innerHTML=rk.length?rk.map(function(r){return '<p class="pm-baris">'+(r.jumlah>0?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 3v10"/><path d="m7 8.5 5 5 5-5"/><path d="M4 19h16"/></svg> +':'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg> ')+fmt(r.jumlah)+' kredit · '+esc(r.ket)+'</p>'}).join(''):'Belum ada pemakaian atau top up kredit.';
profOrders=await ambilOrders();el('pmProfilKarya').textContent=fmt(d.karya!=null?d.karya:profOrders.filter(function(o){return o.status==='succeeded'}).length);
renderKaryaProfil();
}catch(e){}}
el('pmSideProfil').onclick=function(){buka('profil')};
el('pmSideProfil').onkeydown=function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();buka('profil')}};
async function ambilOrders(){var d=await (await fetch('/api/web/orders')).json();return d.orders||[]}
function barisOrder(o){return '<p class="pm-baris">'+(o.status==='succeeded'?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="m8.5 12.5 2.5 2.5 5-6"/></svg>':o.status==='failed'?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="m9 9 6 6M15 9l-6 6"/></svg>':'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M6 3h12M6 21h12"/><path d="M7.5 3v3L12 10.5 16.5 6V3M7.5 21v-3L12 13.5 16.5 18v3"/></svg>')+' '+esc(o.model)+' · '+fmt(o.harga)+' kredit · '+esc(o.status)+(o.url?' · <a class="pm-link" href="'+esc(o.url)+'" target="_blank" rel="noopener">hasil</a>':'')+'</p>'}
async function muatDashboard(){try{var orders=await ambilOrders();
el('pmDashKarya').textContent=fmt(orders.filter(function(o){return o.status==='succeeded'}).length);
el('pmDashAktivitas').innerHTML=orders.length?orders.slice(0,6).map(barisOrder).join(''):'<p class="pm-sub" style="padding:14px 0;margin:0">Belum ada aktivitas. Generate pertamamu akan tampil di sini.</p>';
var sukses=orders.filter(function(o){return o.status==='succeeded'&&o.url});
el('pmDashKaryaList').innerHTML=sukses.length?'<div class="pm-dash-karya-grid">'+sukses.slice(0,4).map(function(o){var j=jenisKarya(o);var media=j==='video'?'<video src="'+esc(o.url)+'" muted playsinline preload="metadata"></video>':'<img src="'+esc(o.url)+'" alt="'+esc(o.model)+'" loading="lazy">';return '<a class="pm-dash-karya" href="'+esc(o.url)+'" target="_blank" rel="noopener">'+media+'<div><b>'+esc(o.model)+'</b><small>'+(j==='video'?'Video':'Gambar')+' · '+fmt(o.harga)+' kredit</small></div></a>'}).join('')+'</div>':'<div class="pm-dash-empty"><b style="color:#f3ecdd">Belum ada karya terbaru.</b><br>Generate pertamamu di Studio Kreasi, hasilnya otomatis tampil di dashboard dan Aset Saya.</div>';
}catch(e){}}
async function riwayat(){var orders=await ambilOrders();
el('pmRiwayat').innerHTML=orders.length?orders.map(barisOrder).join(''):'Belum ada riwayat generate.';}
async function muatAset(){var orders=(await ambilOrders()).filter(function(o){return o.status==='succeeded'&&o.url});
el('pmAset').innerHTML=orders.length?orders.map(function(o){return '<div class="pm-card"><b>'+esc(o.model)+'</b> · '+fmt(o.harga)+' kredit<br><a class="pm-link" href="'+esc(o.url)+'" target="_blank" rel="noopener">Buka / unduh hasil</a></div>'}).join(''):'Belum ada aset. Generate pertamamu di Studio Kreasi.';}
async function muatHarga(){try{var d=await (await fetch('/api/web/catalog')).json();
el('pmHarga').innerHTML='<p class="pm-sub">Harga kredit PIN MEDIA, diperbarui otomatis. Harga final terlihat sebelum generate.</p>'+d.models.map(function(x){return '<p class="pm-baris">'+ikonModel(x.nama)+esc(x.nama)+(x.durasi?' · '+x.durasi+' detik':'')+' — <b>'+fmt(x.harga)+' kredit</b> · '+esc(x.tier||'standar')+(x.web?' · <span style="color:#c9a45c">bisa di web</span>':' · lewat bot')+'</p>'}).join('');
}catch(e){el('pmHarga').textContent='Katalog gagal dimuat.'}}
async function muatPoin(){var d=await (await fetch('/api/web/points')).json();
el('pmPoinSaldo').textContent=fmt(d.poin);el('pmPoinKredit').textContent=fmt(d.saldo);
el('pmSaldo').textContent=fmt(d.saldo);el('pmPoin').textContent=fmt(d.poin);
el('pmDashKredit').textContent=fmt(d.saldo);el('pmDashPoin').textContent=fmt(d.poin);
el('pmRiwayatPoin').innerHTML=d.riwayat_poin.length?d.riwayat_poin.map(function(r){return '<p class="pm-baris">'+(r.jumlah>0?'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 3v10"/><path d="m7 8.5 5 5 5-5"/><path d="M4 19h16"/></svg> +':'<svg class="pm-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 15V4"/><path d="m6.5 9.5 5.5-5.5 5.5 5.5"/><path d="M4 20h16"/></svg> ')+fmt(r.jumlah)+' poin • '+esc(r.ket)+'</p>'}).join(''):'Belum ada mutasi poin.';
el('pmPencairan').innerHTML=d.pencairan.length?d.pencairan.map(function(x){return '<p style="margin:6px 0">#'+x.id+' Rp'+fmt(x.jumlah)+' — '+esc(x.status)+'</p>'}).join(''):'Belum ada pencairan.';
if(d.qris_aktif){el('pmQrisInfo').innerHTML='Bayar QRIS, kredit masuk otomatis setelah pembayaran terkonfirmasi (1 kredit = Rp1).';
var tb=el('pmTopupBtns');tb.style.display='flex';
tb.innerHTML=[5000,10000,20000,50000,100000].map(function(n){return '<button data-n="'+n+'" class="pmTopup pm-btn2">Rp'+fmt(n)+'</button>'}).join('');
document.querySelectorAll('.pmTopup').forEach(function(b){b.onclick=async function(){
var r=await fetch('/api/web/topup',{method:'POST',headers:H,body:JSON.stringify({jumlah:+b.dataset.n})});
var d2=await r.json();if(r.ok&&d2.payment_url){location.href=d2.payment_url}else{el('pmTopupStatus').textContent=d2.error||'Top up belum tersedia.'}};});}}
async function aksiPoin(url,jumlah){var r=await fetch(url,{method:'POST',headers:H,body:JSON.stringify({jumlah:jumlah,idempotency_key:Date.now()+'-'+Math.random().toString(36).slice(2)})});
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
document.querySelectorAll('.pm-menu[data-admin-view]').forEach(function(b){var a=b.dataset.adminView===view;b.classList.toggle('aktif',a);if(a)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')});
document.querySelectorAll('[data-admin-panel]').forEach(function(p){var a=p.dataset.adminPanel===view;p.style.display=a?'block':'none';p.setAttribute('aria-hidden',a?'false':'true')});
tutupDrawer();pulihkanScroll(halamanAktif);muatAdmin();
}
document.querySelectorAll('.pm-menu[data-admin-view]').forEach(function(b){b.onclick=function(){bukaAdmin(b.dataset.adminView)}});
function setMode(mode){
var admin=mode==='admin';
el('pmModeUser').classList.toggle('aktif',!admin);
el('pmModeAdmin').classList.toggle('aktif',admin);
el('studio-web').classList.toggle('pm-admin',admin);document.body.classList.toggle('pm-admin-mode',admin);
if(admin){var av=slugKeView((location.hash.match(/^#\\/admin\\/([a-z-]+)/)||[])[1],true)||'ringkasan';bukaAdmin(av)}else{buka(slugKeView((location.hash.match(/^#\\/([a-z-]+)$/)||[])[1])||'dashboard')}
}
el('pmModeUser').onclick=function(){setMode('user')};
el('pmModeAdmin').onclick=function(){setMode('admin')};
async function muatAdmin(){var r=await fetch('/api/web/admin');
if(!r.ok){el('pmAdminRingkasan').textContent='Khusus admin.';return}
var d=await r.json();adminData=d;
el('pmAdminCairBadge').textContent=d.cair_menunggu?String(d.cair_menunggu):'';
function kartu(label,angka,ket){return '<div class="pm-card"><small>'+label+'</small><div class="pm-angka">'+angka+'</div><small>'+ket+'</small></div>'}
el('pmAdminRingkasan').innerHTML='<div class="pm-grid">'
+kartu('Pengguna (users)',fmt(d.total_user),'web + bot')
+kartu('Kredit beredar',fmt(d.total_kredit),'1 kredit = Rp1')
+kartu('Poin beredar',fmt(d.total_poin),'1 poin = Rp1')
+kartu('Pencairan menunggu',fmt(d.cair_menunggu),'Rp'+fmt(d.cair_total_rp))
+kartu('QRIS',d.qris_aktif?'AKTIF':'Segera hadir','gateway top up')
+kartu('OTP email',d.otp_email_aktif?'AKTIF':'Belum aktif','noreply@pinmedia.biz.id')
+kartu('Login Google',d.google_aktif?'AKTIF':'Belum aktif','OAuth web')
+'</div><h4>Order per status</h4><p class="pm-baris">'+esc(JSON.stringify(d.order_per_status))+'</p>'
+'<h4>Saldo teratas</h4>'+d.saldo_teratas.map(function(x){return '<p class="pm-baris">User '+x.user+' — '+fmt(x.kredit)+' kredit • '+fmt(x.poin)+' poin</p>'}).join('');
el('pmAdminOrder').innerHTML='<h4>Order generate terbaru</h4>'
+(d.order_terbaru.length?d.order_terbaru.map(function(x){return '<p class="pm-baris">'+esc(x.model)+' • '+fmt(x.harga)+' kredit • '+esc(x.status)+' • user '+x.user+' ('+esc(x.source)+')</p>'}).join(''):'<p>Belum ada order.</p>')
+'<h4>Invoice top up terbaru</h4>'
+((d.invoice_terbaru||[]).length?d.invoice_terbaru.map(function(x){return '<p class="pm-baris">'+esc(x.ref)+' • user '+x.user+' • Rp'+fmt(x.jumlah_rp)+' • '+esc(x.status)+'</p>'}).join(''):'<p>Belum ada invoice (QRIS '+(d.qris_aktif?'aktif':'segera hadir')+').</p>');
el('pmAdminPencairan').innerHTML=d.pencairan_menunggu.length?d.pencairan_menunggu.map(function(x){
return '<p class="pm-baris">#'+x.id+' user '+x.user+' Rp'+fmt(x.jumlah)
+' <button data-cair="'+x.id+'" data-bayar="1" class="pmCairPutus pm-btn" style="padding:8px 12px">Sudah Dibayar</button>'
+' <button data-cair="'+x.id+'" data-bayar="0" class="pmCairPutus pm-btn2" style="padding:8px 12px">Tolak</button></p>'}).join('')
:'<p>Tidak ada pencairan menunggu.</p>';
document.querySelectorAll('.pmCairPutus').forEach(function(b){b.onclick=async function(){
await fetch('/api/web/admin/payout-decision',{method:'POST',headers:H,body:JSON.stringify({id:+b.dataset.cair,dibayar:b.dataset.bayar==='1'})});muatAdmin();};});
var kh=d.katalog_harga||{},tk=Object.keys(d.harga_tertahan||{});
el('pmAdminHarga').innerHTML='<h4>Harga tertahan ('+tk.length+')</h4>'
+(tk.length?tk.map(function(k){var v=d.harga_tertahan[k];return '<p class="pm-baris">'+esc(k)+' ('+esc(v.model)+'): biaya '+fmt(v.biaya_lama)+' → '+fmt(v.biaya_baru)+', jual '+fmt(v.jual_lama)+' → '+fmt(v.jual_baru)+'</p>'}).join('')
+'<div class="pm-row"><button id="pmSetujuiHarga" class="pm-btn">Setujui Semua Harga</button></div>'
:'<p>Tidak ada perubahan besar tertahan.</p>')
+'<h4>Katalog & margin internal</h4>'
+Object.keys(kh).sort().map(function(k){var v=kh[k];
return '<p class="pm-baris">'+esc(k)+' · '+esc(v.model)+' · '+esc(v.tier)+' ×'+Number(v.markup).toFixed(2).replace('.',',')
+' · biaya supplier internal '+fmt(v.biaya_supplier)+' → jual <b>'+fmt(v.harga_jual)+' kredit</b></p>'}).join('');
var sh=el('pmSetujuiHarga');if(sh)sh.onclick=async function(){
await fetch('/api/web/admin/approve-prices',{method:'POST',headers:H,body:'{}'});muatAdmin();};
el('pmAdminPengguna').innerHTML='<h4>Akun web terdaftar</h4><p class="pm-sub">Akun terbelah terlihat dari uid berbeda dengan saldo/order terpisah. Gabung memindah saldo, poin, order, dan identitas ke uid tujuan; data tidak dihapus.</p>'
+((d.pengguna||[]).length?d.pengguna.map(function(x){
return '<p class="pm-baris"><b>'+esc(x.nama||'-')+'</b> · '+esc(x.email)+' · uid '+x.uid+(x.via_google?' · Google':' · OTP/email')+' · <b>'+fmt(x.saldo||0)+' kredit</b> · '+fmt(x.poin||0)+' poin · '+fmt(x.orders||0)+' order ('+fmt(x.karya||0)+' karya) <button class="pmGabungUser pm-btn2" data-uid="'+x.uid+'" style="padding:6px 12px">Gabung ke uid…</button></p>'}).join('')
:'<p>Belum ada akun web.</p>')
+'<h4>Saldo teratas</h4>'+d.saldo_teratas.map(function(x){return '<p class="pm-baris">User '+x.user+' — '+fmt(x.kredit)+' kredit • '+fmt(x.poin)+' poin</p>'}).join('');
document.querySelectorAll('.pmGabungUser').forEach(function(b){b.onclick=async function(){
var sumber=+b.dataset.uid;var tujuan=prompt('Gabung akun uid '+sumber+' ke uid tujuan berapa? Saldo, poin, order, dan identitas dipindah; data tidak dihapus.');
if(!tujuan)return;tujuan=parseInt(tujuan,10);if(!tujuan||tujuan===sumber){alert('Uid tujuan tidak valid.');return}
if(!confirm('Gabung uid '+sumber+' ke uid '+tujuan+'?'))return;
var r=await fetch('/api/web/admin/merge-users',{method:'POST',headers:H,body:JSON.stringify({source_uid:sumber,target_uid:tujuan})});
var d2=await r.json();if(!r.ok){alert(d2.error||'Penggabungan gagal.');return}
alert('Akun tergabung. Saldo uid '+tujuan+': '+fmt(d2.saldo)+' kredit.');muatAdmin();muat();};});
}
var PROMPTS=[
['Video produk sinematik','video','Video produk sinematik, pencahayaan studio lembut, kamera bergerak perlahan mengelilingi produk, latar bersih elegan, detail tajam'],
['Foto produk premium','gambar','Foto produk premium di atas permukaan marmer, cahaya jendela lembut, bayangan halus, komposisi minimalis mewah'],
['Kota masa depan','video','Kota masa depan saat senja, kendaraan terbang, lampu neon hangat, kamera drone menyusuri jalan, sinematik'],
['Potret karakter','gambar','Potret karakter detail tinggi, ekspresi percaya diri, pencahayaan Rembrandt, latar studio gelap elegan'],
['Kuliner menggugah','video','Video kuliner close-up, uap mengepul, saus dituang perlahan, cahaya hangat, sangat menggugah selera'],
['Pemandangan alam','gambar','Pemandangan pegunungan saat fajar, kabut tipis di lembah, cahaya emas pertama, fotografi alam profesional']];
el('pmGudang').innerHTML=PROMPTS.map(function(p,i){return '<button class="pm-model" data-gudang="'+i+'"><b>'+esc(p[0])+'</b><br><small>'+esc(p[1])+' · klik untuk pakai</small></button>'}).join('');
document.querySelectorAll('[data-gudang]').forEach(function(b){b.onclick=function(){var p=PROMPTS[+b.dataset.gudang];keStudio(p[2],p[1]);}});
el('pmKarBuat').onclick=function(){
var p='Karakter '+(el('pmKarNama').value||'original')+', '+(el('pmKarCiri').value||'ciri khas jelas')+', '+(el('pmKarSuasana').value||'latar studio elegan')+', detail tinggi, pencahayaan lembut, potret profesional';
keStudio(p,'gambar');};
el('pmPrBuat').onclick=function(){
var p=[el('pmPrSubjek').value,el('pmPrGaya').value,el('pmPrSuasana').value,'detail tinggi, komposisi rapi, kualitas profesional'].filter(Boolean).join(', ');
keStudio(p||'Pemandangan indah, cahaya emas, sinematik','video');};
el('pmFlBuat').onclick=function(){
var t=el('pmFlTopik').value||'fakta menarik';
keStudio('Video faceless vertikal tentang '+t+', visual B-roll relevan tanpa wajah, teks besar mudah dibaca, transisi cepat, gaya konten viral','video');};
el('pmMasuk').onclick=async function(){pesan('Memeriksa kode...');
var r=await fetch('/api/web/login',{method:'POST',headers:H,body:JSON.stringify({code:el('pmKode').value.trim()})});
var d=await r.json();if(!r.ok){pesan(d.error||'Kode salah.');return}pesan('');muat();};
el('pmSambungBot').onclick=async function(){var st=el('pmSambungBotStatus');st.textContent='Menyambungkan akun...';
var r=await fetch('/api/web/link-bot',{method:'POST',headers:H,credentials:'same-origin',body:JSON.stringify({code:el('pmKodeBot').value.trim()})});
var d=await r.json();if(!r.ok){st.textContent=d.error||'Kode salah.';return}
st.textContent=d.pesan||'Akun tersambung.';el('pmKodeBot').value='';await muat();muatProfil();muatDashboard();};
var modeAuth='masuk';
function setModeAuth(m){modeAuth=m;
el('pmTabMasuk').className=m==='masuk'?'pm-btn':'pm-btn2';
el('pmTabDaftar').className=m==='daftar'?'pm-btn':'pm-btn2';
el('pmNama').style.display=m==='daftar'?'block':'none';
el('pmAuthJudul').textContent=m==='masuk'
?'Masuk: isi email terdaftar, kami kirim kode OTP 6 angka.'
:'Daftar Akun: isi nama + email, kami kirim kode OTP untuk verifikasi.';
el('pmOtpKirim').textContent=m==='masuk'?'Kirim Kode OTP':'Daftar & Kirim Kode OTP';
el('pmOtpKodeBox').style.display='none';}
el('pmTabMasuk').onclick=function(){setModeAuth('masuk')};
el('pmTabDaftar').onclick=function(){setModeAuth('daftar')};
window.pmOpenAuth=function(m){masukApp();el('pmPageTitle').textContent='Masuk Studio';
if(el('studio-web').classList.contains('pm-masuk')){buka('dashboard');return}setModeAuth(m==='daftar'?'daftar':'masuk');
el('pmOtpBox').style.display='block';
setTimeout(function(){if(el('pmLogin').style.display!=='none')el('pmEmail').focus({preventScroll:true});},80);};
document.querySelectorAll('[data-open-auth]').forEach(function(a){
a.addEventListener('click',function(e){e.preventDefault();
history.replaceState(null,'','#studio-web');window.pmOpenAuth(a.dataset.openAuth);});});
async function kirimOtp(){pesan('Mengirim kode OTP...');
var r=await fetch('/api/web/otp/request',{method:'POST',headers:H,
body:JSON.stringify({mode:modeAuth,email:el('pmEmail').value.trim(),nama:el('pmNama').value.trim()})});
var d=await r.json();
if(!r.ok){pesan(d.error||'Gagal mengirim OTP.');return}
pesan(d.pesan||'Kode OTP terkirim. Cek email kamu.');
el('pmOtpKodeBox').style.display='flex';el('pmOtpKode').focus({preventScroll:true});}
el('pmOtpKirim').onclick=kirimOtp;
el('pmOtpUlang').onclick=kirimOtp;
el('pmOtpVerifikasi').onclick=async function(){pesan('Memverifikasi...');
var r=await fetch('/api/web/otp/verify',{method:'POST',headers:H,
body:JSON.stringify({email:el('pmEmail').value.trim(),code:el('pmOtpKode').value.trim()})});
var d=await r.json();
if(!r.ok){pesan(d.error||'Kode OTP salah.');return}
pesan('');muat();};
async function keluar(){try{await fetch('/api/web/logout',{method:'POST',headers:H,body:'{}'})}catch(e){}location.reload();}
el('pmKeluar').onclick=keluar;
document.addEventListener('click',function(e){var b=e.target.closest?e.target.closest('[data-logout]'):null;if(b){e.preventDefault();keluar();}});
el('pmGen').onclick=async function(){el('pmGen').disabled=true;el('pmStatus').textContent='Memulai generate...';
el('pmHasil').textContent='Render berjalan...';
var idem=Date.now()+'-'+Math.random().toString(36).slice(2);
var r=await fetch('/api/web/generate',{method:'POST',headers:H,body:JSON.stringify({model:modelPilih,prompt:el('pmPrompt').value,aspect_ratio:el('pmRasio').value,idempotency_key:idem})});
var d=await r.json();if(!r.ok){el('pmStatus').textContent=d.error||'Gagal.';el('pmHasil').textContent='Hasil generate tampil di sini.';el('pmGen').disabled=false;muat();return}
el('pmSaldo').textContent=fmt(d.saldo);var oid=d.order_id;
el('pmStatus').textContent='Render berjalan, biasanya beberapa menit. Halaman boleh ditinggal — cek Riwayat.';
var iv=setInterval(async function(){var s=await (await fetch('/api/web/order?id='+encodeURIComponent(oid))).json();
if(s.saldo!==undefined)el('pmSaldo').textContent=fmt(s.saldo);
if(s.status==='succeeded'){clearInterval(iv);el('pmGen').disabled=false;el('pmStatus').textContent='Selesai!';
el('pmHasil').innerHTML='<a class="pm-link" href="'+esc(s.url)+'" target="_blank" rel="noopener">Buka / unduh hasil generate</a>';}
else if(s.status==='failed'){clearInterval(iv);el('pmGen').disabled=false;el('pmStatus').textContent='Generate gagal, kredit sudah dikembalikan.';el('pmHasil').textContent='Hasil generate tampil di sini.';}
},15000);};
fetch('/api/web/auth-config',{cache:'no-store',credentials:'same-origin'}).then(function(r){return r.json()}).then(function(d){
if(d.google){el('pmGoogle').style.display='flex';el('pmGoogleOff').style.display='none'}else{el('pmGoogle').style.display='none';el('pmGoogleOff').style.display='block'}
if(!d.otp_email)el('pmOtpToggle').textContent='Pakai email / OTP (segera hadir)';
}).catch(function(){/* tombol Google sudah diatur server-side */});
function ruteDariHash(awal){
var h=location.hash||'';
if(h.indexOf('#/admin/')===0){masukApp();if(el('pmModeSwitch').style.display==='flex'){setMode('admin');bukaAdmin(slugKeView(h.slice(8),true)||'ringkasan',true)}return}
var view=slugKeView(h.replace(/^#\\//,''));
if(view){masukApp();if(el('studio-web').classList.contains('pm-admin'))setMode('user');buka(view,true)}
else if(h==='#studio-web'){masukApp();el('pmPageTitle').textContent=el('studio-web').classList.contains('pm-masuk')?'Dashboard':'Masuk Studio';if(el('studio-web').classList.contains('pm-masuk'))buka('dashboard',true)}
else{keluarApp();document.title='PIN MEDIA AI — Studio Video & Gambar AI'}
}
window.addEventListener('hashchange',function(){ruteDariHash(false)});
window.addEventListener('popstate',function(){ruteDariHash(false)});
var q=new URLSearchParams(location.search);if(q.get('pm_auth_error')){pesan(q.get('pm_auth_error'));var ae=el('pmAuthError');ae.textContent=q.get('pm_auth_error');ae.style.display='block'}
muat();})();
</script>
"""
