#!/usr/bin/env python3
"""Build a show's performance information page once the show is cast.

Routine (Adam, 2026-12-24): as soon as a show is cast, its audition page
(/<slug>) and registration page are hidden (301 to the new page in
_redirects) and every link on the site that pointed at them moves to the
show information page this script writes: /<slug>-tickets.

The page carries the show, the director and creative team, the cast list,
performances and where to get tickets. It is built on
a-christmas-carol-tickets.html, the live ticket page template: head, nav,
footer, Google tag, ThunderTix conversion listener, the "A welcoming house"
code of conduct and the seller statement all come from that file.

To add a show: add a dict to SHOWS and run

    python3 _build/show_info_page.py

Data sources:
  * dates, times, prices, sensory, ASL: "2026/2027 Schedule Source of Truth",
    tab "2027 Show Information"
  * cast and creative team: the show's Production Sheet, tabs Casting and
    Program Information
  * TIX: the ThunderTix event URL. None means tickets are not on sale yet;
    the page then says "Tickets on sale soon" and shows no Buy buttons.
    When the event goes live, set TIX and rerun.
"""
import html, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / "a-christmas-carol-tickets.html").read_text()
SITE = "https://www.encorepa.org"

SHOWS = [
 dict(
  slug="little-mermaid", page="little-mermaid-tickets",
  title="Disney\u2019s The Little Mermaid Jr.", short="The Little Mermaid Jr.", year="2027",
  program="Junior Series", ages="6 to 13",
  palette=("#2a7178", "#1f585e", "#8fd8d6", "#08201f"),
  banner="/img/shows/little-mermaid/underwater-bg", banner_pos="50% 40%",
  banner_alt="Sunlight streaming down through deep blue water",
  logo="/img/shows/little-mermaid/little-mermaid-logo-lite.svg",
  art="/img/shows/little-mermaid/band", art_alt="Encore presents Disney\u2019s The Little Mermaid logo, under the sea",
  og="/img/shows/little-mermaid/og.jpg",
  price="$15", price_note="Every seat, every performance", tix=None,
  dates_label="Feb 3\u20136", dates_long="February 3 to 6, 2027",
  lede="Five performances at the historic Electric Theater, February 3 to 6, 2027, plus a free sensory-friendly performance. Performed by Encore\u2019s Junior Series Young Artists, ages 6 to 13.",
  about_h="Part of <em>that world</em>.",
  about=["Ariel is a mermaid princess who longs for a world beyond the water. When she falls for Prince Eric, she strikes a bargain with the sea witch Ursula: her voice for a chance to walk on land. Flounder, Sebastian, Scuttle and King Triton are all swept up in what follows.",
         "Disney\u2019s The Little Mermaid Jr. is the one-hour version of the musical, with the songs families know by heart, including Part of Your World, Under the Sea and Kiss the Girl. Every role on stage is played by an Encore Young Artist between 6 and 13 years old."],
  team_lede="Directed by Bridget Arias Cunningham, who led Matilda Jr. and Shrek the Musical Kids for Encore. Bridget is known for building welcoming, supportive rehearsal rooms where every Young Artist can explore and grow.",
  team=[("Bridget Arias Cunningham", "Director", None), ("Michelle Hancock", "Music Director", None),
        ("Emma Schmitt", "Choreographer", None), ("Addy Popkes", "Choreographer", None),
        ("Nicole Ram", "Stage Manager", None)],
  cast_lede="Two casts, Wave and Tide, share the run. Every Young Artist here is part of the company bringing the sea, the shore and the palace to life.",
  casts=("Wave cast", "Tide cast"),
  cast=[("Ariel", "Malia H", "Taylor T"), ("Prince Eric", "Chase S", "Evan R"), ("Ursula", "Clover J", "Hazel D"),
        ("King Triton", "Kingston B", "Kate F"), ("Sebastian", "Gevi B", "Whitney J"), ("Flounder", "Brooks M", "Jayven C"),
        ("Scuttle", "Rylee P", "Ella E"), ("Grimsby", "Max O", "Yan S"), ("Flotsam", "Arlo J", "Magdalena T"),
        ("Jetsam", "Paisley T", "Lainee H"), ("Aquata", "Emery M", "Lyza R"), ("Andrina", "Adeline M", "Livy B"),
        ("Arista", "Noelle Y", "Cozi G"), ("Atina", "Mia F", "Courtlyn H"), ("Adella", "Brielle S", "Harper G"),
        ("Allana", "Alice B", "Violet F"), ("Pilot", "Carrie H", "Zuri L"), ("Carlotta", "Carrie H", "Zuri L"),
        ("Ensemble", "Juliette G, Novalee R, Stormy B, Ella M, Roslyn M, Brooklyn F, Laylee M, Brylee L, Kollins W, Remi H, Violet C, Brielle S, Savanna F, Zachary F, Elle M, Emery S, Willamina Y, Lucy B",
                     "William G, Kezia T, Alyssa C, Francis L, Addison O, Drew D, Eleanor D, Luca R, Oliver R, Fiona C, Lennon B, Scout L, Zoey H, Brooklyn G, Ellie S, Mayzie L, Lucy L, Kate J")],
  perfs=[
   {"start": "2027-02-02T17:00:00-07:00", "time": "5:00pm", "tags": ["Sensory-friendly", "Free with reservation"], "free": True},
   {"start": "2027-02-03T19:00:00-07:00", "time": "7:00pm", "tags": ["Opening night"]},
   {"start": "2027-02-04T19:00:00-07:00", "time": "7:00pm", "tags": []},
   {"start": "2027-02-05T19:00:00-07:00", "time": "7:00pm", "tags": []},
   {"start": "2027-02-06T14:00:00-07:00", "time": "2:00pm", "tags": ["Matinee"]},
   {"start": "2027-02-06T19:00:00-07:00", "time": "7:00pm", "tags": ["Closing night"]}],
  perf_note="Evening performances Wednesday to Friday at 7:00pm, and Saturday at 2:00 and 7:00pm. The free sensory-friendly performance is Tuesday, February 2 at 5:00pm. All performances are at the historic Electric Theater, 68 E Tabernacle St, St. George. Doors open thirty minutes before curtain. The show is double cast, Wave and Tide; which cast performs each date will be listed here when tickets go on sale.",
  asl=None,
  cta_h="Come under the sea with us",
  faq=[("When are performances?", "Performances run February 3 to 6, 2027 at the historic Electric Theater in St. George: Wednesday to Friday at 7:00pm and Saturday at 2:00pm and 7:00pm. There is a free sensory-friendly performance on Tuesday, February 2 at 5:00pm."),
       ("How much are tickets?", "Tickets are $15. Discounted pricing is available for students, military, veterans, seniors and groups. Call (435) 414-0049 ext. 103."),
       ("Who is in the show?", "Encore Junior Series Young Artists ages 6 to 13, directed by Bridget Arias Cunningham."),
       ("Where is the theater?", "The historic Electric Theater, 68 E Tabernacle Street, St. George, Utah 84770. Doors open thirty minutes before curtain.")],
 ),
]

def e(s): return html.escape(s, quote=False)
def ea(s): return html.escape(s, quote=True)

def initials(name):
    w = [x for x in re.split(r"\s+", name) if x[:1].isalpha()]
    return (w[0][0] + w[-1][0]).upper() if len(w) > 1 else w[0][:2].upper()

def pic(base, alt, extra=""):
    return (f'<picture><source type="image/webp" srcset="{base}.webp"><img {extra}src="{base}.jpg" '
            f'alt="{ea(alt)}" loading="lazy" decoding="async"></picture>')

def jsonld(s, url):
    tix = s["tix"]
    offer_url = tix or url
    avail = "https://schema.org/InStock" if tix else "https://schema.org/PreSale"
    sub = []
    for p in s["perfs"]:
        ev = {"@type": "TheaterEvent",
              "name": s["short"] + (": Sensory-Friendly Performance" if p.get("free") else ""),
              "startDate": p["start"], "location": {"@id": SITE + "/#venue"},
              "performer": {"@id": SITE + "/#organization"}}
        if not p.get("free"):
            ev["offers"] = {"@type": "Offer", "url": offer_url, "price": s["price"].strip("$"),
                            "priceCurrency": "USD", "availability": avail}
        sub.append(ev)
    paid = [p for p in s["perfs"] if not p.get("free")]
    g = [
     {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": f'{s["title"]}, Show Information',
      "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": url + "#event"}, "inLanguage": "en-US"},
     {"@type": "TheaterEvent", "@id": url + "#event", "name": s["title"],
      "description": s["lede"], "url": url, "image": SITE + s["og"],
      "startDate": paid[0]["start"], "endDate": paid[-1]["start"],
      "eventStatus": "https://schema.org/EventScheduled",
      "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
      "location": {"@id": SITE + "/#venue"}, "organizer": {"@id": SITE + "/#organization"},
      "performer": {"@id": SITE + "/#organization"},
      "director": {"@type": "Person", "name": next(n for n, r, _ in s["team"] if r == "Director")},
      "offers": {"@type": "Offer", "url": offer_url, "price": s["price"].strip("$"), "priceCurrency": "USD", "availability": avail},
      "subEvent": sub},
    ]
    # organization, venue and website nodes are copied from the template unchanged
    tpl = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', TEMPLATE, re.S).group(1))
    for node in tpl["@graph"]:
        if node.get("@id") in (SITE + "/#organization", SITE + "/#venue", SITE + "/#website"):
            g.append(node)
    g.append({"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Tickets", "item": SITE + "/tickets"},
        {"@type": "ListItem", "position": 3, "name": s["short"], "item": url}]})
    g.append({"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faq"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False)

def build(s):
    url = f'{SITE}/{s["page"]}'
    t = TEMPLATE
    main_s, main_e = t.index('<main id="main">'), t.index("</main>")
    head, main, tail = t[:main_s], t[main_s:main_e], t[main_e:]

    # ---------- head ----------
    title = f'{s["short"]} {s["year"]}: Cast, Tickets and Show Info | Encore'
    desc = (f'{s["title"]} at the historic Electric Theater in St. George, {s["dates_long"]}. '
            f'Tickets {s["price"]}. Meet the cast and director.')
    head = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", head)
    head = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*', lambda m: m.group(1) + ea(desc), head)
    head = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*', lambda m: m.group(1) + ea(title), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta (?:property|name)="(?:og:image|twitter:image)" content=")[^"]*', lambda m: m.group(1) + SITE + s["og"], head)
    head = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda m: m.group(1) + ea(f'Encore Performing Arts presents {s["title"]} at the Electric Theater in St. George, Utah'), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: f'<script type="application/ld+json">{jsonld(s, url)}</script>', head, flags=re.S)
    t_, d, sk, sl = s["palette"]
    extra = (f'<style id="show-palette">:root{{--teal:{t_};--teal-d:{d};--sky:{sk};--slate:{sl}}}'
             '.pb-logo{display:block;width:min(420px,78%);height:auto;margin:0 0 18px}'
             '.help.two{grid-template-columns:repeat(2,1fr)}@media(max-width:980px){.help.two{grid-template-columns:1fr}}'
             '.cast-table tbody td{line-height:1.5}.team{grid-template-columns:repeat(auto-fill,minmax(170px,1fr))}'
             '.pb-acts .pf-soon{display:inline-flex;padding:0 22px;height:52px;margin:0;border-color:rgba(255,255,255,.6);color:#fff}@media(max-width:560px){.pb-acts .pf-soon{width:100%;justify-content:center}}'
             '</style>\n')
    head = head.replace("</head>", extra + "</head>", 1)

    # ---------- main ----------
    help_block = main[main.index('<section class="sec" aria-labelledby="help-h">'):main.index('<section class="sec" aria-labelledby="gal-h"')]
    if not s["asl"]:
        help_block = re.sub(r'<article class="hc">(?:(?!</article>).)*?<h3>ASL interpreted</h3>.*?</article>', "", help_block, flags=re.S)
        help_block = help_block.replace('<div class="help">', '<div class="help two">', 1)
    if not s["tix"]:
        help_block = help_block.replace("<p class=\"kicker\">Before you buy</p>", "<p class=\"kicker\">Before you go</p>")
        # nothing to exchange yet: the "Switch dates" form comes back when TIX is set
        help_block = re.sub(r'\s*<div class="change" id="change">.*?<div class="form-slot">.*?</div>\s*</div>\s*</div>', "", help_block, flags=re.S)
        help_block = help_block.replace("Discounts, quieter performances, and help if your plans change.", "Discounts and quieter performances.")

    tix = s["tix"]
    n_paid = sum(1 for p in s["perfs"] if not p.get("free"))
    n_free = len(s["perfs"]) - n_paid
    status = "Tickets on sale" if tix else "Tickets on sale soon"
    buy = (f'<a class="pill" href="{tix}" target="_blank" rel="noopener" data-hide-closed>Buy tickets</a>' if tix
           else '<span class="pf-soon" data-hide-closed>Tickets on sale soon</span>')
    director = next(n for n, r, _ in s["team"] if r == "Director")

    team_html = "".join(
        f'<li class="tm"><div class="tm-ph">'
        + (pic(ph, f"Portrait of {n}", 'data-focus="auto" ') if ph else f'<span class="tm-init" aria-hidden="true">{initials(n)}</span>')
        + f'</div><h3>{e(n)}</h3><p>{e(r)}</p></li>' for n, r, ph in s["team"])
    casts = s.get("casts") or ("Young Artist",)
    cast_rows = "".join('<tr><th scope="row">' + e(row[0]) + "</th>" + "".join(f"<td>{e(n)}</td>" for n in row[1:]) + "</tr>" for row in s["cast"])
    cast_head = "".join(f'<th scope="col"><span{" class=\"plum\"" if i else ""}></span>{e(c)}</th>' for i, c in enumerate(casts))

    main = f'''<main id="main">
<section class="pbanner" data-par-host>
  <div class="pb-ph" data-par="0.35" style="--pos:{s["banner_pos"]}"><picture><source type="image/webp" srcset="{s["banner"]}.webp"><img src="{s["banner"]}.jpg" alt="{ea(s["banner_alt"])}" fetchpriority="high" decoding="async"></picture></div>
  <div class="wrap pb-in" data-par="0.14" data-par-fade>
    <p class="kicker">{s["program"]} &middot; {status} &middot; {s["price"]}</p>
    <img class="pb-logo" src="{s["logo"]}" alt="" aria-hidden="true">
    <h1>{e(s["title"])}</h1>
    <p class="lede">{e(s["lede"])}</p>
    <div class="pb-acts">{buy}<a class="pill pill-light" href="#performances">Choose a performance</a><a class="pill pill-light" href="#cast">Meet the cast</a></div>
        <p class="seller-note">Encore Performing Arts produces this show. Tickets are sold only through our box office, at face value.</p>
  </div>
  <svg class="wave" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 C 360 0 760 130 1080 60 C 1240 26 1360 40 1440 52 L1440 120 L0 120 Z"/></svg>
</section>


<section class="facts-wrap" aria-label="At a glance">
  <div class="wrap"><div class="facts"><div class="fact"><small>Dates</small><b>{s["dates_label"]}</b><span>{s["year"]}</span></div><div class="fact"><small>Tickets</small><b>{s["price"]}</b><span>{s["price_note"]}</span></div><div class="fact"><small>Performances</small><b>{n_paid}{f" + {n_free}" if n_free else ""}</b><span>{"Plus a free sensory-friendly show" if n_free == 1 else (f"Plus {n_free} free sensory-friendly shows" if n_free else "At the Electric Theater")}</span></div><div class="fact"><small>Director</small><b>{e(director.split()[0])} {e(director.split()[-1])}</b><span>{s["program"]}, ages {s["ages"]}</span></div></div></div>
</section>

<section class="sec" id="performances" aria-labelledby="perf-h">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">{status}</p><h2 class="h2" id="perf-h">Choose your <em>performance</em></h2></div>
      <p class="lede">{"Pick a date and buy through our box office." if tix else "Tickets go on sale soon. Check back here, or call the box office to be first in line."}</p>
    </div>
    <ul class="perfs" id="perfList" data-next="/tickets"></ul>
    <p class="perf-note">{e(s["perf_note"])}</p>
  </div>
</section>

<section class="sec" id="cast" aria-labelledby="cast-h" style="padding-top:0">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">The company</p><h2 class="h2" id="cast-h">Meet the <em>cast</em></h2></div>
      <p class="lede">{e(s["cast_lede"])}</p>
    </div>
    <div class="cast-wrap"><table class="cast-table"><caption>{e(s["short"])} {s["year"]} cast, by role{(" for the " + " and the ".join(casts)) if len(casts) > 1 else ""}</caption>
      <thead><tr><th scope="col">Role</th>{cast_head}</tr></thead>
      <tbody>{cast_rows}</tbody></table></div>
    <p class="cast-note">If you spot an error in a name or a role, email <a href="mailto:production@encorepa.org">production@encorepa.org</a> and we will fix it.</p>
  </div>
</section>
<section class="sec" aria-labelledby="about-h" style="padding-top:0">
  <div class="wrap about-grid">
    <div>
      <p class="kicker">About the show</p>
      <h2 class="state" id="about-h">{s["about_h"]}</h2>
      {"".join(f'<p class="about-copy">{e(p)}</p>' for p in s["about"])}
    </div>
    <div class="art">{pic(s["art"], s["art_alt"])}</div>
  </div>
</section>

<section class="team-band" aria-labelledby="team-h">
  <svg class="wave wave-top" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0 L1440 0 L1440 14 C 1100 50 760 6 420 30 C 240 42 100 36 0 22 Z"/></svg>
  <div class="wrap" style="padding-top:clamp(70px,7vw,110px)">
    <div class="split-head">
      <div><p class="kicker">Director &amp; creative team</p><h2 class="h2" id="team-h">Who brings it <em>to life</em></h2></div>
      <p class="lede">{e(s["team_lede"])}</p>
    </div>
    <ul class="team">{team_html}</ul>
  </div>
  <svg class="wave wave-bot" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 80 L0 48 C 300 24 640 70 980 46 C 1200 30 1340 28 1440 36 L1440 80 Z"/></svg>
</section>

{help_block}
<section class="cta" aria-labelledby="cta-h">
'''
    cta = TEMPLATE[TEMPLATE.index('<section class="cta" aria-labelledby="cta-h">'):TEMPLATE.index("</main>")]
    cta_inner = cta[len('<section class="cta" aria-labelledby="cta-h">\n'):]
    cta_inner = re.sub(r'<h2 id="cta-h">.*?</h2>', f'<h2 id="cta-h">{e(s["cta_h"])}</h2>', cta_inner, flags=re.S)
    cta_inner = re.sub(r'(<h2 id="cta-h">.*?</h2>\s*<p[^>]*>).*?(</p>)',
                       lambda m: m.group(1) + e(f'{s["title"]}, {s["dates_long"]}, at the historic Electric Theater.') + m.group(2), cta_inner, flags=re.S)
    cta_inner = re.sub(r'href="https://[a-z.]*thundertix[^"]*"[^>]*>Buy tickets</a>',
                       (f'href="{tix}" target="_blank" rel="noopener">Buy tickets</a>' if tix else 'href="#performances">See performances</a>'), cta_inner)
    cta_inner = re.sub(r'<div class="cta-ph">.*?</div>',
                       f'<div class="cta-ph">{pic(s.get("cta_photo", s["banner"]), "")}</div>', cta_inner, count=1, flags=re.S)
    if not tix:
        cta_inner = re.sub(r'\s*<p style="font-size:15px[^"]*">Tickets are sold through ThunderTix[^<]*</p>', "", cta_inner)
    main += cta_inner

    # ---------- tail: performance data and renderer ----------
    show = {"tix": tix, "perfs": [dict(p, cast="") for p in s["perfs"]]}
    tail = re.sub(r"<script>\s*/\* SHOW:.*?</script>",
                  "<script>\n/* SHOW: one object per performance, in curtain order. tix null = not on sale yet.\n   Built by _build/show_info_page.py. */\nwindow.SHOW = "
                  + json.dumps(show, ensure_ascii=False, indent=1) + ";\n</script>", tail, count=1, flags=re.S)
    tail = tail.replace(
        "var btn=p.free?(p.link?'<a class=\"pill pill-o\" href=\"'+p.link+'\">Reserve free seats</a>':'<span class=\"pf-soon\">Reservations open soon</span>'):'<a class=\"pill\" href=\"'+SHOW.tix+'\" target=\"_blank\" rel=\"noopener\">Tickets</a>';",
        "var btn=p.free?(p.link?'<a class=\"pill pill-o\" href=\"'+p.link+'\">Reserve free seats</a>':'<span class=\"pf-soon\">Reservations open soon</span>'):(SHOW.tix?'<a class=\"pill\" href=\"'+SHOW.tix+'\" target=\"_blank\" rel=\"noopener\">Tickets</a>':'<span class=\"pf-soon\">On sale soon</span>');")
    assert "On sale soon" in tail, "perf renderer changed in the template; update the replace above"
    if "elfsight-app" not in main:
        head = head.replace('<script src="https://elfsightcdn.com/platform.js" async></script>\n', "")
    return head + main + tail

if __name__ == "__main__":
    for s in SHOWS:
        out = ROOT / f'{s["page"]}.html'
        out.write_text(build(s))
        print("wrote", out.name)
    subprocess.run([sys.executable, str(ROOT / "_build/face_focus.py")] + [f'{s["page"]}.html' for s in SHOWS], cwd=ROOT)
