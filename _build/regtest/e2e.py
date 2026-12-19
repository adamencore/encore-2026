import json, urllib.request
from playwright.sync_api import sync_playwright
B="http://localhost:8811"
def fill(pg, i, slot_idx):
    pg.goto(B+"/little-shop-registration"); pg.wait_for_selector("input[name=slot_choice]")
    pg.fill("#f-first", f"Test{i}"); pg.fill("#f-last","Artist"); pg.fill("#f-dob","2010-05-0%d"%(i%9+1))
    pg.select_option("#f-gender","Female"); pg.fill("#f-school","Dixie High"); pg.fill("#f-gradelevel","10th"); pg.select_option("#f-shirt","Adult Small")
    pg.fill("#f-pfirst", f"Parent{i}"); pg.fill("#f-plast","Test"); pg.fill("#f-addr","1 Main St"); pg.fill("#f-zip","84780"); pg.fill("#f-pphone","4355550100"); pg.fill("#f-email", f"family{i}@example.com")
    pg.set_input_files("#f-head","headshot.jpg"); pg.set_input_files("#f-res","resume.pdf")
    pg.fill("#f-conf","None"); pg.fill("#f-songtitle","Somewhere That's Green"); pg.fill("#f-songlink","https://www.youtube.com/watch?v=example"); pg.fill("#f-songstart","0:45"); pg.fill("#f-songstop","1:50"); pg.fill("#f-songnotes","Skip the second verse"); pg.check("input[name=agree_commitment]"); pg.check("input[name=agree_terms]")
    radios=pg.locator("input[name=slot_choice]:not([disabled])"); radios.nth(slot_idx).check(force=True)
    return radios.nth(slot_idx).get_attribute("data-time")
with sync_playwright() as p:
    b=p.chromium.launch()
    # 1) family A registers at 6:00pm
    a=b.new_page(viewport={"width":1200,"height":900}); errs=[]; a.on("pageerror",lambda e:errs.append(str(e)))
    t=fill(a,1,0); a.screenshot(path="form-filled.png",full_page=True)
    a.click("#regBtn"); a.wait_for_selector("text=You’re registered"); print("A booked:",t,"| page:",a.inner_text("#regForm")[:60].replace("\n"," "))
    a.screenshot(path="thanks.png")
    # 2) family B sees 6:00 taken, and a stale tab tries to grab it
    bb=b.new_page(viewport={"width":390,"height":900}); bb.goto(B+"/little-shop-registration"); bb.wait_for_selector("input[name=slot_choice]")
    print("B sees 6:00pm disabled:", bb.locator("input[value='2027-01-06T1800']").is_disabled(), "| open:", bb.locator("input[name=slot_choice]:not([disabled])").count())
    bb.screenshot(path="mobile-picker.png",full_page=True)
    c=b.new_page(viewport={"width":1200,"height":900}); c.route("**/api/registration/slots*", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps({"slots":[{"id":"2027-01-06T1800","dayLabel":"Wednesday, January 6","label":"Vocal audition","time":"6:00pm","left":1}]})))
    fill(c,2,0); c.click("#regBtn"); c.wait_for_selector("#regErr", state="visible"); print("stale tab grabbing 6:00pm:", c.inner_text("#regErr"))
    # 3) family B books 6:05
    t2=fill(bb,3,0); bb.click("#regBtn"); bb.wait_for_selector("text=You’re registered"); print("B booked:",t2)
    # 4) outbox
    box=json.load(urllib.request.urlopen(B+"/__outbox"))
    for m in box["OUTBOX"]: print("EMAIL ->",m["to"],"|",m["subject"])
    fam=[m for m in box["OUTBOX"] if m["to"]==["family1@example.com"]][0]
    open("email-family.html","w").write(fam["html"]); open("email-team.html","w").write([m for m in box["OUTBOX"] if m["to"]==["hello@encorepa.org"]][0]["html"])
    import re; link=re.search(r'href="([^"]*change=[^"]*)"',fam["html"]).group(1); print("change link:",link)
    s=box["SUBMISSIONS"][0]; print("saved fields:",sorted(k for k in s if k!='bot-field')); print("files:",s["headshot"],s["resume"])
    # 5) family A changes time with email link
    m=b.new_page(viewport={"width":1200,"height":900}); m.goto(link); m.wait_for_selector("#chgBtn")
    m.locator("input[value='2027-01-06T1830']").check(force=True); m.click("#chgBtn"); m.wait_for_selector("#chgErr",state="visible"); print("change:",m.inner_text("#chgErr")); m.screenshot(path="change.png",full_page=True)
    # 6) roster
    r=json.load(urllib.request.urlopen(B+"/team/api/registrations?form=little-shop-2027-registration")); print("roster:",r["count"],[x["time"] for x in r["rows"]])
    print("csv:\n"+urllib.request.urlopen(B+"/team/api/registrations?form=little-shop-2027-registration&format=csv").read().decode())
    print("page errors:",errs)
    b.close()
