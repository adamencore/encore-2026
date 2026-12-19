import json, re, urllib.request
from playwright.sync_api import sync_playwright
B="http://localhost:8811"
def fill(pg):
    pg.fill("#f-first","Maya"); pg.fill("#f-last","O'Neil"); pg.fill("#f-dob","2009-04-03")
    pg.select_option("#f-gender","Female"); pg.fill("#f-school","Dixie High"); pg.fill("#f-gradelevel","11th"); pg.select_option("#f-shirt","Adult Small"); pg.fill("#f-pants","26x30")
    pg.fill("#f-pfirst","Lena"); pg.fill("#f-plast","O'Neil"); pg.fill("#f-pphone","4355550100"); pg.fill("#f-email","lena@example.com"); pg.fill("#f-addr","12 Main St"); pg.fill("#f-zip","04780")
    pg.set_input_files("#f-head","headshot.jpg"); pg.set_input_files("#f-res","resume.pdf"); pg.fill("#f-conf","=1+1 not a formula")
    pg.fill("#f-songtitle","Somewhere That's Green"); pg.set_input_files("#f-song","song.mp3"); pg.fill("#f-songstart","0:26"); pg.fill("#f-songstop","1:23"); pg.fill("#f-songnotes","Skip verse 2")
    pg.check("input[name=agree_commitment]"); pg.check("input[name=agree_terms]")
    pg.wait_for_selector(".slot input:not([disabled])"); pg.locator(".slot input:not([disabled])").nth(2).check(force=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
    pg.goto(B+"/little-shop-registration-test"); print("banner:", pg.locator("text=TEST VERSION").count())
    fill(pg); pg.click("#regBtn"); pg.wait_for_selector("text=You’re registered", timeout=15000)
    o=json.load(urllib.request.urlopen(B+"/__outbox"))
    G=o["GOOGLE"]; print("uploads:"); [print("  ",u["name"],"->",u["parents"],u["bytes"],"bytes") for u in G["uploads"]]
    sheets=G["sheets"]; print("sheets written:", list(sheets.keys()))
    row=list(sheets.values())[0][-1]; print("row:", json.dumps(row)[:900])
    print("subjects:", [m["subject"] for m in o["OUTBOX"]])
    fam=[m for m in o["OUTBOX"] if m["to"]==["lena@example.com"]][0]; link=re.search(r'href="([^"]+change=[^"]+)"',fam["html"]).group(1); print("change link:", link)
    pg2=b.new_page(); pg2.goto(link.replace("&amp;","&")); pg2.wait_for_selector(".slot input:not([disabled])"); pg2.locator(".slot input:not([disabled])").nth(10).check(force=True)
    pg2.locator("button").filter(has_text=re.compile("save|change", re.I)).first.click(); pg2.wait_for_timeout(1500)
    o=json.load(urllib.request.urlopen(B+"/__outbox")); row=list(o["GOOGLE"]["sheets"].values())[0][-1]; print("time after change:", row[1])
    print("page errors:", errs)
