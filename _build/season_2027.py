#!/usr/bin/env python3
"""Build the 2027 season info pages and the /season overview in the 2027 design.

Data comes from the Google Sheet "2026/2027 Schedule Source of Truth",
tab "2027 Show Information" (read 2026-12-19). Edit SHOWS below, then run:

    python3 _build/season_2027.py

Shell (head, nav, footer, Google tag, conversion script) is taken from
a-christmas-carol-tickets.html so these pages match the live design.
Registration: only shows with REG set get a Register button. A show with
REG = None shows "Registration opens soon" with no link (CLAUDE.md rule).
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SA = "St. George Academy, 380 E 3090 S, Washington"
ET = "the Electric Theater, 68 E Tabernacle St, St. George"

SHOWS = [
 dict(slug="little-mermaid", title="Disney\u2019s The Little Mermaid Jr.", short="The Little Mermaid Jr.", logo="little-mermaid",
      program="Junior Series", ages="6 to 13", fee="$295", season="Winter 2027",
      photo="/img/shows/little-mermaid/band", pos="50% 45%", alt="Young Artists in an underwater scene from The Little Mermaid", aud="Complete",
      og="/img/shows/little-mermaid/og.jpg",
      syn="Ariel longs for a world beyond the water, and strikes a bargain with the sea witch Ursula to get there. Flounder, Sebastian and King Triton are all caught up in what follows.",
      start="2027-02-03", end="2027-02-06", perf_label="Feb 3\u20136", reg=None, closed=True,
      rows=[("Dec 11 &amp; 12", "<b>Auditions</b> are complete. Thank you to every Young Artist who auditioned."),
            ("Mon, Jan 4", "<b>Parent meeting</b> at 5:30pm, St. George Academy"),
            ("Jan 4 to 28", "<b>Rehearsals</b> Monday to Thursday 6:30 to 8:30pm and Saturdays 10am to 1pm, at the Electric Theater"),
            ("Jan 29 to Feb 2", "<b>Tech rehearsals</b> at the Electric Theater"),
            ("Tue, Feb 2", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("Feb 3 to 6", "<b>Performances</b> Wednesday to Friday at 7:00pm, Saturday at 2:00 and 7:00pm")]),
 dict(slug="little-shop", title="Little Shop of Horrors", short="Little Shop of Horrors", logo="little-shop",
      program="Signature Series", ages="15 to 18", fee="$395", season="Spring 2027",
      photo="/img/gallery/hadestown-company", pos="50% 40%", alt="Teen Young Artists performing as a company on the Encore stage", aud="Jan 6 &amp; 7", og="/img/shows/little-shop/og.jpg",
      syn="Seymour works in a failing flower shop on Skid Row until a strange plant makes him famous. The plant wants something in return, and it is not plant food. Sharp, funny and a little bit dark.",
      start="2027-03-18", end="2027-03-22", perf_label="Mar 18\u201322", reg="/little-shop-registration",
      rows=[("Wed, Jan 6", "<b>Vocal auditions,</b> 6:00 to 9:00pm, St. George Academy"),
            ("Thu, Jan 7", "<b>Dance call,</b> 6:00 to 9:00pm, St. George Academy"),
            ("Fri, Jan 8", "<b>Callbacks</b> by invitation, 5:00 to 9:00pm, St. George Academy"),
            ("Tue, Jan 19", "<b>Parent meeting,</b> 5:30 to 6:30pm, St. George Academy"),
            ("Jan 19 to Mar 10", "<b>Rehearsals</b> Monday to Wednesday 6:30 to 9:30pm, Fridays 5:00 to 9:00pm and Saturdays 9am to 1pm, at St. George Academy"),
            ("Mar 12 to 17", "<b>Tech rehearsals</b> at the Electric Theater"),
            ("Wed, Mar 17", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("Mar 18 to 22", "<b>Performances</b> Thursday and Friday at 7:00pm, Saturday at 2:00 and 7:00pm, Monday at 7:00pm")]),
 dict(slug="bright-lights-of-broadway", title="Bright Lights of Broadway", short="Bright Lights of Broadway", logo="bright-lights",
      program="Aspire Performing Co.", ages="5 to 18", fee="$395", season="Spring 2027",
      photo="/img/aspire/aspire-11", pos="50% 80%", alt="Aspire Performing Co. Young Artists reaching skyward on the Electric Theater stage", aud="Complete",
      og=None,
      syn="Aspire Performing Co.\u2019s spring showcase: a song and dance celebration of the biggest numbers on Broadway, performed by Young Artists ages 5 to 18 as one company.",
      start="2027-04-23", end="2027-04-24", perf_label="Apr 23 &amp; 24", reg="/aspire-registration", more="/aspire-performing-co",
      rows=[("Dec 14 &amp; 15", "<b>Auditions</b> at the Electric Theater"),
            ("Thu, Jan 14", "<b>Season launch</b> at 6:00pm, Electric Theater"),
            ("Thursdays", "<b>Weekly rehearsals</b> through April 15, in a 2-hour window between 4:00 and 8:00pm depending on group"),
            ("Apr 19 to 22", "<b>Tech rehearsals,</b> 4:00 to 9:00pm"),
            ("Thu, Apr 22", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("Apr 23 &amp; 24", "<b>Performances</b> Friday and Saturday at 5:00 and 7:30pm")]),
 dict(slug="charlie-and-the-chocolate-factory", title="Roald Dahl\u2019s Charlie and the Chocolate Factory", short="Charlie and the Chocolate Factory", logo="charlie",
      program="Emerging Artists", ages="11 to 15", fee=None, season="Spring 2027",
      photo="/img/gallery/matilda-blocks", pos="50% 40%", alt="Young Artists performing on the Encore stage", aud="Feb 20", og=None,
      syn="Charlie Bucket finds the last golden ticket and walks into Willy Wonka\u2019s factory with four other winners. Only one of them is going to understand what the prize really is.",
      start="2027-05-06", end="2027-05-08", perf_label="May 6\u20138", reg=None,
      rows=[("Sat, Feb 20", "<b>Vocal auditions</b> 10am to 2pm and <b>dance call</b> 2:00 to 4:00pm, St. George Academy"),
            ("Mon, Feb 22", "<b>Callbacks</b> by invitation, 4:00 to 9:00pm, St. George Academy"),
            ("Mon, Mar 1", "<b>Parent meeting,</b> 5:30 to 6:30pm, St. George Academy"),
            ("Mar 1 to Apr 29", "<b>Rehearsals</b> Monday to Thursday 6:30 to 8:30pm and Saturdays 10am to 1pm, at St. George Academy"),
            ("May 1 to 5", "<b>Tech rehearsals</b> at the Electric Theater"),
            ("Wed, May 5", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("May 6 to 8", "<b>Performances</b> Thursday at 7:00pm, Friday at 5:00 and 7:00pm, Saturday at 2:00 and 7:00pm")]),
 dict(slug="finding-nemo", title="Disney and Pixar\u2019s Finding Nemo Jr.", short="Finding Nemo Jr.", logo="finding-nemo",
      program="Emerging Artists", ages="6 to 14", fee=None, season="Summer 2027",
      photo="/img/hero/moana", pos="50% 45%", alt="Young Artists in an ocean scene on the Encore stage", aud="May 15", og="/img/shows/finding-nemo/og.jpg",
      syn="Marlin loses Nemo to the open ocean and sets out to find him, with a forgetful blue tang named Dory alongside. Sharks, jellyfish and the long way home.",
      start="2027-07-17", end="2027-07-23", perf_label="Jul 17\u201323", reg=None,
      rows=[("Sat, May 15", "<b>Vocal auditions</b> 10am to 2pm and <b>dance call</b> 2:00 to 4:00pm, St. George Academy"),
            ("Mon, May 17", "<b>Callbacks</b> by invitation, 4:00 to 9:00pm, St. George Academy"),
            ("Mon, May 24", "<b>Parent meeting</b> at 5:30pm, St. George Academy"),
            ("May 24 to Jul 10", "<b>Rehearsals</b> at St. George Academy: May 24 to 28, 6:30 to 9:00pm, then weekdays 10am to 2pm"),
            ("Jul 12 to 16", "<b>Tech rehearsals</b> at the Electric Theater"),
            ("Fri, Jul 16", "<b>Sensory-friendly performance</b> at 4:00pm"),
            ("Jul 17 to 23", "<b>Performances</b> at 7:00pm: Saturday, July 17 and Monday to Friday, July 19 to 23")]),
 dict(slug="addams-family", title="The Addams Family", short="The Addams Family", logo="addams-family",
      program="Signature Series", ages="13 to 18", fee=None, season="Late summer 2027",
      photo="/img/gallery/thirteen-the-musical", pos="50% 40%", alt="Teen Young Artists performing on the Encore stage", aud="Jun 26", og="/img/shows/addams-family/og.jpg",
      syn="Wednesday brings her boyfriend and his very ordinary parents home to dinner, and asks her family to act normal for one night. It does not go well, which is the point.",
      start="2027-09-10", end="2027-09-18", perf_label="Sep 10\u201318", reg=None,
      rows=[("Sat, Jun 26", "<b>Vocal auditions</b> 10am to 2pm and <b>dance call</b> 2:00 to 4:00pm, St. George Academy"),
            ("Mon, Jun 28", "<b>Callbacks</b> by invitation, St. George Academy (time to be announced)"),
            ("Tue, Jul 6", "<b>Parent meeting</b> at 5:30pm, St. George Academy"),
            ("Jul 6 to Sep 2", "<b>Rehearsals</b> at St. George Academy (days and times to be announced)"),
            ("Sep 3 to 9", "<b>Tech rehearsals,</b> 4:00 to 9:00pm, Electric Theater"),
            ("Mon, Sep 13", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("Sep 10 to 18", "<b>Performances</b> at 7:00pm")]),
 dict(slug="villains-night-2027", title="Villains Night", short="Villains Night", logo="villains-night",
      program="Aspire Performing Co.", ages="5 to 18", fee=None, season="Fall 2027",
      photo="/img/hero/villains", pos="50% 40%", alt="Aspire Performing Co. in costume for Villains Night", aud="Jul 20", og=None,
      syn="Aspire Performing Co.\u2019s Halloween tradition returns: a song and dance celebration of musical theater\u2019s most iconic villains.",
      start="2027-10-28", end="2027-10-29", perf_label="Oct 28 &amp; 29", reg=None, more="/aspire-performing-co",
      rows=[("Tue, Jul 20", "<b>Vocal auditions,</b> 4:00 to 9:00pm, St. George Academy"),
            ("Wed, Jul 21", "<b>Dance call,</b> 10am to 1pm, St. George Academy"),
            ("Thu, Jul 22", "<b>Callbacks</b> by invitation, 10am to 1pm, St. George Academy"),
            ("Sat, Aug 14", "<b>Season launch</b> at 10:00am, Electric Theater"),
            ("Thursdays", "<b>Weekly rehearsals</b> from August 19, between 4:00 and 8:00pm, at the Electric Theater"),
            ("Oct 25 to 27", "<b>Tech rehearsals,</b> 4:00 to 9:00pm"),
            ("Wed, Oct 27", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("Oct 28 &amp; 29", "<b>Performances</b> at 5:00 and 7:30pm")]),
 dict(slug="annie", title="Annie Jr.", short="Annie Jr.", logo="annie",
      program="Junior Series", ages="7 to 13", fee=None, season="Fall 2027",
      photo="/img/gallery/period-grocers-scene", pos="50% 40%", alt="Young Artists in a period street scene on the Encore stage", aud="Sep 20", og=None,
      syn="Annie is sure her parents are coming back for her. Between Miss Hannigan\u2019s orphanage and Oliver Warbucks\u2019 mansion, she changes the minds of nearly everyone she meets.",
      start="2027-11-19", end="2027-11-20", perf_label="Nov 19 &amp; 20", reg=None,
      rows=[("Mon, Sep 20", "<b>Vocal auditions,</b> 5:00 to 9:00pm, St. George Academy"),
            ("Tue, Sep 21", "<b>Dance call,</b> 6:00 to 8:00pm, St. George Academy"),
            ("Wed, Sep 22", "<b>Callbacks</b> by invitation, 5:00 to 9:00pm, St. George Academy"),
            ("Sat, Sep 25", "<b>Parent meeting</b> at 9:30am, St. George Academy"),
            ("Sep 25 to Nov 13", "<b>Rehearsals</b> Monday to Thursday 6:30 to 8:30pm and Saturdays 10am to 1pm, at the Electric Theater"),
            ("Nov 15 to 18", "<b>Tech rehearsals,</b> 4:00 to 9:00pm"),
            ("Fri, Nov 19", "<b>Sensory-friendly performance</b> at 4:00pm"),
            ("Nov 19 &amp; 20", "<b>Performances</b> at 5:30 and 7:30pm")]),
 dict(slug="a-christmas-carol-2027", title="A Christmas Carol: A New Musical", short="A Christmas Carol", logo="christmas-carol",
      program="Show with a Pro", ages="7 to 18", fee=None, season="Christmas 2027",
      photo="/img/shows/cc-banner", pos="50% 40%", alt="The company of A Christmas Carol dancing in the snowy London street set", aud="Sep 27",
      og="/img/shows/a-christmas-carol-og.jpg",
      syn="Encore\u2019s own musical adaptation of Dickens, and our yearly Show with a Pro: Young Artists perform alongside professional actors who mentor them through the run. One night, three spirits, and a man given the chance to choose differently.",
      start="2027-11-29", end="2027-12-18", perf_label="Nov 29\u2013Dec 18", reg=None,
      rows=[("Mon, Sep 27", "<b>Vocal auditions,</b> 5:00 to 9:00pm, St. George Academy"),
            ("Tue, Sep 28", "<b>Dance call,</b> 6:00 to 8:00pm, St. George Academy"),
            ("Wed, Sep 29", "<b>Callbacks</b> by invitation, 5:00 to 9:00pm, St. George Academy"),
            ("Sat, Oct 2", "<b>Parent meeting</b> at 10:00am, St. George Academy"),
            ("Oct 2 to Nov 20", "<b>Rehearsals</b> at St. George Academy"),
            ("Nov 22 to 27", "<b>Tech rehearsals,</b> 4:00 to 9:00pm (none on Thanksgiving)"),
            ("Tue, Nov 30", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("Nov 29 to Dec 18", "<b>Performances</b> at 7:00pm, with 2:00pm Saturday matinees")]),
]

def e(s): return html.escape(s, quote=False)
def ea(s): return html.escape(s, quote=True)

SHELL = (ROOT / "a-christmas-carol-tickets.html").read_text()
STYLE = re.search(r"<style>(.*?)</style>", SHELL, re.S).group(1)
EXTRA_CSS = """
/* Season pages */
.event{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);background:var(--slate);color:var(--cream);border-radius:var(--r);overflow:hidden}
.event-ph{position:relative;min-height:420px}
.event-ph picture,.event-ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.event-b{padding:clamp(30px,4vw,56px)}
.event-b .kicker{color:var(--sky);margin-left:0}
.event-b h2{margin:6px 0 0}
.event-b > p{font-size:19px;line-height:1.5;font-weight:400;margin:18px 0 22px;color:var(--mist)}
.ev-logo{display:block;width:min(100%,380px);height:auto;max-height:200px;object-fit:contain;object-position:left center}
.ev-rows{list-style:none;margin:0 0 28px;padding:0;display:flex;flex-direction:column;gap:10px}
.ev-rows li{display:grid;grid-template-columns:140px 1fr;gap:12px;padding:12px 0;border-top:1px solid rgba(251,246,242,.16);font-size:16px;line-height:1.4}
.ev-rows small{font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--sky);padding-top:3px}
.ev-rows b{font-weight:700;color:#fff}
.ev-btns{display:flex;flex-wrap:wrap;gap:12px}
.ev-btns .pill{min-width:220px}
.pill-soon{background:transparent;border:2px dashed rgba(251,246,242,.5);color:var(--cream);cursor:default}
.event-b .note,.event-b .note a{font-size:15px;line-height:1.5;font-weight:400;color:var(--mist);margin:20px 0 0}
.event-b .note a{color:#fff;font-weight:700;text-decoration:underline;text-underline-offset:3px}
.art-logo{display:flex;align-items:center;justify-content:center;background:#0f0f10;padding:clamp(28px,4vw,56px)}
.art-logo img{width:100%;height:auto;max-height:340px;object-fit:contain}
.season-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.sz{display:flex;flex-direction:column;background:#0f0f10;color:var(--cream);border-radius:24px;overflow:hidden;text-decoration:none;transition:transform .2s}
.sz:hover{transform:translateY(-4px)}
.sz-logo{display:flex;align-items:center;justify-content:center;height:190px;padding:22px}
.sz-logo img{max-width:100%;max-height:100%;object-fit:contain}
.sz-b{padding:18px 22px 22px;background:var(--slate);flex:1;display:flex;flex-direction:column;gap:6px}
.sz-b small{font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--sky)}
.sz-b b{font:400 28px/1.05 var(--serif);letter-spacing:-.02em}
.sz-b span{font-size:15px;line-height:1.4;color:var(--mist)}
.sz-b em{font-style:normal;font-weight:700;font-size:14px;margin-top:auto;padding-top:8px;color:#fff}
@media (max-width:980px){.event{grid-template-columns:1fr}.event-ph{min-height:300px}.season-grid{grid-template-columns:repeat(2,1fr)}.facts{grid-template-columns:repeat(2,1fr)}}
@media (max-width:560px){.ev-rows li{grid-template-columns:1fr;gap:2px}.ev-btns .pill{min-width:0;width:100%}.season-grid,.facts{grid-template-columns:1fr}}
"""

head_end = SHELL.index("</head>")
HEAD = SHELL[:head_end]
nav_start = SHELL.index("<body")
main_start = SHELL.index('<main id="main">')
main_end = SHELL.index("</main>") + len("</main>")
foot_end = SHELL.index("</footer>") + len("</footer>")
NAV = SHELL[nav_start:main_start]
FOOT = SHELL[main_end:foot_end]
# keep e27 scripts and the ThunderTix conversion listener, drop the show schedule scripts
tail = SHELL[foot_end:]
scripts = re.findall(r"<script[^>]*>.*?</script>", tail, re.S)
KEEP_SCRIPTS = "\n".join(sc for sc in scripts if "e27.js" in sc or "ask-encore" in sc or "thundertix" in sc.lower() and "SHOW" not in sc)

def head(title, desc, url, og, ld):
    h = HEAD
    h = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", h, flags=re.S)
    for pat, val in [(r'(<meta name="description" content=")[^"]*', desc), (r'(<meta property="og:description" content=")[^"]*', desc),
                     (r'(<meta name="twitter:description" content=")[^"]*', desc), (r'(<meta property="og:title" content=")[^"]*', title),
                     (r'(<meta name="twitter:title" content=")[^"]*', title), (r'(<meta property="og:image:alt" content=")[^"]*', title)]:
        h = re.sub(pat, lambda m: m.group(1) + ea(val), h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, h)
    h = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m.group(1) + og, h)
    h = h.replace('<script src="https://elfsightcdn.com/platform.js" async></script>\n', "")
    h = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", h, flags=re.S)
    h = re.sub(r"<style>.*?</style>", lambda m: "<style>" + STYLE + EXTRA_CSS + "</style>", h, flags=re.S)
    return h + "</head>\n"

def pic(base, alt, extra=""):
    return f'<picture><source type="image/webp" srcset="{base}.webp"><img src="{base}.jpg" alt="{ea(alt)}"{extra}></picture>'

def place(s):
    return {"@type": "Place", "name": "The Historic Electric Theater", "address": {"@type": "PostalAddress",
            "streetAddress": "68 E Tabernacle St", "addressLocality": "St. George", "addressRegion": "UT", "postalCode": "84770", "addressCountry": "US"}}

def show_page(s):
    url = f"https://www.encorepa.org/{s['slug']}"
    title = f"{s['short']} 2027 | Encore Performing Arts"
    desc = f"{s['title']}, {s['program']}, ages {s['ages']}. Performances {html.unescape(s['perf_label']).replace(chr(8211),' to ')}, 2027 at the Electric Theater in St. George, Utah. Audition dates, rehearsals and details."
    og = "https://www.encorepa.org" + (s["og"] or "/og-image.jpg")
    ld = {"@context": "https://schema.org", "@type": "TheaterEvent", "name": s["title"], "description": s["syn"],
          "startDate": s["start"], "endDate": s["end"], "eventStatus": "https://schema.org/EventScheduled",
          "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode", "location": place(s), "url": url,
          "image": og, "organizer": {"@type": "Organization", "name": "Encore Performing Arts", "url": "https://www.encorepa.org"}}
    reg = s["reg"]
    if s.get("closed"):
        btn = '<a class="pill pill-light" href="/tickets">See what\u2019s playing</a>'
        kick = f"2027 season &middot; {s['program']}"
    elif reg:
        btn = f'<a class="pill" href="{reg}">Register for auditions</a>'
        kick = f"2027 season &middot; Registration open"
    else:
        btn = '<span class="pill pill-soon" aria-disabled="true">Registration opens soon</span>'
        kick = f"2027 season &middot; {s['program']}"
    tickets_line = "Tickets go on sale closer to opening night."
    facts = [("Performances", s["perf_label"], "2027 &middot; Electric Theater"),
             ("Ages", s["ages"], s["program"]),
             ("Auditions", s["aud"], "Held in December" if s["aud"] == "Complete" else ("Register now" if s["reg"] else "Registration opens soon")),
             ("Fee", s["fee"], "If cast") if s["fee"] else ("Tickets", "Coming soon", "Sold through ThunderTix")]
    facts_html = "".join(f'<div class="fact"><small>{a}</small><b>{b}</b><span>{c}</span></div>' for a, b, c in facts)
    rows = "\n".join(f"          <li><small>{d}</small><span>{t}</span></li>" for d, t in s["rows"])
    banner_btn = btn if reg or s.get("closed") else '<a class="pill" href="#schedule">See the dates</a>'
    more = f'<p class="note">Learn more about <a href="{s["more"]}">Aspire Performing Co.</a></p>' if s.get("more") else ""
    virtual = ""
    if reg and not s.get("closed"):
        virtual = '<p class="note">Register first, and your confirmation email will include the link to choose your audition time. Can&rsquo;t attend in person? Write to <a href="mailto:production@encorepa.org">production@encorepa.org</a> about a virtual audition.</p>'
    main = f"""<main id="main">
<section class="pbanner" data-par-host>
  <div class="pb-ph" data-par="0.35" style="--pos:{s['pos']}">{pic(s['photo'], s['alt'], ' fetchpriority="high" decoding="async"')}</div>
  <div class="wrap pb-in" data-par="0.14" data-par-fade>
    <p class="kicker">{kick}</p>
    <h1>{e(s['title'])}</h1>
    <p class="lede">{e(s['syn'])}</p>
    <div class="pb-acts">{banner_btn}<a class="pill pill-light" href="/season">The 2027 season</a></div>
  </div>
  <svg class="wave" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 C 360 0 760 130 1080 60 C 1240 26 1360 40 1440 52 L1440 120 L0 120 Z"/></svg>
</section>

<section class="facts-wrap" aria-label="At a glance">
  <div class="wrap"><div class="facts">{facts_html}</div></div>
</section>

<section class="sec" id="schedule" aria-labelledby="sch-h">
  <div class="wrap">
    <div class="event">
      <div class="event-ph">{pic(s['photo'], '', ' loading="lazy" decoding="async"')}</div>
      <div class="event-b">
        <p class="kicker">{s['season']}</p>
        <h2 id="sch-h"><img class="ev-logo" src="/img/shows/season-2027/{s['logo']}.webp" alt="{ea(s['short'])}" loading="lazy"></h2>
        <p>Every audition, rehearsal and curtain call. Performances are at {ET}. {tickets_line}</p>
        <ul class="ev-rows">
{rows}
        </ul>
        <div class="ev-btns">{btn}</div>
        {virtual}{more}
      </div>
    </div>
  </div>
</section>

<section class="sec" aria-labelledby="about-h" style="padding-top:0">
  <div class="wrap about-grid">
    <div>
      <p class="kicker">About the show</p>
      <h2 class="state" id="about-h">Step into <em>the story</em>.</h2>
      <p class="about-copy">{e(s['syn'])}</p>
      <p class="about-copy">We are looking for Young Artists ages {s['ages']} who are excited to sing, dance, act and bring this story to life. Whether you have performed with us for years or are stepping into the spotlight for the first time, this is a chance to grow your skills, make friends and build something together.</p>
    </div>
    <div class="art art-logo"><img src="/img/shows/season-2027/{s['logo']}.webp" alt="{ea(s['short'])} logo" loading="lazy"></div>
  </div>
</section>

<section class="cta" aria-labelledby="cta-h">
  <div class="cta-ph">{pic('/img/gallery/a-christmas-carol-fezziwig', '', ' loading="lazy" decoding="async"')}</div>
  <div class="wrap cta-in">
    <h2 id="cta-h">Nine shows. One season.</h2>
    <p>See every production in Encore&rsquo;s 2027 season, from winter through Christmas.</p>
    <div class="cta-btns"><a class="pill" href="/season">See the 2027 season</a><a class="pill pill-light" href="/contact">Ask a question</a></div>
  </div>
  <svg class="wave wave-bot" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 80 L0 48 C 300 24 640 70 980 46 C 1200 30 1340 28 1440 36 L1440 80 Z"/></svg>
</section>
</main>"""
    return head(title, desc, url, og, ld) + NAV + main + FOOT + "\n" + KEEP_SCRIPTS + "\n</body>\n</html>\n"

def season_page():
    url = "https://www.encorepa.org/season"
    title = "The 2027 Season | Encore Performing Arts"
    desc = "Encore Performing Arts' 2027 season in St. George, Utah: The Little Mermaid Jr., Little Shop of Horrors, Bright Lights of Broadway, Charlie and the Chocolate Factory, Finding Nemo Jr., The Addams Family, Villains Night, Annie Jr. and A Christmas Carol."
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "Encore Performing Arts 2027 season",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"https://www.encorepa.org/{s['slug']}", "name": s["title"]} for i, s in enumerate(SHOWS)]}
    cards = "\n".join(
        f'      <a class="sz" href="/{s["slug"]}"><span class="sz-logo"><img src="/img/shows/season-2027/{s["logo"]}.webp" alt="" loading="lazy"></span>'
        f'<span class="sz-b"><small>{s["season"]} &middot; {s["program"]}</small><b>{e(s["short"])}</b><span>Ages {s["ages"]} &middot; Performances {s["perf_label"]}</span>'
        f'<em>{"Registration open" if s["reg"] and not s.get("closed") else "Dates and details"} &rarr;</em></span></a>' for s in SHOWS)
    main = f"""<main id="main">
<section class="pbanner" data-par-host>
  <div class="pb-ph" data-par="0.35" style="--pos:50% 40%">{pic('/img/shows/cc-banner', 'The company of A Christmas Carol on the Electric Theater stage', ' fetchpriority="high" decoding="async"')}</div>
  <div class="wrap pb-in" data-par="0.14" data-par-fade>
    <p class="kicker">Announcing our 2027 season</p>
    <h1>Nine shows. One stage. Your Young Artist.</h1>
    <p class="lede">From The Little Mermaid in February to A Christmas Carol in December, here is every Encore production in 2027, with audition dates, rehearsal schedules and performances.</p>
    <div class="pb-acts"><a class="pill" href="#shows">See the shows</a><a class="pill pill-light" href="/little-shop">Little Shop auditions</a></div>
  </div>
  <svg class="wave" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 C 360 0 760 130 1080 60 C 1240 26 1360 40 1440 52 L1440 120 L0 120 Z"/></svg>
</section>

<section class="sec" id="shows" aria-labelledby="shows-h">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">The 2027 season</p><h2 class="h2" id="shows-h">Every show, <em>all year</em></h2></div>
      <p class="lede">Tap a show for its audition dates, rehearsal schedule and performances. Registration opens show by show; right now it is open for Little Shop of Horrors.</p>
    </div>
    <div class="season-grid">
{cards}
    </div>
  </div>
</section>

<section class="cta" aria-labelledby="cta-h">
  <div class="cta-ph">{pic('/img/gallery/a-christmas-carol-fezziwig', '', ' loading="lazy" decoding="async"')}</div>
  <div class="wrap cta-in">
    <h2 id="cta-h">Find the right fit</h2>
    <p>Not sure which show is right for your Young Artist? Our programs page breaks it down by age, or just ask.</p>
    <div class="cta-btns"><a class="pill" href="/programs">Programs by age</a><a class="pill pill-light" href="/contact">Ask a question</a></div>
  </div>
  <svg class="wave wave-bot" viewBox="0 0 1440 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 80 L0 48 C 300 24 640 70 980 46 C 1200 30 1340 28 1440 36 L1440 80 Z"/></svg>
</section>
</main>"""
    return head(title, desc, url, "https://www.encorepa.org/og-image.jpg", ld) + NAV + main + FOOT + "\n" + KEEP_SCRIPTS + "\n</body>\n</html>\n"

if __name__ == "__main__":
    for s in SHOWS:
        (ROOT / f"{s['slug']}.html").write_text(show_page(s))
        print("wrote", s["slug"])
    (ROOT / "season.html").write_text(season_page())
    print("wrote season")

# ---------------------------------------------------------------- registration
# Encore's own audition registration (pilot: Little Shop of Horrors, replaces Elfsight).
# The form is a Netlify Form (data-netlify), so submissions and uploaded files are
# stored by Netlify (Site > Forms). netlify/functions/submission-created.mjs sends
# the confirmation email, filled from data/registration-shows.json, which this
# script writes from REG_SHOWS so the email and the page always say the same thing.

REG_SHOWS = {
  "little-shop-2027-registration": dict(
    slug="little-shop", show="Little Shop of Horrors", program="Signature Series", ages="15 to 18", fee="$395",
    calendly="",  # not used once slots are set: families pick a time on the form
    # Audition song: leave songs empty for free choice. To limit auditioners to the music
    # director's list, put the titles here and the form shows a dropdown instead, with no
    # link or upload (Encore supplies those tracks). Entries can be "Title" or
    # dict(title="Title", track="https://..."), so the team knows which track to pull up.
    songs=[],
    # Where registrations land (Drive folder "Little Shop of Horrors 2027 Auditions" in 2027 Season).
    google=dict(sheet="1KuNrddOi_rULoC82NMZTu-n1fUaSoBLqqZsAMpkkkSw", folder="1M823pbnu6Xn9PUWZ3MtAQpEUpdC0JXE1",
                headshots="17qC7E2WbQe4t6-nMSGFF9fS1dPYmaez0", resumes="1U8ObOG7zA8gj7SWRWKJC-ALDHcvrexWc",
                songs="1Pd8cJY31R8oy8O0LGak5K6XVD-1Ja8xP"),
    # TEST ASSUMPTION (Adam, 2026-12-19): 5-minute vocal slots, one Young Artist each, 6 to 9pm Jan 6.
    slots=[dict(label="Vocal audition", date="2027-01-06", dayLabel="Wednesday, January 6", start="18:00", end="21:00",
                minutes=5, capacity=1, tz="-07:00")],
    auditions=[["Vocal auditions", "Wednesday, January 6, 6:00 to 9:00pm"],
               ["Dance call", "Thursday, January 7, 6:00 to 9:00pm"],
               ["Callbacks", "Friday, January 8, 5:00 to 9:00pm, by invitation only"]],
    location="St. George Academy, 380 E 3090 S, Washington",
    prepare=["16 to 32 bars of a musical theater song that shows off your voice",
             "A printed copy of your headshot and resume",
             "Clothes and shoes you can move in for the dance call",
             "A complete list of conflicts from January 19 to March 22"],
    virtual="Can't attend in person? Reply to this email and we'll send the virtual audition instructions. Vocal and dance submissions go to production@encorepa.org.",
    cast=[["Parent meeting", "Tuesday, January 19, 5:30 to 6:30pm, St. George Academy"],
          ["Rehearsals", "January 19 to March 10: Monday to Wednesday 6:30 to 9:30pm, Fridays 5:00 to 9:00pm, Saturdays 9am to 1pm, at St. George Academy"],
          ["Tech rehearsals", "March 12 to 17 at the Electric Theater"],
          ["Performances", "March 18 to 22 at the Electric Theater, with a sensory-friendly performance March 17"],
          ["Participation fee", "$395"]],
  ),
}

# Team walk-through copy of Little Shop: its own page, form, time slots, sheet and
# Drive folders, so test registrations never touch the real ones. Remove before launch.
REG_SHOWS["little-shop-2027-registration-test"] = dict(
    REG_SHOWS["little-shop-2027-registration"], page="little-shop-registration-test", test=True,
    google=dict(sheet="1EKCjsm0IldRoBb8EzNGfeSD-L-nOesr5yVUZjgvzrAs", folder="1OEFqrUyBiyJb1n-xCO5vJ4Ubm_kdwKlA",
                headshots="1PQJBnOmCyHnLJATcWTw1AEcFqw9bp0Yh", resumes="1YAB-EkbAGZGQ7HpyKygadx7eQWAmT53z",
                songs="1Ev46MML8RyPoF2QYdbgwVP8_C-QwWKzF"))

FORM_CSS = """
.regform{background:#fff;border-radius:var(--r);padding:clamp(24px,4vw,48px)}
.regform fieldset{border:0;margin:0 0 28px;padding:0}
.regform legend{font:400 clamp(26px,2.4vw,34px)/1.1 var(--serif);letter-spacing:-.02em;margin:0 0 16px;padding:0}
.regform .row{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:14px}
.regform .one{margin-bottom:14px}
.regform label{display:block;font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin:0 0 6px 4px}
.regform label .opt{font-weight:400;text-transform:none;letter-spacing:0}
.regform input[type=text],.regform input[type=email],.regform input[type=tel],.regform input[type=date],.regform input[type=number],.regform input[type=url],.regform select,.regform textarea{width:100%;min-height:54px;border:2px solid var(--sand);border-radius:18px;padding:12px 16px;font:400 18px var(--sans);color:var(--ink);background:var(--cream)}
.regform textarea{min-height:110px;resize:vertical}
.regform input[type=file]{width:100%;font:400 16px var(--sans);padding:12px;border:2px dashed var(--sand);border-radius:18px;background:var(--cream)}
.regform :focus-visible{outline:3px solid var(--sky);outline-offset:2px}
.regform .help{max-width:none;width:auto;font-size:14px;line-height:1.45;margin:6px 4px 0;color:#4f5b60}
.regform .check{display:grid;grid-template-columns:24px 1fr;gap:12px;align-items:start;font-size:16px;line-height:1.45;margin:0 0 12px;text-transform:none;letter-spacing:0;font-weight:400}
.regform .check input{width:22px;height:22px;margin-top:2px;accent-color:var(--teal)}
.regform button{width:100%;height:58px;border:0;border-radius:70px;background:var(--teal);color:var(--cream);font:700 17px var(--sans);letter-spacing:.05em;text-transform:uppercase;cursor:pointer}
.regform button:disabled{opacity:.7;cursor:default}
.regform .hp{position:absolute;left:-9999px}
.reg-err{display:none;margin:14px 4px 0;color:#8a1c1c;font-size:15px}
.reg-side{background:var(--slate);color:var(--cream);border-radius:var(--r);padding:clamp(24px,3vw,40px);align-self:start}
.reg-side h2{font:400 30px/1.1 var(--serif);margin:0 0 14px}
.reg-side ul{list-style:none;margin:0 0 18px;padding:0}
.reg-side li{padding:10px 0;border-top:1px solid rgba(251,246,242,.16);font-size:16px;line-height:1.4}
.reg-side b{color:#fff}
.reg-side p{font-size:15px;line-height:1.5;color:var(--mist);margin:0}
.reg-side a{color:#fff;font-weight:700}
.slots{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px}
.slot{position:relative}
.slot input{position:absolute;opacity:0;inset:0;cursor:pointer}
.slot span{display:block;text-align:center;padding:12px 4px;border-radius:14px;border:2px solid var(--sand);background:var(--cream);font:700 15px var(--sans)}
.slot input:checked+span{background:var(--teal);border-color:var(--teal);color:var(--cream)}
.slot input:focus-visible+span{outline:3px solid var(--sky);outline-offset:2px}
.slot.full span{opacity:.35;text-decoration:line-through}
.slot-day{grid-column:1/-1;font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;margin:6px 4px 0}
.reg-grid{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:24px;align-items:start}
@media (max-width:980px){.reg-grid{grid-template-columns:1fr}}
@media (max-width:560px){.regform .row{grid-template-columns:1fr}}
"""

def reg_page(form_name, r):
    test_banner = ('<div role="note" style="background:#e46038;color:#fff;padding:16px 20px;text-align:center;font:700 17px/1.4 var(--sans)">'
                   'TEST VERSION for the Encore team. Registrations here go to the test sheet and test Drive folder, and hold test audition times only.</div>\n') if r.get("test") else ""
    if r.get("songs"):
        opts = "".join(f"<option>{e(x['title'] if isinstance(x, dict) else x)}</option>" for x in r["songs"])
        song_title_field = ('<div class="one"><label for="f-songtitle">Song <span class="opt">(choose from the music director&rsquo;s list)</span></label>'
                            f'<select id="f-songtitle" name="song_title"><option value="">Choose a song</option>{opts}</select></div>')
        song_track_fields = ""
        song_size_note = ""
        song_intro = "Our music director has chosen the audition songs for this show, and we have the tracks ready. Choose the one you would like to sing, and tell us where to start and stop."
    else:
        song_track_fields = ('<div class="row"><div><label for="f-songlink">Track link <span class="opt">(optional)</span></label><input id="f-songlink" name="song_link" type="url" placeholder="https://"></div>'
                             '<div><label for="f-song">Or upload the track <span class="opt">(optional)</span></label><input id="f-song" name="song_file" type="file" accept="audio/*,.mp3,.m4a,.wav"></div></div>')
        song_size_note = '<p class="help">All your files together need to stay under 8 MB. A long or high quality audio file can be bigger than that, so a link is the easier choice.</p>'
        song_intro = "If you have your accompaniment track ready, share it here. Paste a link (YouTube, a karaoke track, Google Drive or Dropbox) or upload the audio file. You can skip this and bring it on audition night."
        song_title_field = ('<div class="one"><label for="f-songtitle">Song title <span class="opt">(optional)</span></label>'
                            '<input id="f-songtitle" name="song_title" type="text" placeholder="Song and show it is from"></div>')
    s = next(x for x in SHOWS if x["slug"] == r["slug"])
    page = r.get("page") or f"{r['slug']}-registration"
    url = f"https://www.encorepa.org/{page}"
    title = f"Register for {r['show']} Auditions | Encore Performing Arts"
    desc = f"Register to audition for {r['show']}, {r['program']}, ages {r['ages']}. Auditions January 6 and 7, 2027 at St. George Academy."
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": url}
    h = head(title, desc, url, "https://www.encorepa.org/og-image.jpg", ld)
    h = h.replace("</style>", FORM_CSS + "</style>")
    h = h.replace('<link rel="canonical"', '<meta name="robots" content="noindex, follow">\n<link rel="canonical"', 1)
    aud = "".join(f"<li><b>{e(a)}:</b> {e(b)}</li>" for a, b in r["auditions"])
    main = f"""<main id="main">
<section class="pbanner" data-par-host>
  <div class="pb-ph" data-par="0.35" style="--pos:{s['pos']}">{pic(s['photo'], s['alt'], ' fetchpriority="high" decoding="async"')}</div>
  <div class="wrap pb-in" data-par="0.14" data-par-fade>
    <p class="kicker">{e(r['program'])} &middot; Ages {r['ages']}</p>
    <h1>Register for {e(r['show'])} auditions</h1>
    <p class="lede">Fill out the form below. Choose your vocal audition time as you register. Your confirmation email has your time and everything to prepare.</p>
  </div>
  <svg class="wave" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 C 360 0 760 130 1080 60 C 1240 26 1360 40 1440 52 L1440 120 L0 120 Z"/></svg>
</section>

{test_banner}<section class="sec" style="padding-top:clamp(40px,5vw,70px)">
  <div class="wrap reg-grid">
    <form class="regform" id="regForm" name="{form_name}" method="POST" data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" action="/{page}?registered=1">
      <input type="hidden" name="form-name" value="{form_name}">
      <p class="hp" aria-hidden="true"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
      <fieldset><legend>Young Artist</legend>
        <div class="row"><div><label for="f-first">First name</label><input id="f-first" name="artist_first" type="text" required autocomplete="off"></div>
        <div><label for="f-last">Last name</label><input id="f-last" name="artist_last" type="text" required autocomplete="off"></div></div>
        <div class="row"><div><label for="f-dob">Date of birth</label><input id="f-dob" name="artist_dob" type="date" required></div>
        <div><label for="f-gender">Gender <span class="opt">(optional)</span></label><select id="f-gender" name="artist_gender"><option value="">Choose one</option><option>Female</option><option>Male</option><option>Prefer not to say</option></select></div></div>
        <div class="row"><div><label for="f-school">School</label><input id="f-school" name="artist_school" type="text" required list="schoolList" autocomplete="off"><datalist id="schoolList"><option value="Homeschool"><option value="Crimson Cliffs High"><option value="Desert Hills High"><option value="Dixie High"><option value="Pine View High"><option value="Snow Canyon High"><option value="Career Tech High"><option value="George Washington Academy"><option value="Vista School"><option value="Utah Arts Academy"></datalist></div>
        <div><label for="f-gradelevel">Grade</label><input id="f-gradelevel" name="artist_grade" type="text" required placeholder="For example, 10th"></div></div>
        <div class="row"><div><label for="f-shirt">T-shirt size</label><select id="f-shirt" name="artist_shirt" required><option value="">Choose a size</option><option>Youth XS</option><option>Youth Small</option><option>Youth Medium</option><option>Youth Large</option><option>Youth XL</option><option>Adult XS</option><option>Adult Small</option><option>Adult Medium</option><option>Adult Large</option><option>Adult XL</option><option>Adult XXL</option></select></div>
        <div><label for="f-pants">Pant size <span class="opt">(optional)</span></label><input id="f-pants" name="artist_pants" type="text" placeholder="For example, 28x30"></div></div>
        <div class="row"><div><label for="f-aemail">Young Artist email <span class="opt">(optional)</span></label><input id="f-aemail" name="artist_email" type="email"></div>
        <div><label for="f-aphone">Young Artist phone <span class="opt">(optional)</span></label><input id="f-aphone" name="artist_phone" type="tel"></div></div>
      </fieldset>
      <fieldset><legend>Parent or guardian</legend>
        <div class="row"><div><label for="f-pfirst">First name</label><input id="f-pfirst" name="parent_first" type="text" required autocomplete="given-name"></div>
        <div><label for="f-plast">Last name</label><input id="f-plast" name="parent_last" type="text" required autocomplete="family-name"></div></div>
        <div class="row"><div><label for="f-pphone">Phone</label><input id="f-pphone" name="parent_phone" type="tel" required autocomplete="tel"></div>
        <div><label for="f-email">Email</label><input id="f-email" name="email" type="email" required autocomplete="email"></div></div>
        <p class="help" style="margin-bottom:14px">Your confirmation and audition time link go to this email.</p>
        <div class="row"><div><label for="f-addr">Home address</label><input id="f-addr" name="address" type="text" required autocomplete="street-address"></div>
        <div><label for="f-zip">Zip code</label><input id="f-zip" name="zip" type="text" required inputmode="numeric" pattern="[0-9]{{5}}" maxlength="5" autocomplete="postal-code"></div></div>
      </fieldset>
      <fieldset id="slotSet"><legend>Choose your vocal audition time</legend>
        <p class="help" id="slotIntro">Pick one open time. Each time is for one Young Artist. Times fill as families register.</p>
        <div class="slots" id="slotGrid" role="radiogroup" aria-labelledby="slotIntro"><p class="help">Loading open times...</p></div>
        <input type="hidden" name="audition_time" id="f-time"><input type="hidden" name="hold_id" id="f-hold">
      </fieldset>
      <fieldset><legend>Headshot and resume</legend>
        <div class="row"><div><label for="f-head">Headshot</label><input id="f-head" name="headshot" type="file" accept="image/*" required></div>
        <div><label for="f-res">Resume</label><input id="f-res" name="resume" type="file" accept=".pdf,.doc,.docx,image/*" required></div></div>
        <p class="help">A phone photo is fine for the headshot. Please also bring printed copies to your audition.</p>
      </fieldset>
      <fieldset><legend>Audition song <span class="opt" style="font:400 16px var(--sans)">(optional)</span></legend>
        <p class="help" style="margin:0 4px 14px">{song_intro}</p>
        <label class="check"><input type="checkbox" id="f-nosong" name="song_not_chosen" value="Yes"><span>I have not chosen my audition song yet.</span></label>
        <div id="songFields">
        {song_title_field}
        {song_track_fields}
        <div class="row"><div><label for="f-songstart">Start the track at <span class="opt">(optional)</span></label><input id="f-songstart" name="song_start" type="text" inputmode="numeric" placeholder="For example, 0:45"></div>
        <div><label for="f-songstop">Stop the track at <span class="opt">(optional)</span></label><input id="f-songstop" name="song_stop" type="text" inputmode="numeric" placeholder="For example, 1:50"></div></div>
        <div class="one"><label for="f-songnotes">Notes for the accompanist <span class="opt">(optional)</span></label><textarea id="f-songnotes" name="song_notes" placeholder="For example: start after the intro, skip the second verse, end on the big note"></textarea></div>
        {song_size_note}
        </div>
      </fieldset>
      <fieldset><legend>A little more</legend>
        <div class="one"><label for="f-exp">Performing experience <span class="opt">(optional)</span></label><textarea id="f-exp" name="experience" placeholder="Shows, roles, classes or training"></textarea></div>
        <div class="one"><label for="f-conf">Conflicts, January 19 to March 22</label><textarea id="f-conf" name="conflicts" required placeholder="List every date you cannot attend, or write None"></textarea></div>
        <div class="one"><label for="f-heard">How did you hear about this show? <span class="opt">(optional)</span></label><input id="f-heard" name="heard" type="text"></div>
      </fieldset>
      <fieldset><legend>Agreement</legend>
        <label class="check"><input type="checkbox" name="agree_commitment" value="Yes" required><span>If cast, my Young Artist will attend rehearsals and every performance, and I understand the {e(r['fee'])} participation fee. Discounts are available, just ask.</span></label>
        <label class="check"><input type="checkbox" name="agree_terms" value="Yes" required><span>I have read and agree to Encore&rsquo;s <a href="/terms-and-conditions">terms and conditions</a>.</span></label>
      </fieldset>
      <button type="submit" id="regBtn">Submit registration</button>
      <p class="reg-err" id="regErr" role="alert">Something went wrong sending your registration. Please try again, or email <a href="mailto:hello@encorepa.org">hello@encorepa.org</a> and we will register you.</p>
    </form>
    <aside class="reg-side" id="regDone" aria-live="polite">
      <h2>Audition details</h2>
      <ul>{aud}<li><b>Where:</b> {e(r['location'])}</li></ul>
      <p>Questions? Email <a href="mailto:hello@encorepa.org">hello@encorepa.org</a> or call (435) 414-0049. See the full schedule on the <a href="/{r['slug']}">{e(r['show'])}</a> page.</p>
    </aside>
  </div>
</section>
</main>"""
    script = """<script>
(function(){
  var f=document.getElementById('regForm'); if(!f) return;
  var FORM=f.getAttribute('name'), API='/api/registration';
  var q=new URLSearchParams(location.search), grid=document.getElementById('slotGrid'), err=document.getElementById('regErr');
  function say(t){err.innerHTML=t;err.style.display='block';}
  function draw(slots,current){
    var day='',h='';
    slots.forEach(function(s){
      if(s.dayLabel!==day){day=s.dayLabel;h+='<p class="slot-day">'+s.label+' &middot; '+s.dayLabel+'</p>';}
      var full=s.left<1&&s.id!==current;
      h+='<label class="slot'+(full?' full':'')+'"><input type="radio" name="slot_choice" value="'+s.id+'" data-time="'+s.dayLabel+' at '+s.time+'"'+(full?' disabled':'')+(s.id===current?' checked':'')+'><span>'+s.time+'</span></label>';
    });
    grid.innerHTML=h||'<p class="help">All times are full. Email <a href="mailto:hello@encorepa.org">hello@encorepa.org</a> to join the waitlist.</p>';
  }
  function load(){return fetch(API+'/slots?form='+encodeURIComponent(FORM)).then(function(r){return r.json();}).then(function(d){draw(d.slots||[]);}).catch(function(){grid.innerHTML='<p class="help">Open times could not load. Please refresh the page.</p>';});}
  function thanks(time){f.innerHTML='<h2 style="font:400 clamp(30px,3vw,42px)/1.1 var(--serif);margin:0 0 14px">You&rsquo;re registered.</h2>'+(time?'<p style="font-size:20px;margin:0 0 12px"><b>Vocal audition: '+time+'</b></p>':'')+'<p style="font-size:18px;line-height:1.5;margin:0 0 10px">Thank you! A confirmation email is on its way with your time, everything to prepare, and a link to change your time if you need to.</p><p style="font-size:16px;line-height:1.5;margin:0">Nothing in your inbox within an hour? Check your spam folder, then email <a href="mailto:hello@encorepa.org">hello@encorepa.org</a>.</p>';f.scrollIntoView({behavior:'smooth',block:'start'});}

  /* Change-your-time mode, from the link in the confirmation email */
  if(q.get('change')){
    var tok=q.get('change');
    fetch(API+'/me?token='+encodeURIComponent(tok)).then(function(r){return r.json();}).then(function(d){
      if(!d.ok){f.innerHTML='<p style="font-size:18px">This link is not valid anymore. Email <a href="mailto:hello@encorepa.org">hello@encorepa.org</a> and we will help.</p>';return;}
      f.innerHTML='<h2 style="font:400 clamp(28px,3vw,40px)/1.1 var(--serif);margin:0 0 10px">Change your audition time</h2><p style="font-size:18px;margin:0 0 6px">'+d.name+' is booked for <b id="curTime">'+d.time+'</b>.</p><p class="help" style="margin:0 0 14px">Pick a new open time below.</p><div class="slots" id="slotGrid2"></div><button type="button" id="chgBtn" style="margin-top:18px">Save new time</button><p class="reg-err" id="chgErr" role="alert"></p>';
      grid=document.getElementById('slotGrid2');
      var cur={};cur[d.slotId]=1;
      draw([{id:d.slotId,dayLabel:d.time.split(' at ')[0],label:'Vocal audition',time:d.time.split(' at ')[1],left:1}].concat(d.open.map(function(o){return {id:o.id,dayLabel:o.dayLabel,label:'Vocal audition',time:o.time,left:1};})).sort(function(a,b){return a.id<b.id?-1:1;}),d.slotId);
      document.getElementById('chgBtn').onclick=function(){
        var pick=f.querySelector('input[name=slot_choice]:checked'); if(!pick) return;
        fetch(API+'/change',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({token:tok,slotId:pick.value})}).then(function(r){return r.json();}).then(function(x){
          var e=document.getElementById('chgErr');
          if(x.ok){document.getElementById('curTime').textContent=x.time;e.style.display='block';e.style.color='inherit';e.textContent='Saved. Your new time is '+x.time+'.';}
          else{e.style.display='block';e.textContent='That time was just taken. Please pick another.';}
        });
      };
    });
    return;
  }
  if(/[?&]registered=1/.test(location.search)){thanks();return;}
  load();

  var ns=document.getElementById('f-nosong'), sf=document.getElementById('songFields');
  if(ns&&sf){ns.addEventListener('change',function(){sf.hidden=ns.checked;[].forEach.call(sf.querySelectorAll('input,select,textarea'),function(i){i.disabled=ns.checked;});});}
  f.addEventListener('submit',function(ev){
    ev.preventDefault(); err.style.display='none';
    var tot=0; [].forEach.call(f.querySelectorAll('input[type=file]'),function(i){if(i.files[0])tot+=i.files[0].size;});
    if(tot>8*1024*1024){say('Your files add up to more than 8 MB. Please use smaller files, or paste a link to your audition song instead of uploading it.');return;}
    var pick=f.querySelector('input[name=slot_choice]:checked');
    if(!pick){say('Please choose a vocal audition time.');document.getElementById('slotSet').scrollIntoView({behavior:'smooth'});return;}
    var b=document.getElementById('regBtn'); b.disabled=true; b.textContent='Saving your time...';
    fetch(API+'/hold',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({form:FORM,slotId:pick.value,email:f.email.value,name:f.artist_first.value+' '+f.artist_last.value})})
    .then(function(r){return r.json();}).then(function(h){
      if(!h.ok){b.disabled=false;b.textContent='Submit registration';say(h.reason==='full'?'Sorry, that time was just taken. Please pick another open time.':'Something went wrong saving your time. Please try again.');load();throw 0;}
      document.getElementById('f-hold').value=h.regId; document.getElementById('f-time').value=pick.getAttribute('data-time');
      b.textContent='Sending...';
      var fd=new FormData(f); fd.delete('slot_choice');
      return fetch('/',{method:'POST',body:fd}).then(function(r){if(!r.ok) throw new Error(r.status); if(window.gtag) gtag('event','audition_registration',{show:FORM}); thanks(pick.getAttribute('data-time'));});
    }).catch(function(e){if(e===0) return; b.disabled=false;b.textContent='Submit registration';say('Something went wrong sending your registration. Please try again, or email <a href="mailto:hello@encorepa.org">hello@encorepa.org</a> and we will register you.');});
  });
})();
</script>"""
    return h + NAV + main + FOOT + "\n" + KEEP_SCRIPTS + "\n" + script + "\n</body>\n</html>\n"

def write_registration():
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "registration-shows.json").write_text(json.dumps(REG_SHOWS, indent=2, ensure_ascii=False) + "\n")
    (ROOT / "netlify" / "lib").mkdir(parents=True, exist_ok=True)
    (ROOT / "netlify" / "lib" / "registration-shows.mjs").write_text("// Generated by _build/season_2027.py from the source of truth sheet. Do not edit by hand.\nexport default " + json.dumps(REG_SHOWS, indent=2, ensure_ascii=False) + ";\n")
    for form_name, r in REG_SHOWS.items():
        page = r.get("page") or f"{r['slug']}-registration"
        (ROOT / f"{page}.html").write_text(reg_page(form_name, r))
        print("wrote", page)

if __name__ == "__main__":
    write_registration()
