"""Build youth-tech-application.html from the contact.html shell, in the Join Our Team style.
Netlify form `youth-tech-application` (logged to the Encore Website Form Submissions sheet by
netlify/functions/submission-created.mjs). Run, then: python3 _build/face_focus.py youth-tech-application.html
"""
import re, json, html, os

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
src = open(R + 'contact.html', encoding='utf-8').read()

TITLE = 'Youth Tech Crew Application | Encore Performing Arts'
DESC = ('Young Artists who love the behind-the-scenes side of theater can apply to Encore\u2019s youth tech crew: '
        'lighting, sound, props, sets, wardrobe and backstage, at the Electric Theater in St. George, Utah.')
URL = 'https://www.encorepa.org/youth-tech-application'
PHOTO = '/img/blog/lion-king-jr-2026-behind-the-scenes/backstage-makeup'
OG = 'https://www.encorepa.org' + PHOTO + '.jpg'

def ea(s): return html.escape(s, quote=True)

head, rest = src.split('<main id="main">', 1)
main_old, tail = rest.split('</main>', 1)
head = re.sub(r'<title>.*?</title>', f'<title>{html.escape(TITLE)}</title>', head, flags=re.S)
for pat, val in [(r'(<meta name="description" content=")[^"]*', DESC),
                 (r'(<meta property="og:description" content=")[^"]*', DESC),
                 (r'(<meta name="twitter:description" content=")[^"]*', DESC),
                 (r'(<meta property="og:title" content=")[^"]*', 'Join the Encore youth tech crew'),
                 (r'(<meta name="twitter:title" content=")[^"]*', 'Join the Encore youth tech crew'),
                 (r'(<meta property="og:image:alt" content=")[^"]*', 'Encore crew members doing stage makeup on cast members backstage')]:
    head = re.sub(pat, lambda m: m.group(1) + ea(val), head)
head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + URL, head)
head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + URL, head)
head = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*', lambda m: m.group(1) + OG, head)
head = head.replace('<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n', '')
head = head.replace('<script src="https://elfsightcdn.com/platform.js" async></script>\n', '')

POSITIONS = [
  ('Production Assistant', 'Help the stage manager and director keep rehearsals organized and on time.'),
  ('Lighting Operator', 'Run the light board from the booth during tech week and performances.', True),
  ('Sound Operator', 'Run sound cues from the booth and help the crew with microphones.', True),
  ('Props Assistant', 'Track, set and reset props so every scene is ready.'),
  ('Set/Load In Assistant', 'Help build, paint and move sets into the theater.'),
  ('Wardrobe Assistant', 'Help with costumes, quick changes and repairs.'),
  ('Backstage Assistant', 'Work scene changes and help the crew backstage during the show.'),
]
SHOWS = ['The Little Mermaid Jr.', 'Little Shop of Horrors', 'Bright Lights of Broadway',
         'Charlie and the Chocolate Factory', 'Finding Nemo Jr.', 'The Addams Family', 'Villains Night',
         'Annie Jr.', 'A Christmas Carol', 'Aspire Performing Co.', 'Any upcoming show', 'Other']

def opts(items, ph):
    return f'<option value="" disabled selected>{ph}</option>' + ''.join(f'<option>{html.escape(o)}</option>' for o in items)

POSITIONS = [p if len(p) == 3 else (p[0], p[1], False) for p in POSITIONS]
pos_cards = ''.join(f'<li><b>{html.escape(t)}</b>' + ('<em class="age">Ages 16 and up*</em>' if booth else '') + f'<span>{html.escape(d)}</span></li>' for t, d, booth in POSITIONS)

MAIN = f'''<main id="main">
<section class="pbanner" data-par-host>
  <div class="pb-ph" data-par="0.35" style="--pos:50% 40%" data-focus="auto"><picture><source type="image/webp" srcset="{PHOTO}.webp"><img data-focus="auto" src="{PHOTO}.jpg" alt="Encore crew members doing stage makeup on cast members backstage" fetchpriority="high" decoding="async"></picture></div>
  <div class="wrap pb-in" data-par="0.14" data-par-fade>
    <p class="kicker">Youth Tech Crew &middot; St. George, Utah</p>
    <h1>Join the crew</h1>
    <p class="lede">Love the behind-the-scenes side of theater? Young Artists can join an Encore production as part of our youth tech crew and learn lighting, sound, props, sets and wardrobe from our production team.</p>
    <div class="pb-acts"><a class="pill" href="#positions">See positions</a><a class="pill pill-light" href="#apply">Apply now</a></div>
  </div>
  <svg class="wave" viewBox="0 0 1440 120" preserveAspectRatio="none" aria-hidden="true"><path d="M0 70 C 360 0 760 130 1080 60 C 1240 26 1360 40 1440 52 L1440 120 L0 120 Z"/></svg>
</section>

<section class="sec" id="positions" aria-labelledby="pos-h">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">Positions</p><h2 class="h2" id="pos-h">Find your spot backstage</h2></div>
      <p class="lede">Pick the job that sounds like you, or tell us you&rsquo;re not sure yet. No experience is needed to apply.</p>
    </div>
    <ul class="ypos">{pos_cards}</ul>
    <p class="footnote">*Booth positions are for ages 16 and up. Exceptions may be made, so if you are younger and have booth experience, tell us about it in your application.</p>
  </div>
</section>

<section class="sec why" aria-labelledby="why-h">
  <div class="wrap">
    <div class="split-head">
      <div><p class="kicker">Why join</p><h2 class="h2" id="why-h">Real shows, real skills</h2></div>
    </div>
    <ul class="perks">
      <li><b>Learn from the pros</b><span>Work alongside Encore&rsquo;s stage managers and tech crew on a full production.</span></li>
      <li><b>The Electric Theater</b><span>Run real equipment in the historic theater in downtown St. George.</span></li>
      <li><b>Build your resume</b><span>Get hands-on experience you can put on a resume or college application.</span></li>
      <li><b>Family in the loop</b><span>A parent or guardian confirms every application, and we keep them in the loop.</span></li>
    </ul>
  </div>
</section>

<section class="sec" id="apply" aria-labelledby="apply-h">
  <div class="wrap cf">
    <div class="form-card">
      <p class="kicker">Apply</p>
      <h2 id="apply-h">Youth tech application</h2>
      <p>Tell us about you and the show you&rsquo;d like to work on. We&rsquo;ll reach out to you and your parent or guardian.</p>
      <form name="youth-tech-application" method="POST" data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" action="/youth-tech-application?applied=1" class="jform" id="ytForm">
        <input type="hidden" name="form-name" value="youth-tech-application">
        <input type="hidden" name="subject" value="New Youth Tech application">
        <p class="hp"><label>Leave this empty <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
        <h3 class="fh">About you</h3>
        <div class="row2">
          <label>First name<input name="first-name" required autocomplete="given-name"></label>
          <label>Last name<input name="last-name" required autocomplete="family-name"></label>
        </div>
        <div class="row3">
          <label>Age<input type="number" name="age" min="8" max="18" inputmode="numeric" required></label>
          <label>Email<input type="email" name="email" required autocomplete="email"></label>
          <label>Phone<input type="tel" name="phone" required autocomplete="tel"></label>
        </div>
        <h3 class="fh">The show</h3>
        <div class="row2">
          <label>Show or program<select name="show" id="ytShow" required>{opts(SHOWS, 'Choose a show')}</select></label>
          <label>Position<select name="position" id="ytPos" required>{opts([p[0] for p in POSITIONS] + ['Not sure yet'], 'Choose a position')}</select></label>
        </div>
        <p class="note" id="ytBooth" hidden>Booth positions are for ages 16 and up, with some exceptions. If you are younger, tell us about any booth experience below.</p>
        <label id="ytOtherWrap" hidden>Which show or program?<input name="show-other" id="ytOther"></label>
        <label>Any experience? (optional)<textarea name="experience" rows="3" placeholder="School shows, crews, clubs, or anything you have built or run."></textarea></label>
        <label>Availability<textarea name="availability" rows="2" placeholder="School nights, Saturdays, any dates you are away."></textarea></label>
        <div class="row2">
          <label>Resume (optional)<input type="file" name="resume" accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"></label>
          <label>How did you hear about us?<input name="heard"></label>
        </div>
        <h3 class="fh">Parent or guardian</h3>
        <div class="row2">
          <label>Parent or guardian name<input name="parent-name" required autocomplete="off"></label>
          <label>Parent or guardian phone<input type="tel" name="parent-phone" required autocomplete="off"></label>
        </div>
        <label>Parent or guardian email<input type="email" name="parent-email" required autocomplete="off"></label>
        <label class="chk"><input type="checkbox" name="parent-confirm" value="yes" required> I confirm that my parent or guardian is aware of and supports my application for this position.</label>
        <button class="pill" type="submit">Send application</button>
        <p class="jmsg" id="ytMsg" role="status" aria-live="polite"></p>
      </form>
      <p class="form-alt">Questions? Email <a href="mailto:hello@encorepa.org">hello@encorepa.org</a> or call <a href="tel:+14354140049">(435) 414-0049</a>.</p>
    </div>
    <div class="side">
      <div class="info">
        <h3>How it works</h3>
        <ol class="steps">
          <li><b>Apply</b><span>Send this form with your parent or guardian.</span></li>
          <li><b>Hear from us</b><span>We&rsquo;ll reach out about the show and the schedule.</span></li>
          <li><b>Learn the ropes</b><span>Train with the crew during rehearsals and tech week.</span></li>
          <li><b>Run the show</b><span>Take your spot for every performance.</span></li>
        </ol>
      </div>
      <div class="info">
        <h3>18 or older?</h3>
        <p>We hire stage managers, company managers, tech crew and more. See <a href="/join-our-team">Join Our Team</a>.</p>
      </div>
    </div>
  </div>
</section>
</main>'''

CSS = '''<style id="yt-css">
.ypos{list-style:none;margin:36px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.ypos li{background:#fff;border-radius:18px;padding:22px;display:grid;gap:6px;align-content:start;box-shadow:0 10px 30px rgba(0,0,0,.06);border-top:5px solid #e46038}
.ypos li:nth-child(even){border-top-color:#10789c}
.ypos b{font-size:19px}
.ypos .age{font-style:normal;font-weight:700;font-size:13px;letter-spacing:.04em;text-transform:uppercase;color:#a8401f}
.footnote{margin:18px 0 0;font-size:15px;max-width:760px}
.jform .note{margin:0;padding:12px 14px;border-radius:12px;background:#fdeee8;font-size:15px}
.jform .note[hidden]{display:none}
.perks{list-style:none;margin:28px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}
.perks li{background:#fff;border-radius:18px;padding:22px;display:grid;gap:6px}
.perks b{font-size:18px}
.jform{display:grid;gap:16px;margin-top:18px}
.jform .fh{margin:10px 0 0;font-size:20px}
.jform label{display:grid;gap:6px;font-weight:700;font-size:15px}
.jform label[hidden]{display:none}
.jform input:not([type=checkbox]),.jform select,.jform textarea{font:inherit;font-weight:400;padding:12px 14px;border:1px solid #c9d3d6;border-radius:12px;background:#fff;width:100%;box-sizing:border-box;min-width:0}
.jform input[type=file]{padding:9px}
.jform .row2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.jform .row3{display:grid;grid-template-columns:110px 1fr 1fr;gap:16px}
.jform .chk{display:flex;gap:10px;align-items:flex-start;font-weight:400}
.jform .chk input{margin-top:4px;width:18px;height:18px;flex:none}
.jform button{justify-self:start;border:0;cursor:pointer}
.jform .hp{position:absolute;left:-9999px}
.jmsg{margin:0;font-weight:700}
.jmsg.ok{color:#10789c}.jmsg.err{color:#b3261e}
.steps{margin:0;padding-left:22px;display:grid;gap:12px}
.steps li{display:grid;gap:2px}
#positions,#apply{scroll-margin-top:140px}
@media (max-width:1100px){.ypos{grid-template-columns:1fr 1fr 1fr}}
@media (max-width:980px){.ypos,.perks{grid-template-columns:1fr 1fr}.jform .row3{grid-template-columns:1fr 1fr}.jform .row3 label:first-child{grid-column:1/-1}}
@media (max-width:560px){.ypos,.perks,.jform .row2,.jform .row3{grid-template-columns:1fr}.jform button{justify-self:stretch;text-align:center}}
</style>
'''

JS = '''<script>
(function(){
  var f=document.getElementById('ytForm'),msg=document.getElementById('ytMsg'),show=document.getElementById('ytShow'),ow=document.getElementById('ytOtherWrap'),oi=document.getElementById('ytOther');
  var pos=document.getElementById('ytPos'),age=f.querySelector('[name=age]'),bn=document.getElementById('ytBooth');
  function booth(){var b=/Lighting|Sound/.test(pos.value),a=parseInt(age.value,10);bn.hidden=!(b&&a&&a<16)}
  pos.addEventListener('change',booth);age.addEventListener('input',booth);
  show.addEventListener('change',function(){var o=show.value==='Other';ow.hidden=!o;oi.required=o;if(!o)oi.value=''});
  f.addEventListener('submit',function(e){
    e.preventDefault();
    var file=f.querySelector('input[type=file]').files[0];
    if(file&&file.size>8*1024*1024){msg.className='jmsg err';msg.textContent='That file is over 8 MB. Please attach a smaller resume or leave it off.';return}
    var btn=f.querySelector('button');btn.disabled=true;msg.className='jmsg';msg.textContent='Sending...';
    fetch('/',{method:'POST',body:new FormData(f)}).then(function(r){
      if(!r.ok)throw 0;
      var p=document.getElementById('ytPos').value;
      f.reset();ow.hidden=true;bn.hidden=true;oi.required=false;msg.className='jmsg ok';msg.textContent='Thank you! Your application is in. We will be in touch with you and your parent or guardian soon.';
      if(window.gtag)gtag('event','youth_tech_application',{position:p});
    }).catch(function(){msg.className='jmsg err';msg.textContent='Something went wrong. Please email hello@encorepa.org and we will follow up.'}).finally(function(){btn.disabled=false});
  });
})();
</script>
'''

head = head.replace('</head>', CSS + '</head>', 1)
out = head + MAIN + tail
out = out.replace('</body>', JS + '</body>', 1)
ld = json.dumps({"@context": "https://schema.org", "@graph": [
    {"@type": "WebPage", "@id": URL, "url": URL, "name": "Youth Tech Crew Application", "description": DESC,
     "isPartOf": {"@type": "WebSite", "name": "Encore Performing Arts", "url": "https://www.encorepa.org/"}}]}, ensure_ascii=False)
out = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + ld + '</script>', out, count=1, flags=re.S)
open(R + 'youth-tech-application.html', 'w', encoding='utf-8').write(out)
print('ok', len(out), 'ld', out.count('application/ld+json'))
