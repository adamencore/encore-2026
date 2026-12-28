"""Build join-our-team.html from the contact.html shell."""
import re, json, html
import os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
src = open(R + 'contact.html', encoding='utf-8').read()

TITLE = 'Join Our Team: Stage Manager, Company Manager, Tech Crew and Social Media Jobs | Encore'
DESC = ('Encore Performing Arts in St. George, Utah is always hiring stage managers, company managers '
        'tech crew and a social media manager for youth theater at the Electric Theater. Apply online.')
URL = 'https://www.encorepa.org/join-our-team'
OG = 'https://www.encorepa.org/img/gallery/hadestown-finale.jpg'

def ea(s): return html.escape(s, quote=True)

head, rest = src.split('<main id="main">', 1)
main_old, tail = rest.split('</main>', 1)

head = re.sub(r'<title>.*?</title>', f'<title>{html.escape(TITLE)}</title>', head, flags=re.S)
for pat, val in [(r'(<meta name="description" content=")[^"]*', DESC),
                 (r'(<meta property="og:description" content=")[^"]*', DESC),
                 (r'(<meta name="twitter:description" content=")[^"]*', DESC),
                 (r'(<meta property="og:title" content=")[^"]*', 'Join the Encore team'),
                 (r'(<meta name="twitter:title" content=")[^"]*', 'Join the Encore team'),
                 (r'(<meta property="og:image:alt" content=")[^"]*', 'An Encore Performing Arts cast on stage at the Electric Theater')]:
    head = re.sub(pat, lambda m: m.group(1) + ea(val), head)
head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + URL, head)
head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + URL, head)
head = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m.group(1) + OG, head)
head = head.replace('<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n', '')
head = head.replace('<script src="https://elfsightcdn.com/platform.js" async></script>\n', '')

ROLES = [
  dict(id='stage-manager', title='Stage Manager', img='/img/blog/backstage-at-les-miserables/000',
       alt="Looking out from the wings at an Encore performer on stage", pos='50% 40%',
       tags=['Contract', 'Per production', 'Evenings and Saturdays'],
       summary='Run the room from first rehearsal to closing night. You keep the cast, crew and creative team on the same page and call the show from the booth.',
       do=['Run rehearsals with the director and keep the schedule moving',
           'Track blocking, props and cues in the prompt book',
           'Send rehearsal and performance reports to the team',
           'Call cues for lights, sound and scene changes during tech and performances',
           'Look after Young Artists backstage and keep the space safe'],
       want=['Calm, organized and clear under pressure',
             'Experience in stage management, school theater or event production helps',
             'Comfortable leading teens and working with families',
             'Available most rehearsals plus tech week and every performance']),
  dict(id='company-manager', title='Company Manager', img='/img/blog/backstage-at-les-miserables/001',
       alt='A group of Encore cast members smiling backstage in costume', pos='50% 35%',
       tags=['Contract', 'Per production', 'Flexible hours'],
       summary='Be the hub between Encore, the production team and cast families, so everyone knows where to be and what to bring.',
       do=['Send weekly updates, calendars and call times to cast families',
           'Track attendance, conflicts and check-in at rehearsals',
           'Coordinate volunteers, costume fittings, photos and cast events',
           'Answer family questions and pass concerns to the right person',
           'Support the stage manager and director on show logistics'],
       want=['Great communicator, warm and quick to reply',
             'Organized with spreadsheets, email and group messaging',
             'Experience as a theater parent, coordinator or office lead helps',
             'Able to be at key rehearsals, tech week and performances']),
  dict(id='tech-crew', title='Tech Crew', img='/img/blog/building-more-than-a-set/set-build',
       alt='An Encore crew member painting a set piece for Little Women', pos='50% 50%',
       tags=['Part-time', 'Tech week and performances', 'Lights, sound, sets'],
       summary='Make the magic work. Build and run the lights, sound, microphones, sets and scene changes that bring each show to life.',
       do=['Help build, paint and load in sets and props',
           'Run lights, sound or microphones from the booth',
           'Work scene changes and fly or deck crew during the show',
           'Help hang, focus and strike equipment at the Electric Theater',
           'Teach and mentor Young Artists who want to learn tech'],
       want=['Hands-on and safety minded',
             'Experience with lights, sound, mics or carpentry is a plus, and we will train the right people',
             'Reliable for tech week and every performance of your show',
             'Ages 18 and up (Young Artists can apply to our Youth Tech program)']),
  dict(id='social-media-manager', title='Social Media Manager', img='/img/blog/lion-king-jr-2026-behind-the-scenes/backstage-makeup',
       alt='Encore crew members doing stage makeup on cast members backstage before The Lion King Jr.', pos='50% 35%',
       tags=['Part-time', 'Ongoing', 'Instagram, Facebook, TikTok'],
       summary='Tell the Encore story every week. Share the rehearsals, backstage moments and opening nights that make families want to be part of it.',
       do=['Plan and post a steady calendar across Instagram, Facebook and TikTok',
           'Capture photos and short videos at rehearsals, tech and performances',
           'Promote auditions, classes, ticket sales and fundraising campaigns',
           'Reply to comments and messages, and pass questions to the right person',
           'Follow our photo guidelines for Young Artists and track what works'],
       want=['A natural storyteller with a good eye for photos and video',
             'Experience running social accounts for a brand, school or nonprofit helps',
             'Comfortable with Canva, CapCut or similar tools',
             'Able to be at key rehearsals and performances, with the rest done on your own time']),
]

def card(r):
    tags = ''.join(f'<li>{html.escape(t)}</li>' for t in r['tags'])
    do = ''.join(f'<li>{html.escape(x)}</li>' for x in r['do'])
    want = ''.join(f'<li>{html.escape(x)}</li>' for x in r['want'])
    return f'''<article class="job" id="{r['id']}" aria-labelledby="{r['id']}-h">
      <div class="job-ph"><picture><source type="image/webp" srcset="{r['img']}.webp"><img data-focus="auto" style="object-position:{r['pos']}" src="{r['img']}.jpg" alt="{ea(r['alt'])}" loading="lazy" decoding="async"></picture><span class="job-badge">Always hiring</span></div>
      <div class="job-b">
        <p class="job-loc">St. George, Utah &middot; The Electric Theater</p>
        <h3 id="{r['id']}-h">{html.escape(r['title'])}</h3>
        <ul class="job-tags">{tags}</ul>
        <p class="job-sum">{html.escape(r['summary'])}</p>
        <details class="job-more"><summary>Role details</summary>
          <div class="job-cols"><div><h4>What you&rsquo;ll do</h4><ul>{do}</ul></div><div><h4>What we&rsquo;re looking for</h4><ul>{want}</ul></div></div>
        </details>
        <a class="pill" href="#apply" data-role="{html.escape(r['title'])}">Apply now</a>
      </div>
    </article>'''

OPTIONS = ['Stage Manager', 'Company Manager', 'Tech Crew', 'Social Media Manager', 'More than one, or not sure yet']
opts = '<option value="" disabled selected>Choose a position</option>' + ''.join(f'<option>{html.escape(o)}</option>' for o in OPTIONS)

MAIN = f'''<main id="main">
<section class="pbanner" data-par-host>
  <div class="pb-ph" data-par="0.35" style="--pos:50% 40%" data-focus="auto"><picture><source type="image/webp" srcset="/img/gallery/hadestown-finale.webp"><img data-focus="auto" src="/img/gallery/hadestown-finale.jpg" alt="An Encore cast on stage under the lights at the Electric Theater" fetchpriority="high" decoding="async"></picture></div>
  <div class="wrap pb-in" data-par="0.14" data-par-fade>
    <p class="kicker">Careers at Encore &middot; St. George, Utah</p>
    <h1>Join our team</h1>
    <p class="lede">We&rsquo;re always hiring stage managers, company managers, tech crew and a social media manager who love live theater and want to help Young Artists shine.</p>
    <div class="pb-acts"><a class="pill" href="#roles">See open roles</a><a class="pill pill-light" href="#apply">Apply now</a></div>
  </div>
  <svg class="wave" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 C 360 0 760 130 1080 60 C 1240 26 1360 40 1440 52 L1440 120 L0 120 Z"/></svg>
</section>

<section class="sec" id="roles" aria-labelledby="roles-h">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">Open roles</p><h2 class="h2" id="roles-h">Work behind the curtain</h2></div>
      <p class="lede">Encore produces shows all year at the historic Electric Theater. These are paid positions. Production roles are hired show by show, and we keep every application on file for upcoming productions.</p>
    </div>
    <div class="jobs">
      {''.join(card(r) for r in ROLES)}
    </div>
  </div>
</section>

<section class="sec why" aria-labelledby="why-h">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">Why Encore</p><h2 class="h2" id="why-h">A team that builds people, not just shows</h2></div>
    </div>
    <ul class="perks">
      <li><b>Real stage, real shows</b><span>Work full productions at the historic Electric Theater in downtown St. George.</span></li>
      <li><b>Mentor the next generation</b><span>Help Young Artists grow in confidence, on stage and off.</span></li>
      <li><b>Show by show</b><span>Pick up the productions that fit your schedule.</span></li>
      <li><b>Safe for everyone</b><span>Every team member completes a background check before working with Young Artists.</span></li>
    </ul>
  </div>
</section>

<section class="sec" id="apply" aria-labelledby="apply-h">
  <div class="wrap cf">
    <div class="form-card">
      <p class="kicker">Apply</p>
      <h2 id="apply-h">Tell us about you</h2>
      <p>One short form for every role. Pick the position you want and we&rsquo;ll reach out when a production fits.</p>
      <form name="join-our-team" method="POST" data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" action="/join-our-team?applied=1" class="jform" id="jobForm">
        <input type="hidden" name="form-name" value="join-our-team">
        <input type="hidden" name="subject" value="New Join Our Team application">
        <p class="hp"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
        <div class="row2">
          <label>First name<input name="first-name" required autocomplete="given-name"></label>
          <label>Last name<input name="last-name" required autocomplete="family-name"></label>
        </div>
        <div class="row2">
          <label>Email<input type="email" name="email" required autocomplete="email"></label>
          <label>Phone<input type="tel" name="phone" required autocomplete="tel"></label>
        </div>
        <label>Position you&rsquo;re interested in<select name="position" id="jobPos" required>{opts}</select></label>
        <label>Your experience<textarea name="experience" rows="4" required placeholder="Shows, crews or teams you have worked on, and what you did."></textarea></label>
        <label>Availability<textarea name="availability" rows="2" placeholder="Evenings, Saturdays, tech weeks, any dates you are away."></textarea></label>
        <div class="row2">
          <label>Resume (optional)<input type="file" name="resume" accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"></label>
          <label>How did you hear about us?<input name="heard"></label>
        </div>
        <label class="chk"><input type="checkbox" name="background-check" value="yes" required> I understand Encore team members complete a background check before working with Young Artists.</label>
        <button class="pill" type="submit">Send application</button>
        <p class="jmsg" id="jobMsg" role="status" aria-live="polite"></p>
      </form>
      <p class="form-alt">Questions? Email <a href="mailto:hello@encorepa.org">hello@encorepa.org</a> or call <a href="tel:+14354140049">(435) 414-0049</a>.</p>
    </div>
    <div class="side">
      <div class="info">
        <h3>How it works</h3>
        <ol class="steps">
          <li><b>Apply</b><span>Send this form once. It covers every role.</span></li>
          <li><b>Chat with us</b><span>We&rsquo;ll call or email to talk about upcoming shows.</span></li>
          <li><b>Background check</b><span>Required before you work with Young Artists.</span></li>
          <li><b>Join a production</b><span>Meet the team and get to work.</span></li>
        </ol>
      </div>
      <div class="info">
        <h3>Under 18?</h3>
        <p>Young Artists who love tech can apply to our <a href="/youth-tech-application">Youth Tech program</a>.</p>
      </div>
    </div>
  </div>
</section>
</main>'''

CSS = '''<style id="jobs-css">
.jobs{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin-top:36px}
.job{background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.08);display:flex;flex-direction:column}
.job-ph{position:relative;aspect-ratio:4/3;overflow:hidden;background:#222}
.job-ph picture{display:block;height:100%}
.job-ph img{width:100%;height:100%;object-fit:cover;display:block}
.job-badge{position:absolute;top:14px;left:14px;background:#e46038;color:#fff;font-weight:700;font-size:12px;letter-spacing:.08em;text-transform:uppercase;padding:7px 12px;border-radius:999px}
.job-b{padding:24px 24px 28px;display:flex;flex-direction:column;gap:12px;flex:1}
.job-loc{margin:0;font-size:13px;color:#5b6b70}
.job-b h3{margin:0;font-size:30px;line-height:1.1}
.job-tags{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:8px}
.job-tags li{font-size:13px;font-weight:700;color:#10789c;background:#e7f2f6;border-radius:999px;padding:5px 11px}
.job-sum{margin:0}
.job-more summary{cursor:pointer;font-weight:700;color:#10789c}
.job-cols{display:grid;gap:14px;margin-top:12px}
.job-cols h4{margin:0 0 6px;font-size:15px}
.job-cols ul{margin:0;padding-left:20px;display:grid;gap:4px;font-size:15px}
.job .pill{margin-top:auto;align-self:stretch;justify-content:center;text-align:center;box-sizing:border-box;max-width:100%;min-width:0;white-space:normal}
.perks{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.perks li{background:#fff;border-radius:18px;padding:22px;display:grid;gap:6px}
.perks b{font-size:18px}
.jform{display:grid;gap:16px;margin-top:18px}
.jform label{display:grid;gap:6px;font-weight:700;font-size:15px}
.jform input:not([type=checkbox]),.jform select,.jform textarea{font:inherit;font-weight:400;padding:12px 14px;border:1px solid #c9d3d6;border-radius:12px;background:#fff;width:100%;box-sizing:border-box}
.jform input[type=file]{padding:9px}
.jform .row2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.jform .chk{display:flex;gap:10px;align-items:flex-start;font-weight:400}
.jform .chk input{margin-top:4px;width:18px;height:18px;flex:none}
.jform button{justify-self:start;border:0;cursor:pointer}
.jform .hp{position:absolute;left:-9999px}
.jmsg{margin:0;font-weight:700}
.jmsg.ok{color:#10789c}.jmsg.err{color:#b3261e}
.steps{margin:0;padding-left:22px;display:grid;gap:12px}
.steps li{display:grid;gap:2px}
#roles,#apply,.job{scroll-margin-top:140px}
@media (max-width:1280px){.jobs{grid-template-columns:1fr 1fr}}
@media (max-width:980px){.jobs{grid-template-columns:1fr 1fr}.perks{grid-template-columns:1fr 1fr}}
@media (max-width:560px){.jobs,.perks,.jform .row2{grid-template-columns:1fr}.job .pill,.jform button{align-self:stretch;justify-self:stretch;text-align:center}}
</style>
'''

JS = '''<script>
(function(){
  var f=document.getElementById('jobForm'),pos=document.getElementById('jobPos'),msg=document.getElementById('jobMsg');
  document.querySelectorAll('[data-role]').forEach(function(a){a.addEventListener('click',function(){pos.value=a.getAttribute('data-role')})});
  var m=location.hash.match(/^#apply-(.+)/);if(m){var r={'stage-manager':'Stage Manager','company-manager':'Company Manager','tech-crew':'Tech Crew','social-media-manager':'Social Media Manager'}[m[1]];if(r){pos.value=r;document.getElementById('apply').scrollIntoView()}}
  f.addEventListener('submit',function(e){
    e.preventDefault();
    var file=f.querySelector('input[type=file]').files[0];
    if(file&&file.size>8*1024*1024){msg.className='jmsg err';msg.textContent='That file is over 8 MB. Please attach a smaller resume or leave it off and email it to hello@encorepa.org.';return}
    var btn=f.querySelector('button');btn.disabled=true;msg.className='jmsg';msg.textContent='Sending...';
    fetch('/',{method:'POST',body:new FormData(f)}).then(function(r){
      if(!r.ok)throw 0;
      f.reset();msg.className='jmsg ok';msg.textContent='Thank you! Your application is in, and we will be in touch soon.';
      if(window.gtag)gtag('event','job_application',{position:pos.value});
    }).catch(function(){msg.className='jmsg err';msg.textContent='Something went wrong. Please email hello@encorepa.org and we will follow up.'}).finally(function(){btn.disabled=false});
  });
})();
</script>
'''

head = head.replace('</head>', CSS + '</head>', 1)
out = head + MAIN + tail
out = out.replace('</body>', JS + '</body>', 1)
open(R + 'join-our-team.html', 'w', encoding='utf-8').write(out)
print('ok', len(out))

# ---- JSON-LD: replace contact page schema with job postings ----
s = open(R + 'join-our-team.html', encoding='utf-8').read()
org = {"@type": "Organization", "name": "Encore Performing Arts", "sameAs": "https://www.encorepa.org", "logo": "https://www.encorepa.org/img/icons/encore-app-512.png"}
loc = {"@type": "Place", "address": {"@type": "PostalAddress", "streetAddress": "68 E Tabernacle Street", "addressLocality": "St. George", "addressRegion": "UT", "postalCode": "84770", "addressCountry": "US"}}
etype = {'stage-manager': 'CONTRACTOR', 'company-manager': 'CONTRACTOR', 'tech-crew': ['PART_TIME', 'CONTRACTOR'], 'social-media-manager': ['PART_TIME', 'CONTRACTOR']}
graph = [{"@type": "WebPage", "@id": URL, "url": URL, "name": "Join Our Team", "description": DESC, "isPartOf": {"@type": "WebSite", "name": "Encore Performing Arts", "url": "https://www.encorepa.org/"}}]
for r in ROLES:
    d = '<p>' + r['summary'] + '</p><p>What you will do:</p><ul>' + ''.join(f'<li>{x}</li>' for x in r['do']) + '</ul><p>What we are looking for:</p><ul>' + ''.join(f'<li>{x}</li>' for x in r['want']) + '</ul>'
    graph.append({"@type": "JobPosting", "title": r['title'], "description": d, "datePosted": "2026-12-28",
                  "employmentType": etype[r['id']], "hiringOrganization": org, "jobLocation": loc,
                  "directApply": True, "url": URL + '#' + r['id']})
ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + ld + '</script>', s, count=1, flags=re.S)
open(R + 'join-our-team.html', 'w', encoding='utf-8').write(s)
print('ld ok', s.count('application/ld+json'))
