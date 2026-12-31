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
      info="/little-mermaid-tickets",  # cast 2026-12-24: audition page retired, see _build/show_info_page.py
      rows=[("Dec 11 &amp; 12", "<b>Auditions</b> are complete. Thank you to every Young Artist who auditioned."),
            ("Mon, Jan 4", "<b>Parent meeting</b> at 5:30pm, St. George Academy"),
            ("Jan 4 to 28", "<b>Rehearsals</b> Monday to Thursday 6:30 to 8:30pm and Saturdays 10am to 1pm, at the Electric Theater"),
            ("Jan 29 to Feb 2", "<b>Tech rehearsals</b> at the Electric Theater"),
            ("Tue, Feb 2", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("Feb 3 to 6", "<b>Performances</b> Wednesday to Friday at 7:00pm, Saturday at 2:00 and 7:00pm")]),
 dict(slug="little-shop", title="Little Shop of Horrors", short="Little Shop of Horrors", logo="little-shop",
      program="Signature Series", ages="15 to 18", fee="$395", season="Spring 2027",
      photo="/img/shows/little-shop/wall-audrey2", pos="62% 50%", alt="An illustrated red brick wall with the shadow of a giant plant", aud="Jan 6 to 11", og="/img/shows/little-shop/og.jpg",
      event_photo="/img/shows/little-shop/wall-audrey2", brick=True, theme="brick", logo_src="/img/shows/little-shop/logo-cream.webp",
      syn="Seymour works in a failing flower shop on Skid Row until a strange plant makes him famous. The plant wants something in return, and it is not plant food. Sharp, funny and a little bit dark.",
      start="2027-03-18", end="2027-03-22", perf_label="Mar 18\u201322", reg="/little-shop-registration",
      team=[("randy-sly", "Randy Jo Sly", "Director"), ("leslie-scott", "Leslie Scott", "Music Director"), ("shannon-martin", "Shannon Martin", "Stage Manager")],
      rows=[("Wed, Jan 6", "<b>Vocal auditions,</b> 6:00 to 9:00pm, St. George Academy"),
            ("Thu, Jan 7", "<b>Dance call,</b> 6:00 to 9:00pm, St. George Academy"),
            ("Mon, Jan 11", "<b>Callbacks</b> by invitation, 5:00 to 9:00pm, St. George Academy"),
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
      start="2027-04-23", end="2027-04-24", perf_label="Apr 23 &amp; 24", reg=None, closed=True, more="/aspire-performing-co",
      virtual=dict(reg="/aspire-registration", form="https://forms.gle/EJ3bBuayvxa3Amam9", email="randy@encorepa.org"),
      rows=[("Open now", "<b>Virtual auditions.</b> Register, fill out the virtual audition form, then email a vocal video and a dance video"),
            ("Dec 14 &amp; 15", "<b>In-person auditions</b> at the Electric Theater (complete)"),
            ("Thu, Jan 14", "<b>Season launch</b> at 6:00pm, Electric Theater"),
            ("Thursdays", "<b>Weekly rehearsals</b> through April 15, in a 2-hour window between 4:00 and 8:00pm depending on group"),
            ("Apr 19 to 22", "<b>Tech rehearsals,</b> 4:00 to 9:00pm"),
            ("Thu, Apr 22", "<b>Sensory-friendly performance</b> at 5:00pm"),
            ("Apr 23 &amp; 24", "<b>Performances</b> Friday and Saturday at 5:00 and 7:30pm")]),
 dict(slug="charlie-and-the-chocolate-factory", title="Roald Dahl\u2019s Charlie and the Chocolate Factory", short="Charlie and the Chocolate Factory", logo="charlie",
      program="Emerging Artists", ages="11 to 15", fee=None, season="Spring 2027",
      photo="/img/shows/charlie/hero", pos="50% 100%", alt="An illustrated factory skyline at dusk under a purple and gold sky", aud="Feb 20", og="/img/shows/charlie/og.jpg",
      event_photo="/img/shows/charlie/skyline", theme="charlie", logo_src="/img/shows/charlie/logo-cream.webp",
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
      photo="/img/shows/finding-nemo/light-rays", pos="50% 35%", alt="Watercolor rays of light through blue and turquoise water", aud="May 15", og="/img/shows/finding-nemo/og-light-rays.jpg",
      event_photo="/img/shows/finding-nemo/light-rays", theme="nemo", logo_src="/img/shows/finding-nemo/logo-white.webp",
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
      photo="/img/shows/addams-family/wallpaper", pos="50% 45%", alt="Dark green damask wallpaper patterned with skeletons and crossed bones", aud="Jun 26", og="/img/shows/addams-family/og-cream.jpg",
      event_photo="/img/shows/addams-family/wallpaper-tall", theme="addams", logo_src="/img/shows/addams-family/logo-cream.webp",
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
      photo="/img/shows/annie/hero", pos="50% 100%", alt="An illustrated New York skyline under a red and orange sunset", aud="Sep 20", og="/img/shows/annie/og.jpg",
      event_photo="/img/shows/annie/skyline", theme="annie", logo_src="/img/shows/annie/logo.webp",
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
      og="/img/shows/christmas-carol-2027/og.jpg", theme="carol", event_photo="/img/shows/cc-bg",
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

# Camps from the same sheet. Show titles are not set yet ("Show announced soon").
CAMP_PHOTOS = ["the-big-finish", "the-ensemble-sings", "dancing-partners", "in-the-spotlight", "four-in-costume", "a-big-note", "the-dance-line", "arm-in-arm"]

# Adam 2026-12-19: each schedule row leads with what it is (gold caps), then the date and details.
def sched_row(d, t):
    import re as _re
    m = _re.match(r'<b>Vocal auditions</b> (.+?) and <b>dance call</b> (.+?), (.+)$', t)
    if m:
        title, rest = "Vocal auditions and dance call", f"Vocals {m.group(1)}, dance {m.group(2)}, {m.group(3)}"
    else:
        m = _re.match(r'<b>(.+?)</b>\s*(.*)$', t, _re.S)
        if not m:
            return f'<small>{d}</small><span>{t}</span>'
        title, rest = m.group(1).rstrip(' ,.:'), m.group(2).strip()
        rest = _re.sub(r'^[,.:]\s*', '', rest)
        rest = _re.sub(r'^are\s+', '', rest)
        rest = _re.sub(r'^at (?=\d)', '', rest)
        if rest[:1].islower():
            rest = rest[0].upper() + rest[1:]
    det = f'<b>{d}</b>' + (f' <i aria-hidden="true">&middot;</i> {rest}' if rest else '')
    return f'<small>{title}</small><span>{det}</span>'

def camp(slug, month, season, start, label, rows, i):
    return dict(slug=slug, title=f"Encore {month} Camp", short=f"{month} Camp", logo=None, camp=True,
        program="Camp", ages="6 to 11", fee=None, ticket="$10", season=season,
        photo=f"/img/blog/a-christmas-carol-jr-camp-2026/{CAMP_PHOTOS[i % len(CAMP_PHOTOS)]}", pos="50% 40%",
        alt="Young Artists performing at an Encore camp", aud="See dates", og=None,
        syn="One week, one show. Encore camps are for Young Artists ages 6 to 11: audition, rehearse for a week, then take the Electric Theater stage on the final night. The show for this camp will be announced soon.",
        start=start, end=start, perf_label=label, reg=None, rows=rows)
CAMPS = [
 camp("january-camp-2027", "January", "Winter 2027", "2027-01-15", "Jan 15", [
   ("Fri, Jan 8", "<b>Auditions,</b> 4:00 to 6:00pm, St. George Academy"),
   ("Sat, Jan 9", "<b>First rehearsal and parent meeting</b> at 9:30am, Electric Theater"),
   ("Jan 9 to 14", "<b>Rehearsals</b> Saturday 10am to 1pm, Monday to Thursday 6:00 to 8:30pm, at the Electric Theater"),
   ("Fri, Jan 15", "<b>Dress rehearsal,</b> 2:00 to 5:00pm"),
   ("Fri, Jan 15", "<b>Performance</b> at 7:00pm, Electric Theater")], 0),
 camp("march-camp-2027", "March", "Spring 2027", "2027-03-11", "Mar 11", [
   ("Fri, Mar 5", "<b>Auditions,</b> 4:00 to 6:00pm, Electric Theater"),
   ("Sat, Mar 6", "<b>First rehearsal and parent meeting</b> at 9:30am, Electric Theater"),
   ("Mar 6 to 10", "<b>Rehearsals</b> Saturday and Monday to Wednesday, 10am to 1pm, at the Electric Theater"),
   ("Thu, Mar 11", "<b>Dress rehearsal,</b> 10am to 2pm"),
   ("Thu, Mar 11", "<b>Performance</b> at 6:00pm, Electric Theater")], 1),
 camp("april-camp-2027", "April", "Spring 2027", "2027-04-17", "Apr 17", [
   ("Fri, Apr 9", "<b>Auditions,</b> 4:00 to 6:00pm, Electric Theater"),
   ("Sat, Apr 10", "<b>First rehearsal and parent meeting,</b> 10:00 to 10:30am, Electric Theater"),
   ("Apr 12 to 15", "<b>Rehearsals</b> Monday to Thursday, 6:00 to 8:30pm, at the Electric Theater"),
   ("Fri, Apr 16", "<b>Dress rehearsal,</b> 3:00 to 6:00pm"),
   ("Sat, Apr 17", "<b>Performance</b> at 2:00pm, Electric Theater")], 2),
 camp("june-camp-2027", "June", "Summer 2027", "2027-06-10", "Jun 10", [
   ("Thu, Jun 3", "<b>Auditions,</b> 5:00 to 7:00pm, St. George Academy"),
   ("Fri, Jun 4", "<b>Parent meeting</b> at 5:30pm, St. George Academy"),
   ("Jun 4 to 9", "<b>Rehearsals</b> Friday, Saturday and Monday to Wednesday, 10am to 1pm, at St. George Academy"),
   ("Thu, Jun 10", "<b>Dress rehearsal,</b> 10am to 3pm, Electric Theater"),
   ("Thu, Jun 10", "<b>Performance</b> at 7:00pm, Electric Theater")], 3),
 camp("july-camp-2027", "July", "Summer 2027", "2027-07-13", "Jul 13", [
   ("Tue, Jul 6", "<b>Auditions,</b> 3:00 to 5:00pm, St. George Academy"),
   ("Wed, Jul 7", "<b>First rehearsal,</b> with the parent meeting at 5:30pm at the end, St. George Academy"),
   ("Jul 7 to 12", "<b>Rehearsals</b> Wednesday to Friday and Monday, 3:00 to 6:00pm, at St. George Academy"),
   ("Tue, Jul 13", "<b>Dress rehearsal,</b> 10am to 2pm, Electric Theater"),
   ("Tue, Jul 13", "<b>Performance</b> at 7:00pm, Electric Theater")], 4),
 camp("august-camp-2027", "August", "Summer 2027", "2027-08-19", "Aug 19", [
   ("Thu, Aug 12", "<b>Auditions,</b> 6:00 to 8:00pm, Electric Theater"),
   ("Fri, Aug 13", "<b>Parent meeting</b> at 5:30pm, Electric Theater"),
   ("Aug 13 to 18", "<b>Rehearsals</b> Friday and Monday to Wednesday 6:00 to 8:30pm, Saturday 10am to 1pm, at the Electric Theater"),
   ("Thu, Aug 19", "<b>Dress rehearsal,</b> 4:00 to 6:00pm"),
   ("Thu, Aug 19", "<b>Performance</b> at 7:30pm, Electric Theater")], 5),
 camp("october-camp-2027", "October", "Fall 2027", "2027-10-06", "Oct 6", [
   ("Wed, Sep 29", "<b>Auditions,</b> 6:00 to 8:00pm, Electric Theater"),
   ("Thu, Sep 30", "<b>Parent meeting</b> at 5:30pm, Electric Theater"),
   ("Sep 30 to Oct 5", "<b>Rehearsals</b> Thursday to Saturday and Monday to Tuesday, 6:00 to 8:30pm (Saturday 10am to 1pm), at the Electric Theater"),
   ("Wed, Oct 6", "<b>Dress rehearsal,</b> 4:00 to 6:00pm"),
   ("Wed, Oct 6", "<b>Performance</b> at 7:30pm, Electric Theater")], 6),
 camp("november-camp-2027", "November", "Fall 2027", "2027-11-11", "Nov 11", [
   ("Thu, Nov 4", "<b>Auditions,</b> 6:00 to 8:00pm, Electric Theater"),
   ("Fri, Nov 5", "<b>Parent meeting</b> at 5:30pm, Electric Theater"),
   ("Nov 5 to 10", "<b>Rehearsals</b> Friday, Saturday and Monday to Wednesday, 6:00 to 8:30pm (Saturday 10am to 1pm), at the Electric Theater"),
   ("Thu, Nov 11", "<b>Dress rehearsal,</b> 4:00 to 6:00pm"),
   ("Thu, Nov 11", "<b>Performance</b> at 7:30pm, Electric Theater")], 7),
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
.event-ph.has-logo::after{content:"";position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(0,0,0,.42) 0%,rgba(0,0,0,.12) 60%,rgba(0,0,0,0) 80%)}
.event-ph .ev-ph-logo{position:absolute;inset:auto;left:50%;top:50%;z-index:1;transform:translate(-50%,-50%);width:min(78%,440px);height:auto;max-height:72%;object-fit:contain;filter:drop-shadow(0 10px 20px rgba(0,0,0,.45))}
.event-b .ev-season{font-size:clamp(34px,3.2vw,46px);line-height:1;letter-spacing:-.02em;color:var(--cream);margin:0}
.ev-rows{list-style:none;margin:0 0 28px;padding:0;display:flex;flex-direction:column;gap:10px}
.ev-rows li{display:grid;grid-template-columns:1fr;gap:4px;padding:14px 0;border-top:1px solid rgba(251,246,242,.16);font-size:16px;line-height:1.45}
.ev-rows small{font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--sky);padding-top:3px}
.ev-rows b{font-weight:700;color:#fff}
.ev-rows span{color:var(--mist)}
.ev-rows i{font-style:normal;margin:0 4px;opacity:.7}
.ev-btns{display:flex;flex-wrap:wrap;gap:12px}
.ev-btns .pill{min-width:220px}
.pill-soon{background:transparent;border:2px dashed rgba(251,246,242,.5);color:var(--cream);cursor:default}
.event-b .note,.event-b .note a{font-size:15px;line-height:1.5;font-weight:400;color:var(--mist);margin:20px 0 0}
.event-b .note a{color:#fff;font-weight:700;text-decoration:underline;text-underline-offset:3px}
.art-logo{display:flex;align-items:center;justify-content:center;background:#0f0f10;padding:clamp(28px,4vw,56px)}
.art-logo img{width:100%;height:auto;max-height:340px;object-fit:contain}
.sec-brick{background:#5c1b18 url(/img/shows/little-shop/wall-audrey2.jpg) center/cover;color:var(--cream)}
.sec-brick .state,.sec-brick .about-copy{color:var(--cream)}
.sec-brick .state em{color:#ffb3bd}
.sec-brick .kicker{color:#ffd7dc}
/* Creative team under About the show (Adam 2026-12-22) */
.crew-sec{background:var(--teal-d);color:var(--cream);padding:clamp(64px,7vw,110px) 0}
.crew-sec .kicker{color:var(--sky)}
.crew-sec h2{font-size:clamp(34px,3.4vw,50px);line-height:1;letter-spacing:-.02em;margin:6px 0 0}
.crew-grid{list-style:none;margin:clamp(26px,3vw,40px) 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:22px 28px}
.crew-grid li{display:flex;align-items:center;gap:18px}
.crew-grid img{width:96px;height:96px;border-radius:50%;object-fit:cover;flex:none;border:3px solid rgba(251,246,242,.3)}
.crew-grid b{display:block;font-size:19px;font-weight:700;line-height:1.2}
.crew-grid span{display:block;font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;opacity:.85;margin-top:5px}
@media (max-width:560px){.crew-grid{gap:20px}.crew-grid img{width:128px;height:128px}.crew-grid b{font-size:21px}}
.sec-brick .art-logo{background:transparent!important}
.sec-brick .art-logo img{filter:drop-shadow(6px 9px 10px rgba(25,6,8,.6))}
.sec-charlie{background:linear-gradient(rgba(38,14,56,.62),rgba(38,14,56,.62)),#4a2466 url(/img/shows/charlie/glow.jpg) center/cover;color:var(--cream)}
.sec-charlie .state,.sec-charlie .about-copy{color:var(--cream)}
.sec-charlie .state em{color:#ffd98a}
.sec-charlie .kicker{color:#ffd98a}
.pb-charlie .pb-in .kicker{color:#ffd98a}
.pb-charlie::before{background:linear-gradient(90deg,rgba(22,10,30,.92) 0%,rgba(22,10,30,.82) 38%,rgba(22,10,30,.25) 78%),linear-gradient(180deg,rgba(22,10,30,.45) 0%,rgba(22,10,30,0) 30%)}
@media (max-width:760px){.pb-charlie::before{background:linear-gradient(180deg,rgba(22,10,30,.5) 0%,rgba(22,10,30,.86) 60%)}}
.sec-charlie .art-logo{background:transparent!important}
.sec-charlie .art-logo img{filter:drop-shadow(6px 9px 12px rgba(30,10,45,.55))}
.sec-addams{background:linear-gradient(rgba(4,20,19,.45),rgba(4,20,19,.45)),#0a2a28 url(/img/shows/addams-family/wallpaper.jpg) center/cover;color:var(--cream)}
.sec-addams .state,.sec-addams .about-copy{color:var(--cream)}
.sec-addams .state em,.sec-addams .kicker,.pb-addams .pb-in .kicker{color:#cdbfe6}
.sec-addams .art-logo{background:transparent!important}
.sec-annie{background:linear-gradient(rgba(64,12,6,.6),rgba(64,12,6,.6)),#b8341a url(/img/shows/annie/sky.jpg) center/cover;color:var(--cream)}
.sec-annie .state,.sec-annie .about-copy{color:var(--cream)}
.sec-annie .state em,.sec-annie .kicker,.pb-annie .pb-in .kicker{color:#ffd9a0}
.sec-annie .art-logo{background:transparent!important}
.sec-annie .art-logo img{filter:drop-shadow(0 8px 14px rgba(50,8,4,.5))}
.sec-carol{background:#050505 url(/img/shows/cc-bg.jpg) left bottom/cover;color:var(--cream)}
.sec-carol .state,.sec-carol .about-copy{color:var(--cream)}
.sec-carol .state em,.sec-carol .kicker{color:#f0dcc2}
.sec-carol .art-logo{background:transparent!important}
.pb-annie::before{background:linear-gradient(90deg,rgba(40,8,4,.94) 0%,rgba(40,8,4,.9) 50%,rgba(40,8,4,.35) 85%),linear-gradient(180deg,rgba(40,8,4,.45) 0%,rgba(40,8,4,0) 30%)}
@media (max-width:760px){.pb-annie::before{background:linear-gradient(180deg,rgba(40,8,4,.55) 0%,rgba(40,8,4,.88) 60%)}}
.sec-addams .art-logo img{filter:drop-shadow(0 8px 14px rgba(2,14,14,.6))}
.sec-nemo{background:linear-gradient(rgba(6,34,74,.66),rgba(6,34,74,.66)),#0d4a82 url(/img/shows/finding-nemo/light-rays.jpg) center/cover;color:var(--cream)}
.sec-nemo .state,.sec-nemo .about-copy{color:var(--cream)}
.sec-nemo .state em,.sec-nemo .kicker,.pb-nemo .pb-in .kicker{color:#c4f5ec}
.pb-nemo::before{background:linear-gradient(90deg,rgba(5,30,66,.84) 0%,rgba(5,30,66,.74) 58%,rgba(5,30,66,.1) 94%),linear-gradient(180deg,rgba(5,30,66,.5) 0%,rgba(5,30,66,0) 30%)}
@media (max-width:980px){.pb-nemo::before{background:linear-gradient(180deg,rgba(5,30,66,.5) 0%,rgba(5,30,66,.72) 45%)}}
.sec-nemo .art-logo{background:transparent!important}
.sec-nemo .art-logo img{filter:drop-shadow(0 6px 14px rgba(5,30,66,.5))}
.season-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.sz{display:flex;flex-direction:column;background:#0f0f10;color:var(--cream);border-radius:24px;overflow:hidden;text-decoration:none;transition:transform .2s}
.sz:hover{transform:translateY(-4px)}
.sz-logo{display:flex;align-items:center;justify-content:center;height:190px;padding:22px}
.sz-logo img{max-width:100%;max-height:100%;object-fit:contain;mix-blend-mode:lighten}
.sz-b{padding:18px 22px 22px;background:var(--slate);flex:1;display:flex;flex-direction:column;gap:6px}
.sz-b small{font-size:13px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--sky)}
.sz-b b{font:400 28px/1.05 var(--serif);letter-spacing:-.02em}
.sz-b span{font-size:15px;line-height:1.4;color:var(--mist)}
.sz-photo{padding:0;position:relative}
.sz-photo picture,.sz-photo img{position:absolute;inset:0;width:100%;height:100%;max-width:none;max-height:none;object-fit:cover}
body:has(.season-dark){background:#0b0b0c}
.season-dark .sec{background:#0b0b0c;color:var(--cream)}
.season-dark .sec .h2,.season-dark .sec h2{color:var(--cream)}
.season-dark .sec .lede{color:var(--mist)}
.season-dark .sec .kicker{color:var(--sky)}
.season-dark .sz{background:#1a1a1c;outline:1px solid rgba(251,246,242,.08)}
.season-dark .pbanner .wave path,.season-dark .cta .wave path{fill:#0b0b0c}
.sz-b em{font-style:normal;font-weight:700;font-size:14px;margin-top:auto;padding-top:8px;color:#fff}
@media (max-width:980px){.event{grid-template-columns:1fr}.event-ph{min-height:300px}.season-grid{grid-template-columns:repeat(2,1fr)}.facts{grid-template-columns:repeat(2,1fr)}}
@media (max-width:560px){.ev-btns .pill{min-width:0;width:100%}.season-grid,.facts{grid-template-columns:1fr}}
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
    if s.get("camp"):
        desc = f"{s['title']} for Young Artists ages 6 to 11: auditions, a week of rehearsals and a performance on {html.unescape(s['perf_label'])}, 2027 at the Electric Theater in St. George, Utah."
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
    vt = s.get("virtual")
    if vt:   # in-person auditions done, video auditions still accepted (Adam, 2026-12-19)
        btn = f'<a class="pill" href="{vt["reg"]}">Register for a virtual audition</a><a class="pill pill-light" href="{vt["form"]}" target="_blank" rel="noopener">Virtual audition form</a>'
        kick = "2027 season &middot; Virtual auditions open"
    tickets_line = "Tickets go on sale closer to opening night."
    THEME_BG = {"brick": "#7a2420 url(/img/shows/little-shop/wall-audrey2.jpg) 70% 50%/cover",
                "charlie": "#4a2466 url(/img/shows/charlie/glow.jpg) center/cover",
                "nemo": "#0d4a82 url(/img/shows/finding-nemo/light-rays.jpg) center/cover",
                "addams": "#0a2a28 url(/img/shows/addams-family/wallpaper.jpg) center/cover",
                "annie": "#d8461c url(/img/shows/annie/sky.jpg) center/cover",
                "carol": "#050505 url(/img/shows/cc-bg.jpg) left bottom/cover"}
    theme = s.get("theme")
    brick_bg = f' style="background:{THEME_BG[theme]}"' if theme else ""
    if s["logo"]:
        lsrc = s.get("logo_src") or f'/img/shows/season-2027/{s["logo"]}.webp'
        logo_h2 = f'<img class="ev-logo" src="{lsrc}" alt="{ea(s["short"])}" loading="lazy">'
        # Adam 2026-12-19: the logo sits inside the schedule graphic, the text side opens with the season
        ph_logo = f'<img class="ev-ph-logo" src="{lsrc}" alt="{ea(s["short"])} logo" loading="lazy">'
        sched_head = f'<h2 id="sch-h" class="ev-season">{e(s["season"])}</h2>'
        about_art = f'<div class="art art-logo"{brick_bg}><img src="{lsrc}" alt="{ea(s["short"])} logo" loading="lazy"></div>'
    else:
        logo_h2 = e(s["title"])
        ph_logo = ""
        sched_head = f'<p class="kicker">{s["season"]}</p>\n        <h2 id="sch-h">{logo_h2}</h2>'
        about_art = '<div class="art">' + pic(s["photo"], s["alt"], ' loading="lazy" decoding="async"') + '</div>'
    team_html = ""
    if s.get("team"):
        team_html = '<section class="crew-sec" aria-labelledby="crew-h"><div class="wrap"><p class="kicker">Meet the team</p><h2 id="crew-h">The creative team</h2><ul class="crew-grid">' + "".join(
            f'<li><img src="/img/team/{slug}.webp" alt="{ea(name)}" loading="lazy" decoding="async"><div><b>{e(name)}</b><span>{e(role)}</span></div></li>'
            for slug, name, role in s["team"]) + '</ul></div></section>\n'
    facts = [("Performances", s["perf_label"], "2027 &middot; Electric Theater"),
             ("Ages", s["ages"], s["program"]),
             ("Auditions", "By video", "Virtual auditions open") if vt else ("Auditions", s["aud"], "Held in December" if s["aud"] == "Complete" else ("Register now" if s["reg"] else "Registration opens soon")),
             ("Fee", s["fee"], "If cast, due at the parent meeting") if s["fee"] else ("Tickets", s.get("ticket") or "Coming soon", "Sold through ThunderTix")]
    if s.get("camp"):
        facts[2] = ("Auditions", s["rows"][0][0].split(", ")[-1], "Show announced soon")
    facts_html = "".join(f'<div class="fact"><small>{a}</small><b>{b}</b><span>{c}</span></div>' for a, b, c in facts)
    rows = "\n".join(f"          <li>{sched_row(d, t)}</li>" for d, t in s["rows"])
    banner_btn = btn if reg or s.get("closed") else '<a class="pill" href="#schedule">See the dates</a>'
    more = f'<p class="note">Learn more about <a href="{s["more"]}">Aspire Performing Co.</a></p>' if s.get("more") else ""
    virtual = ""
    if vt:
        virtual = (f'<p class="note" id="virtual">Virtual auditions: <a href="{vt["reg"]}">register first</a>, then fill out the '
                   f'<a href="{vt["form"]}" target="_blank" rel="noopener">virtual audition form</a> and email a vocal video and a dance video to '
                   f'<a href="mailto:{vt["email"]}">{vt["email"]}</a>, with your Young Artist&rsquo;s name in the subject line.</p>')
    elif reg and not s.get("closed"):
        virtual = '<p class="note">Register first, and your confirmation email will include the link to choose your audition time. Can&rsquo;t attend in person? Write to <a href="mailto:production@encorepa.org">production@encorepa.org</a> about a virtual audition.</p>'
    main = f"""<main id="main">
<section class="pbanner{(' pb-' + theme) if theme else ''}" data-par-host>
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
      <div class="event-ph{' has-logo' if s['logo'] else ''}">{pic(s.get('event_photo') or s['photo'], '', ' loading="lazy" decoding="async"')}{ph_logo}</div>
      <div class="event-b">
        {sched_head}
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

<section class="sec{(' sec-' + theme) if theme else ''}" aria-labelledby="about-h"{'' if theme else ' style="padding-top:0"'}>
  <div class="wrap about-grid">
    <div>
      <p class="kicker">About the show</p>
      <h2 class="state" id="about-h">Step into <em>the story</em>.</h2>
      <p class="about-copy">{e(s['syn'])}</p>
      <p class="about-copy">We are looking for Young Artists ages {s['ages']} who are excited to sing, dance, act and bring this story to life. Whether you have performed with us for years or are stepping into the spotlight for the first time, this is a chance to grow your skills, make friends and build something together.</p>
    </div>
    {about_art}
  </div>
</section>
{team_html}

<section class="cta" aria-labelledby="cta-h">
  <div class="cta-ph">{pic('/img/gallery/a-christmas-carol-fezziwig', '', ' loading="lazy" decoding="async"')}</div>
  <div class="wrap cta-in">
    <h2 id="cta-h">The whole 2027 season</h2>
    <p>See every Encore production and camp in 2027, from winter through Christmas.</p>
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
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"https://www.encorepa.org/{s['slug']}", "name": s["title"]} for i, s in enumerate(SHOWS + CAMPS)]}
    def card(s):
        art = (f'<span class="sz-logo"><img src="/img/shows/season-2027/{s["logo"]}.webp" alt="" loading="lazy"></span>' if s["logo"]
               else f'<span class="sz-logo sz-photo">{pic(s["photo"], "", ' loading="lazy" decoding="async"')}</span>')
        sub = f'Ages {s["ages"]} &middot; Performance {s["perf_label"]}' if s.get("camp") else f'Ages {s["ages"]} &middot; Performances {s["perf_label"]}'
        return (f'      <a class="sz" href="{s.get("info") or "/" + s["slug"]}">{art}'
                f'<span class="sz-b"><small>{s["season"]} &middot; {s["program"]}</small><b>{e(s["short"])}</b><span>{sub}</span>'
                f'<em>Dates and details &rarr;</em></span></a>')
    cards = "\n".join(card(s) for s in SHOWS)
    camp_cards = "\n".join(card(s) for s in CAMPS)
    main = f"""<main id="main" class="season-dark">
<section class="pbanner" data-par-host>
  <div class="pb-ph" data-par="0.35" style="--pos:50% 40%">{pic('/img/shows/cc-banner', 'The company of A Christmas Carol on the Electric Theater stage', ' fetchpriority="high" decoding="async"')}</div>
  <div class="wrap pb-in" data-par="0.14" data-par-fade>
    <p class="kicker">Announcing our 2027 season</p>
    <h1>Nine shows. Eight camps. One stage.</h1>
    <p class="lede">From The Little Mermaid in February to A Christmas Carol in December, here is every Encore production and camp in 2027, with audition dates, rehearsal schedules and performances.</p>
    <div class="pb-acts"><a class="pill" href="#shows">See the shows</a><a class="pill pill-light" href="#camps">See the camps</a></div>
  </div>
  <svg class="wave" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 C 360 0 760 130 1080 60 C 1240 26 1360 40 1440 52 L1440 120 L0 120 Z"/></svg>
</section>

<section class="sec" id="shows" aria-labelledby="shows-h">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">The 2027 season</p><h2 class="h2" id="shows-h">Every show, <em>all year</em></h2></div>
      <p class="lede">Tap a show for its audition dates, rehearsal schedule and performances. Registration opens show by show, and we will announce each one here.</p>
    </div>
    <div class="season-grid">
{cards}
    </div>
  </div>
</section>

<section class="sec" id="camps" aria-labelledby="camps-h" style="padding-top:0">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">Encore camps &middot; Ages 6 to 11</p><h2 class="h2" id="camps-h">One week, <em>one show</em></h2></div>
      <p class="lede">Eight camps through the year. Young Artists audition, rehearse for a week and perform on the Electric Theater stage on the final night. Each camp&rsquo;s show is announced closer to the date.</p>
    </div>
    <div class="season-grid">
{camp_cards}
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

# Show brand colours: each show page restyles the site's own elements (nav links,
# buttons, kickers, fact labels, the schedule card, footer) in the show's palette,
# the way the old show pages did with --show-deep/--show-tint.
# teal: text on cream and the fill behind cream text; teal-d: hover and labels;
# sky: light accent on dark; slate: the dark cards. All pairs checked at AA (4.5+).
PALETTES = {
    "little-mermaid":                    ("#2a7178", "#1f585e", "#8fd8d6", "#08201f"),
    "little-shop":                       ("#a4302a", "#7a2420", "#f4a7a0", "#1d0b0c"),
    "bright-lights-of-broadway":         ("#8a5a12", "#6a440c", "#f3c35c", "#17120a"),
    "charlie-and-the-chocolate-factory": ("#7a2e86", "#5a1f63", "#ffd98a", "#1e1029"),
    "finding-nemo":                      ("#1765a8", "#0f4c80", "#c4f5ec", "#061c2c"),
    "addams-family":                     ("#1d6660", "#144c48", "#cdbfe6", "#071a19"),
    "villains-night-2027":               ("#6b47b8", "#51338f", "#c3a6ff", "#140d22"),
    "annie":                             ("#b3261e", "#8a1c16", "#ffb067", "#1f0b08"),
    "a-christmas-carol-2027":            ("#1f5560", "#163f47", "#f0dcc2", "#0b1c21"),
}

def with_palette(slug, html_doc):
    if slug not in PALETTES:
        return html_doc
    t, d, sk, sl = PALETTES[slug]
    css = (f'<style id="show-palette">:root{{--teal:{t};--teal-d:{d};--sky:{sk};--slate:{sl}}}'
           '.art-logo{background:var(--slate)}'
           'img[src*="/season-2027/"]{mix-blend-mode:lighten}</style>\n')   # logo files carry a black box
    return html_doc.replace("</head>", css + "</head>", 1)

if __name__ == "__main__":
    for s in SHOWS + CAMPS:
        if s.get("info"):   # cast: the show information page replaces the audition page
            continue
        (ROOT / f"{s['slug']}.html").write_text(with_palette(s["slug"], show_page(s)))
        print("wrote", s["slug"])
    (ROOT / "season.html").write_text(season_page())
    print("wrote season")
    # Adam 2026-12-19: photos always center on faces
    import subprocess, sys as _sys
    subprocess.run([_sys.executable, str(ROOT / "_build/face_focus.py")]
                   + [f"{s['slug']}.html" for s in SHOWS + CAMPS if not s.get("info")] + ["season.html"], cwd=ROOT)
