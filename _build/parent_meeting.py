"""Parent meeting pages: one mobile-first page per show that a QR code at the parent meeting points to.

Each show is one dict in SHOWS. For a new show copy the Little Mermaid entry and change the
links, dates and agenda. Run:  python3 _build/parent_meeting.py
Writes /<slug>.html (noindex, not in the sitemap) and img/qr/<slug>.png (the QR code for the sign).
"""
import html, json, os

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SITE = 'https://www.encorepa.org'

SHOWS = [dict(
    slug='little-mermaid-parents',
    show='The Little Mermaid Jr.',
    program='Junior Series',
    logo='/img/shows/little-mermaid/little-mermaid-logo-lite.svg',
    bg='/img/shows/little-mermaid/underwater-bg',
    pal=dict(deep='#08201f', teal='#1f585e', mid='#2a7178', sky='#8fd8d6', foam='#eff9f7', accent='#c4471f', gold='#ffd27a'),
    meeting=dict(day='Monday, January 4', time='5:30pm', place='St. George Academy'),
    band=dict(url='https://band.us/n/aba3bby9C3h10', name='Little Mermaid 2027', code='HFH-Z7V-MS'),
    contract='https://docs.google.com/forms/d/e/1FAIpQLSfLlOtfDfhhT-7q81fBo3mFwaVG7_tztdnqEOKYPf_O1BMiuw/viewform',
    pay=dict(url='https://connect.intuit.com/pay/EncorePerformingArts/scs-v1-01981940c0a94e618544fa5c03973e258320059979464ee8bab157f6a3ef644bdb6fdf65e2e14a9baab2bdfcae98cdcc-0?locale=EN_US',
             amount='$295', due='Due Monday, January 4, at the parent meeting'),
    volunteer=[
        ('Costume Team', 'Help build, fit and care for costumes, from fittings to quick changes.', 'https://forms.gle/QgKv4TrfPePZLM219'),
        ('Props Team', 'Find, make and track the props that bring every scene to life.', 'https://docs.google.com/forms/d/e/1FAIpQLSdHHCU_8MtXSXP9aCN4Ijj5ZAQeWyId3xLGfudQMLWvmnhunQ/viewform'),
        ('Set Team', 'Build, paint and move the set with our production crew.', 'https://docs.google.com/forms/d/e/1FAIpQLSd1LRWQ3Suz_l0uomBfQi6pfyxhs_IUfywVM4szb8x6ujfXlg/viewform'),
    ],
    castcards='https://drive.google.com/drive/folders/11QlzolZZhLgNG0mjOIGA5i9D-aGzeNms',
    showpage='/little-mermaid-tickets',
    agenda=[
        ('Welcome, Mission & The Ten Agreements', 'Adam Record', 4),
        ('Meet the Team & Artistic Vision', 'Adam Record, Randy Jo Sly & the creative team', 6),
        ('Rehearsal Schedule, Attendance & Pick-Up', 'Nicole Ram', 7),
        ('Scripts, Music, Dress Code & Costumes', 'Michelle Leilani, Bridget Arias Cunningham & team', 4),
        ('Fees, Paperwork & Volunteering', 'Adam Record, Kristen Stocks & department leads', 4),
        ('Parent Feedback, Key Dates & Q&A', 'Nicole Ram & Adam Record', 5),
    ],
    dates=[
        ('Jan 4', 'to Jan 28', 'Rehearsals', 'Mondays to Thursdays and Saturdays at the Electric Theater'),
        ('Jan 29', 'to Feb 2', 'Tech week', 'In the theater with lights, sound and costumes'),
        ('Feb 2', '5:00pm', 'Sensory-friendly performance', 'A free, relaxed performance during final dress'),
        ('Feb 3', 'to Feb 6', 'Performances', 'Wednesday to Friday at 7:00pm, Saturday at 2:00pm and 7:00pm'),
    ],
)]

ICON = {
 'band': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H9l-4 3v-3H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8 10h8M8 13h5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
 'sign': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h9l4 4v14H6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M9 12h7M9 16h4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
 'pay': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="6" width="18" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3 10h18M7 15h3" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
 'help': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10Z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
 'photo': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="9" cy="10" r="2" fill="currentColor"/><path d="m4 18 5-5 4 4 3-3 4 4" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>',
 'info': '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 11v6M12 7.5v.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
 'out': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}
STOP_ICON = ['help', 'info', 'sign', 'band', 'pay', 'info']

def e(s): return html.escape(s, quote=True)

def build(c):
    src = open(R + 'little-mermaid-tickets.html', encoding='utf-8').read()
    h = src.split('<meta charset="utf-8">', 1)[1]
    gtag = h[:h.find('</script>', h.find("gtag('config', 'AW")) + 9]
    i = src.find('<script>\n(function () {\n  function isThunderTix'); conv = src[i:src.find('</script>', i) + 9]
    assert 'G-3D0B1Z5QPP' in gtag and 'AW-17423659350/8INxCOv7_bAdENbin_RA' in conv
    p = c['pal']; m = c['meeting']; total = sum(a[2] for a in c['agenda'])
    brand = open(R + 'img/encore-logo.svg').read().replace('class="brandmark"', 'class="brandmark" role="img"').replace('aria-hidden="true" focusable="false"', 'aria-label="Encore Performing Arts" focusable="false"', 1)

    steps = [
      ('band', 'Join BAND', f'Our home for schedules and updates. In the app, use code <b class="code">{e(c["band"]["code"])}</b>', c['band']['url'], 'Join BAND'),
      ('sign', 'Sign the contract', 'One participation contract for each Young Artist.', c['contract'], 'Sign now'),
      ('pay', 'Pay the production fee', f'<b>{e(c["pay"]["amount"])}</b> &middot; {e(c["pay"]["due"])}', c['pay']['url'], 'Pay fee'),
      ('help', 'Volunteer', 'Costumes, props and sets. Every helping hand counts.', '#help', 'See teams'),
    ]
    step_html = ''
    for i, (ic, t, d, url, cta) in enumerate(steps, 1):
        ext = '' if url.startswith('#') else ' target="_blank" rel="noopener"'
        step_html += f'''<li class="step" data-step="{ic}">
  <a class="step-main" href="{e(url)}"{ext} data-track="{ic}">
    <span class="step-num">{i}</span>
    <span class="step-ic">{ICON[ic]}</span>
    <span class="step-txt"><b>{t}</b><small>{d}</small></span>
    <span class="step-cta">{cta}</span>
  </a>
  <button class="step-done" type="button" aria-pressed="false" aria-label="Mark &ldquo;{t}&rdquo; done"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
</li>'''

    stops = ''
    start = 0
    for i, (topic, lead, mins) in enumerate(c['agenda'], 1):
        stops += f'''<li class="stop" style="--w:{mins/total*100:.2f}%">
  <div class="stop-dot">{i}</div>
  <div class="stop-card">
    <div class="stop-top"><span class="stop-ic">{ICON[STOP_ICON[(i-1) % len(STOP_ICON)]]}</span><span class="stop-min">{mins} min</span></div>
    <h3>{e(topic)}</h3>
    <p>{e(lead)}</p>
    <div class="stop-bar"><span style="left:{start/total*100:.2f}%;width:{mins/total*100:.2f}%"></span></div>
  </div>
</li>'''
        start += mins

    vol = ''.join(f'''<li><a href="{e(u)}" target="_blank" rel="noopener" data-track="volunteer"><b>{e(t)}</b><span>{e(d)}</span><em>Sign up {ICON["out"]}</em></a></li>''' for t, d, u in c['volunteer'])
    dates = ''.join(f'<li><div class="d-when"><b>{e(a)}</b><small>{e(b)}</small></div><div class="d-what"><b>{e(t)}</b><span>{e(d)}</span></div></li>' for a, b, t, d in c['dates'])

    title = f'{c["show"]} Parent Meeting | Encore Performing Arts'
    desc = f'Everything for the {c["show"]} parent meeting: join BAND, sign the contract, pay the production fee, volunteer, and follow the agenda.'
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">{gtag}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="{p['deep']}">
<link rel="canonical" href="{SITE}/{c['slug']}">
<meta property="og:title" content="{e(c['show'])} Parent Meeting">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{c['bg']}.jpg">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" sizes="180x180" href="/img/icons/encore-app-180.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/fonts/mikado.css">
<style>
:root{{--deep:{p['deep']};--teal:{p['teal']};--mid:{p['mid']};--sky:{p['sky']};--foam:{p['foam']};--accent:{p['accent']};--gold:{p['gold']};--sans:"Mikado",system-ui,sans-serif;--serif:"Instrument Serif",Georgia,serif}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth;-webkit-text-size-adjust:100%}}
body{{margin:0;font-family:var(--sans);color:var(--deep);background:var(--foam);line-height:1.45}}
a{{color:inherit}}
.wrap{{width:min(640px,100% - 32px);margin:0 auto}}
.skip{{position:absolute;left:-9999px}}.skip:focus{{left:16px;top:16px;z-index:9;background:#fff;padding:10px 14px;border-radius:10px}}
/* hero */
.hero{{position:relative;color:var(--foam);background:var(--deep);overflow:hidden;padding:max(18px,env(safe-area-inset-top)) 0 64px}}
.hero picture,.hero picture img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.hero::after{{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,32,31,.35),rgba(8,32,31,.15) 40%,rgba(8,32,31,.85))}}
.hero .wrap{{position:relative;z-index:1}}
.brandrow{{display:flex;align-items:center;justify-content:space-between;gap:12px}}
.brandmark{{width:104px;height:auto;color:#fff}}
.pill-sm{{font-size:12px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.35);padding:6px 10px;border-radius:99px}}
.show-logo{{display:block;width:min(300px,78%);margin:22px auto 6px;filter:drop-shadow(0 6px 18px rgba(0,0,0,.35))}}
.hero h1{{font-family:var(--serif);font-weight:400;font-size:clamp(34px,9vw,46px);line-height:1.02;text-align:center;margin:6px 0 10px}}
.meet{{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:0;padding:0;list-style:none}}
.meet li{{background:rgba(8,32,31,.55);border:1px solid rgba(143,216,214,.45);border-radius:99px;padding:6px 12px;font-size:14px;font-weight:600}}
.waves{{position:absolute;left:0;right:0;bottom:-1px;height:48px;z-index:1}}
.waves path{{fill:var(--foam)}}
.waves .w2{{opacity:.5;animation:drift 9s ease-in-out infinite alternate}}
@keyframes drift{{to{{transform:translateX(-40px)}}}}
/* bubbles */
.bubble{{position:absolute;bottom:-20px;border-radius:50%;border:2px solid rgba(255,255,255,.55);background:rgba(255,255,255,.08);z-index:1;animation:rise linear infinite}}
@keyframes rise{{to{{transform:translateY(-560px) translateX(14px);opacity:0}}}}
/* steps */
.start{{margin-top:-40px;position:relative;z-index:2}}
.card{{background:#fff;border-radius:26px;box-shadow:0 18px 40px rgba(8,32,31,.12);padding:20px 16px 16px}}
.card-h{{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin:2px 6px 14px}}
.card-h h2{{margin:0;font-size:22px}}
.card-h span{{font-size:14px;font-weight:700;color:var(--mid)}}
.steps{{list-style:none;margin:0;padding:0;display:grid;gap:10px}}
.step{{position:relative}}
.step-main{{display:grid;grid-template-columns:auto 1fr;grid-template-areas:"ic txt" "ic cta";column-gap:14px;row-gap:10px;align-items:center;text-decoration:none;background:var(--foam);border:2px solid transparent;border-radius:20px;padding:16px 58px 16px 16px;transition:transform .15s,border-color .15s}}
.step-main:active{{transform:scale(.985)}}
.step-main:focus-visible{{outline:3px solid var(--mid);outline-offset:2px}}
.step-num{{position:absolute;left:-6px;top:-6px;width:26px;height:26px;border-radius:50%;background:var(--accent);color:#fff;font-weight:700;font-size:14px;display:grid;place-items:center;box-shadow:0 3px 8px rgba(0,0,0,.15)}}
.step-ic{{grid-area:ic;width:52px;height:52px;border-radius:16px;background:var(--teal);color:var(--sky);display:grid;place-items:center;align-self:start}}
.step-ic svg{{width:28px;height:28px}}
.step-txt{{grid-area:txt;display:grid;gap:3px}}
.step-txt b{{font-size:19px;line-height:1.15}}
.step-txt small{{font-size:15px;color:#3b5654}}
.code{{font-family:ui-monospace,Menlo,monospace;background:#fff;border:1px dashed var(--mid);border-radius:6px;padding:1px 6px;letter-spacing:.04em;white-space:nowrap}}
.step-cta{{grid-area:cta;justify-self:start;background:var(--deep);color:#fff;font-weight:700;font-size:15px;padding:10px 18px;border-radius:99px}}
.step-done{{position:absolute;right:12px;top:16px;width:36px;height:36px;border-radius:50%;border:2px solid #b9cfcd;background:#fff;color:transparent;display:grid;place-items:center;cursor:pointer;padding:0}}
.step-done svg{{width:20px;height:20px}}
.step.is-done .step-done{{background:var(--mid);border-color:var(--mid);color:#fff}}
.step.is-done .step-main{{border-color:var(--mid);background:#e3f4f2}}
.step.is-done .step-cta{{background:var(--mid)}}
.prog{{height:8px;border-radius:99px;background:#e1ecea;margin:14px 6px 2px;overflow:hidden}}
.prog span{{display:block;height:100%;width:0;background:linear-gradient(90deg,var(--mid),var(--sky));transition:width .4s}}
.prog-note{{margin:8px 6px 0;font-size:14px;color:#3b5654;text-align:center}}
.extras{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px}}
.extras a{{display:flex;align-items:center;gap:10px;text-decoration:none;background:#fff;border-radius:18px;padding:14px;font-weight:700;font-size:15px;box-shadow:0 8px 20px rgba(8,32,31,.07)}}
.extras svg{{width:26px;height:26px;color:var(--mid);flex:none}}
.extras small{{display:block;font-weight:400;font-size:13px;color:#3b5654}}
/* sections */
.sec{{padding:56px 0 8px}}
.kicker{{font-size:13px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--mid);margin:0 0 6px}}
.h2{{font-family:var(--serif);font-weight:400;font-size:clamp(32px,8vw,42px);line-height:1.05;margin:0 0 8px}}
.lede{{margin:0 0 22px;color:#3b5654}}
/* agenda */
.clock{{display:flex;align-items:center;gap:14px;background:var(--deep);color:var(--foam);border-radius:22px;padding:16px 18px;margin-bottom:22px}}
.clock b{{font-size:30px;line-height:1}}
.clock span{{font-size:14px;opacity:.85}}
.clock .ring{{width:52px;height:52px;flex:none}}
.stops{{list-style:none;margin:0;padding:0 0 0 0;position:relative}}
.stops::before{{content:"";position:absolute;left:19px;top:20px;bottom:20px;width:4px;border-radius:4px;background:repeating-linear-gradient(180deg,var(--sky) 0 10px,transparent 10px 18px)}}
.stop{{position:relative;display:grid;grid-template-columns:42px 1fr;gap:12px;margin-bottom:14px;opacity:0;transform:translateY(16px);transition:opacity .5s,transform .5s}}
.stop.in{{opacity:1;transform:none}}
.stop-dot{{width:42px;height:42px;border-radius:50%;background:var(--accent);color:#fff;font-weight:700;font-size:18px;display:grid;place-items:center;position:relative;z-index:1;box-shadow:0 0 0 5px var(--foam)}}
.stop:nth-child(3n+2) .stop-dot{{background:var(--mid)}}
.stop:nth-child(3n) .stop-dot{{background:#9a6510}}
.stop-card{{background:#fff;border-radius:20px;padding:14px 16px 16px;box-shadow:0 8px 22px rgba(8,32,31,.07)}}
.stop-top{{display:flex;justify-content:space-between;align-items:center}}
.stop-ic{{width:34px;height:34px;border-radius:11px;background:var(--foam);color:var(--mid);display:grid;place-items:center}}
.stop-ic svg{{width:20px;height:20px}}
.stop-min{{font-size:13px;font-weight:700;background:var(--foam);color:var(--teal);padding:4px 10px;border-radius:99px}}
.stop h3{{font-size:18px;line-height:1.2;margin:10px 0 4px}}
.stop p{{margin:0;font-size:15px;color:#3b5654}}
.stop-bar{{position:relative;height:6px;border-radius:6px;background:#e1ecea;margin-top:12px;overflow:hidden}}
.stop-bar span{{position:absolute;top:0;bottom:0;border-radius:6px;background:linear-gradient(90deg,var(--mid),var(--sky))}}
/* volunteer */
.vol{{list-style:none;margin:0;padding:0;display:grid;gap:12px}}
.vol a{{display:grid;gap:4px;text-decoration:none;background:var(--teal);color:var(--foam);border-radius:22px;padding:18px 18px 16px;position:relative;overflow:hidden}}
.vol a::after{{content:"";position:absolute;right:-30px;top:-30px;width:110px;height:110px;border-radius:50%;border:14px solid rgba(143,216,214,.18)}}
.vol b{{font-size:20px}}
.vol span{{font-size:15px;opacity:.9;max-width:34ch}}
.vol em{{font-style:normal;font-weight:700;color:var(--gold);display:inline-flex;align-items:center;gap:6px;margin-top:6px}}
.vol em svg{{width:16px;height:16px}}
/* dates */
.dates{{list-style:none;margin:0;padding:0;display:grid;gap:10px}}
.dates li{{display:grid;grid-template-columns:96px 1fr;gap:14px;background:#fff;border-radius:20px;padding:14px;align-items:center}}
.d-when{{background:var(--foam);border-radius:14px;padding:10px 6px;text-align:center}}
.d-when b{{display:block;font-size:20px;color:var(--teal)}}
.d-when small{{font-size:12px;color:#3b5654}}
.d-what b{{display:block;font-size:17px}}
.d-what span{{font-size:14px;color:#3b5654}}
.dates-note{{margin:16px 4px 0;font-size:15px;color:#3b5654}}
/* footer */
.foot{{margin-top:56px;background:var(--deep);color:var(--foam);padding:36px 0 calc(36px + env(safe-area-inset-bottom));text-align:center}}
.foot p{{margin:0 0 8px}}
.foot a{{color:var(--sky);font-weight:700}}
.toplink{{position:fixed;right:14px;bottom:calc(14px + env(safe-area-inset-bottom));z-index:5;background:var(--deep);color:#fff;text-decoration:none;font-weight:700;font-size:14px;padding:10px 14px;border-radius:99px;box-shadow:0 8px 20px rgba(0,0,0,.25);opacity:0;pointer-events:none;transition:opacity .3s}}
.toplink.show{{opacity:1;pointer-events:auto}}
@media (min-width:700px){{.step-main{{grid-template-columns:auto 1fr auto;grid-template-areas:"ic txt cta";padding-right:66px}}.step-cta{{justify-self:end}}.vol{{grid-template-columns:1fr 1fr 1fr}}}}
@media (max-width:360px){{.extras{{grid-template-columns:1fr}}.dates li{{grid-template-columns:80px 1fr}}}}
@media (prefers-reduced-motion:reduce){{.stop{{opacity:1;transform:none;transition:none}}.bubble,.waves .w2{{animation:none;display:none}}html{{scroll-behavior:auto}}}}
</style>
</head>
<body>
<a class="skip" href="#start">Skip to the links</a>
<header class="hero">
  <picture><source type="image/webp" srcset="{c['bg']}.webp"><img src="{c['bg']}.jpg" alt="" decoding="async" fetchpriority="high"></picture>
  <div class="wrap">
    <div class="brandrow"><a href="/" aria-label="Encore Performing Arts home">{brand}</a><span class="pill-sm">Parent Meeting</span></div>
    <img class="show-logo" src="{c['logo']}" alt="{e(c['show'])}">
    <h1>Welcome, families!</h1>
    <ul class="meet"><li>{e(m['day'])}</li><li>{e(m['time'])}</li><li>{e(m['place'])}</li></ul>
  </div>
  <svg class="waves" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path class="w2" d="M0 30 C 240 0 480 60 720 30 C 960 0 1200 60 1440 30 L1440 60 L0 60 Z"/><path d="M0 40 C 260 10 520 70 780 38 C 1040 6 1260 52 1440 34 L1440 60 L0 60 Z"/></svg>
</header>

<main id="main">
<section class="wrap start" id="start" aria-labelledby="start-h">
  <div class="card">
    <div class="card-h"><h2 id="start-h">Start here</h2><span id="progLabel">0 of 4 done</span></div>
    <ol class="steps">{step_html}</ol>
    <div class="prog" aria-hidden="true"><span id="progBar"></span></div>
    <p class="prog-note" id="progNote">Tap the circle when you finish each one.</p>
  </div>
  <div class="extras">
    <a href="{e(c['castcards'])}" target="_blank" rel="noopener" data-track="castcards">{ICON['photo']}<span>Cast cards<small>Download from Google Drive</small></span></a>
    <a href="{e(c['showpage'])}" data-track="showpage">{ICON['info']}<span>Show info<small>Cast, dates and tickets</small></span></a>
  </div>
</section>

<section class="sec" id="agenda" aria-labelledby="agenda-h">
  <div class="wrap">
    <p class="kicker">Tonight</p>
    <h2 class="h2" id="agenda-h">The meeting, step by step</h2>
    <p class="lede">Scroll along as we go. Every stop is short, and there is time for your questions at the end.</p>
    <div class="clock"><svg class="ring" viewBox="0 0 52 52" aria-hidden="true"><circle cx="26" cy="26" r="22" fill="none" stroke="rgba(143,216,214,.25)" stroke-width="6"/><circle id="ring" cx="26" cy="26" r="22" fill="none" stroke="{p['sky']}" stroke-width="6" stroke-linecap="round" stroke-dasharray="138.2" stroke-dashoffset="138.2" transform="rotate(-90 26 26)"/></svg><div><b>{total} minutes</b><br><span>{len(c['agenda'])} quick stops</span></div></div>
    <ol class="stops" id="stops">{stops}</ol>
  </div>
</section>

<section class="sec" id="help" aria-labelledby="help-h">
  <div class="wrap">
    <p class="kicker">Get involved</p>
    <h2 class="h2" id="help-h">Interested in helping?</h2>
    <p class="lede">Our shows are built by families. Pick a team and we will reach out with the details.</p>
    <ul class="vol">{vol}</ul>
  </div>
</section>

<section class="sec" id="dates" aria-labelledby="dates-h">
  <div class="wrap">
    <p class="kicker">Mark your calendar</p>
    <h2 class="h2" id="dates-h">Key dates*</h2>
    <ul class="dates">{dates}</ul>
    <p class="dates-note">*Dates and times may vary, so please always refer to BAND for the current schedule.</p>
  </div>
</section>
</main>

<footer class="foot">
  <div class="wrap">
    <p>Questions? We are here to help.</p>
    <p><a href="mailto:hello@encorepa.org">hello@encorepa.org</a> &middot; <a href="tel:+14354140049">(435) 414-0049</a></p>
  </div>
</footer>
<a class="toplink" id="toplink" href="#start">Links &uarr;</a>

<script>
(function(){{
  var KEY='encore-parent-{c['slug']}', done={{}};
  try{{done=JSON.parse(localStorage.getItem(KEY)||'{{}}')}}catch(e){{done={{}}}}
  var steps=[].slice.call(document.querySelectorAll('.step')),bar=document.getElementById('progBar'),lab=document.getElementById('progLabel'),note=document.getElementById('progNote');
  function paint(){{
    var n=0;steps.forEach(function(s){{var on=!!done[s.dataset.step];s.classList.toggle('is-done',on);s.querySelector('.step-done').setAttribute('aria-pressed',on);if(on)n++}});
    bar.style.width=(n/steps.length*100)+'%';lab.textContent=n+' of '+steps.length+' done';
    note.textContent=n===steps.length?'All set. Thank you, and welcome to the show!':'Tap the circle when you finish each one.';
  }}
  steps.forEach(function(s){{s.querySelector('.step-done').addEventListener('click',function(){{done[s.dataset.step]=!done[s.dataset.step];try{{localStorage.setItem(KEY,JSON.stringify(done))}}catch(e){{}}paint()}})}});
  paint();
  document.querySelectorAll('[data-track]').forEach(function(a){{a.addEventListener('click',function(){{if(window.gtag)gtag('event','parent_meeting_link',{{link:a.dataset.track,show:'{c['slug']}'}})}})}});
  var stops=[].slice.call(document.querySelectorAll('.stop')),ring=document.getElementById('ring'),top=document.getElementById('toplink');
  if('IntersectionObserver' in window){{
    var io=new IntersectionObserver(function(es){{es.forEach(function(x){{if(x.isIntersecting){{x.target.classList.add('in');io.unobserve(x.target)}}}})}},{{rootMargin:'0px 0px -12% 0px'}});
    stops.forEach(function(s){{io.observe(s)}});
  }}else{{stops.forEach(function(s){{s.classList.add('in')}})}}
  function onScroll(){{
    var list=document.getElementById('stops'),r=list.getBoundingClientRect(),vh=innerHeight;
    var f=Math.min(1,Math.max(0,(vh*0.6-r.top)/r.height));ring.style.strokeDashoffset=138.2*(1-f);
    top.classList.toggle('show',scrollY>document.getElementById('agenda').offsetTop-200);
  }}
  addEventListener('scroll',onScroll,{{passive:true}});onScroll();
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches){{
    var h=document.querySelector('.hero');for(var i=0;i<9;i++){{var b=document.createElement('span');b.className='bubble';var s=6+Math.random()*16;b.style.cssText='width:'+s+'px;height:'+s+'px;left:'+(Math.random()*100)+'%;animation-duration:'+(7+Math.random()*8)+'s;animation-delay:-'+(Math.random()*10)+'s';h.appendChild(b)}}
  }}
}})();
</script>
{conv}
</body>
</html>
'''
    open(R + c['slug'] + '.html', 'w', encoding='utf-8').write(out)

    import qrcode
    from qrcode.constants import ERROR_CORRECT_Q
    os.makedirs(R + 'img/qr', exist_ok=True)
    q = qrcode.QRCode(error_correction=ERROR_CORRECT_Q, box_size=24, border=2)
    q.add_data(f'{SITE}/{c["slug"]}?utm_source=qr&utm_medium=print&utm_campaign=parent_meeting')
    q.make(fit=True)
    q.make_image(fill_color=c['pal']['deep'], back_color='white').save(R + f'img/qr/{c["slug"]}.png')
    print('wrote', c['slug'])

for c in SHOWS:
    build(c)
