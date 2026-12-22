#!/usr/bin/env python3
"""Vinyl Vault – automatisk test i ekte nettleser (Playwright + Chromium).

Kjør:  python3 tests/run.py        (eller npm test)
Krever: pip install playwright && python -m playwright install chromium

Appen kopieres til en midlertidig mappe og serveres derfra. GitHub, MusicBrainz,
Wikidata, Cover Art Archive og Google Fonts er erstattet med falske svar i minnet,
så testen virker uten nett og endrer aldri collection.json eller repoet.
Avslutter med kode 1 hvis noe feiler.
"""
import base64, hashlib, json, os, re, shutil, socket, subprocess, sys, tempfile, time
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://api.github.com/repos/kilemann/Vinyl-Vault.io"
CODE = "5099902987729"                                 # strekkode brukt i testen
RG_NEW = "aaaaaaaa-1111-2222-3333-444444444444"         # plate som ikke finnes i samlingen
failed, passed = [], 0

def check(ok, name, info=""):
    global passed
    if ok: passed += 1; print("  ✓", name)
    else: failed.append(name); print("  ✗", name, ("– " + str(info)) if info != "" else "")

# ---------- testdata og server ----------
work = tempfile.mkdtemp(prefix="vinylvault-test-")
for f in ["index.html", "sw.js", "collection.json", "manifest.webmanifest"]: shutil.copy(os.path.join(ROOT, f), work)
shutil.copytree(os.path.join(ROOT, "icons"), os.path.join(work, "icons"))
os.makedirs(os.path.join(work, "covers"))
if os.path.exists(os.path.join(ROOT, "covers", "index.json")): shutil.copy(os.path.join(ROOT, "covers", "index.json"), os.path.join(work, "covers"))
os.makedirs(os.path.join(work, "vendor"))
with open(os.path.join(work, "vendor", "chart.umd.js"), "w") as fh:   # liten Chart-erstatning: teller diagrammer
    fh.write("window.Chart=function(el,cfg){if(window.__live&&window.__live.has(el))throw new Error('Canvas is already in use');(window.__live=window.__live||new Set).add(el);(window.__cfg=window.__cfg||[]).push(cfg);this.destroy=function(){window.__live.delete(el)}};Chart.defaults={font:{}};")
with open(os.path.join(ROOT, "collection.json"), encoding="utf8") as fh: COLLECTION = fh.read()
sock = socket.socket(); sock.bind(("127.0.0.1", 0)); PORT = sock.getsockname()[1]; sock.close()
srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "-d", work, "--bind", "127.0.0.1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
URL = f"http://127.0.0.1:{PORT}/index.html"
time.sleep(1)

# ---------- falsk GitHub ----------
def new_gh(): return {"content": COLLECTION, "sha": "s0", "puts": 0, "files": {}, "big": False}
def gh_for(GH):   # hvert nettleservindu får sin egen falske GitHub
  def gh(route, req):
      u = req.url.split("?")[0]
      if u == API: return route.fulfill(status=200, content_type="application/json", body='{"permissions":{"push":true}}')
      if req.method == "PUT" and "/contents/mycovers/" in u:
          GH["files"][u] = 1; return route.fulfill(status=201, content_type="application/json", body='{"content":{"sha":"x"}}')
      if req.method == "GET":
          acc = req.headers.get("accept", "")
          if GH["big"]:
              if "raw" in acc: return route.fulfill(status=200, content_type="text/plain", body=GH["content"])
              return route.fulfill(status=200, content_type="application/json", body=json.dumps({"sha": GH["sha"], "content": "", "encoding": "none"}))
          return route.fulfill(status=200, content_type="application/json", body=json.dumps({"sha": GH["sha"], "content": base64.b64encode(GH["content"].encode()).decode()}))
      b = json.loads(req.post_data or "{}")
      if b.get("sha") != GH["sha"]: return route.fulfill(status=409, content_type="application/json", body='{"message":"sha"}')
      GH["content"] = base64.b64decode(b["content"]).decode(); GH["sha"] = hashlib.sha1(GH["content"].encode()).hexdigest(); GH["puts"] += 1
      return route.fulfill(status=201, content_type="application/json", body=json.dumps({"content": {"sha": GH["sha"]}}))
  return gh

# ---------- falsk MusicBrainz ----------
def mbh(route, req):
    u = urlparse(req.url); q = parse_qs(u.query); J = lambda d: route.fulfill(status=200, content_type="application/json", body=json.dumps(d))
    path = u.path.replace("/ws/2", "")
    if path == "/release" and "query" in q:
        if q["query"][0] == "barcode:" + CODE:
            return J({"releases": [{"id": "cccccccc-1111-2222-3333-444444444444", "title": "Testplate", "date": "1985-05-13", "country": "GB",
                "release-group": {"id": RG_NEW, "title": "Testplate", "primary-type": "Album"},
                "artist-credit": [{"name": "Testband", "artist": {"id": "bbbbbbbb-1111-2222-3333-444444444444", "name": "Testband"}}],
                "media": [{"format": "12\" Vinyl"}], "label-info": [{"catalog-number": "TB 1", "label": {"name": "Testlabel"}}]}]})
        return J({"releases": []})
    if path == "/release" and "release-group" in q:
        return J({"release-count": 1, "releases": [{"id": "rel-1", "date": "1985", "media": [{"format": "12\" Vinyl", "track-count": 3, "tracks": [
            {"number": "A1", "title": "Første", "length": 200000}, {"number": "A2", "title": "Andre", "length": 150000}, {"number": "B1", "title": "Tredje", "length": 240000}]}]}]})
    if path == "/release/cccccccc-1111-2222-3333-444444444444":
        return J({"media": [{"format": "12\" Vinyl", "tracks": [{"number": "A1", "title": "Første", "length": 200000}, {"number": "A2", "title": "Andre", "length": 150000}, {"number": "B1", "title": "Tredje", "length": 240000}]}]})
    if path.startswith("/release-group/"):
        return J({"id": RG_NEW, "title": "Testplate", "first-release-date": "1985-05-13", "secondary-types": [], "relations": []})
    if path.startswith("/artist/"): return J({"genres": [{"name": "rock", "count": 3}], "relations": []})
    return J({})

errs, csp = [], []
def page(b, vp, edit=True, extra=None, GH=None):
    GH = GH if GH is not None else new_gh()
    ctx = b.new_context(viewport=vp, permissions=["camera"])
    ctx.gh = GH
    ctx.route(API + "**", gh_for(GH)); ctx.route("https://musicbrainz.org/**", mbh)
    for d in ["https://www.wikidata.org/**", "https://coverartarchive.org/**", "https://fonts.googleapis.com/**", "https://fonts.gstatic.com/**", "https://cdnjs.cloudflare.com/**"]:
        ctx.route(d, lambda r: r.abort())
    if extra: ctx.add_init_script(extra)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.on("console", lambda m: csp.append(m.text[:200]) if "Content Security Policy" in m.text else None)
    pg.goto(URL); pg.wait_for_timeout(500)
    if edit: pg.evaluate("localStorage.setItem('vinylVault.token','test')"); pg.reload()
    wait_js(pg, "typeof loadState!=='undefined' && loadState==='ok'", 10000)
    return ctx, pg

def wait_js(pg, expr, timeout=10000):
    """venter til uttrykket er sant (Playwrights egen venting bruker eval, som innholdspolicyen stopper)"""
    end = time.time() + timeout / 1000
    while time.time() < end:
        if pg.evaluate(expr): return
        pg.wait_for_timeout(100)
    raise AssertionError("tidsavbrudd: " + expr)

def go(pg, h, wait=350): pg.goto(URL + h); pg.wait_for_timeout(wait)
def toast(pg): return pg.evaluate("document.querySelector('.toast span')?.textContent||''")

STUB_BC = "window.BarcodeDetector=class{static async getSupportedFormats(){return['ean_13','upc_a']}async detect(){return window.__bc?[{rawValue:window.__bc}]:[]}};"

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])

    print("\nVersjon")
    GH = new_gh()
    ctx, pg = page(b, {"width": 1366, "height": 900}, GH=GH)
    v = pg.evaluate("APP_VERSION")
    with open(os.path.join(ROOT, "package.json"), encoding="utf8") as fh: pv = json.load(fh)["version"]
    html = open(os.path.join(ROOT, "index.html"), encoding="utf8").read()
    check(v == pv, "APP_VERSION er lik package.json", f"{v} / {pv}")
    check(f"/* Vinyl Vault v{v}" in html and f"   Vinyl Vault v{v}\n" in html and f"<b>v{v}</b>" in html, "versjonen står i toppkommentar, skriptkommentar og versjonslista")
    check(f"## {v}" in open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf8").read(), "CHANGELOG har en oppføring for versjonen")

    print("\nAlle sider, mobil og PC, alle skinn")
    for vp, tag in [({"width": 390, "height": 844}, "mobil"), ({"width": 1366, "height": 900}, "PC")]:
        c2, p2 = page(b, vp)
        ids = p2.evaluate("({ar:db.artists[0].id, al:db.albums.find(a=>a.owned&&a.artistId).id, fo:(db.folders[0]||{}).id||''})")
        routes = ["#/", "#/artister", "#/artist/" + ids["ar"], "#/album/" + ids["al"], "#/samling", "#/mangler", "#/onsker", "#/favoritter", "#/mer", "#/data", "#/skann", "#/info", "#/hylla", "#/sjangre", "#/finnesikke", "#/album/%E0%A4%A"]
        if ids["fo"]: routes.append("#/mappe/" + ids["fo"])
        wide = []
        for sk in ["dark", "vinyl", "light", "neon", "rainbow"]:
            go(p2, "#/mer"); p2.click(f"button[data-skin={sk}]")
            for r in routes:
                go(p2, r, 200)
                w = p2.evaluate("[document.documentElement.scrollWidth, innerWidth]")
                if w[0] > w[1] + 1: wide.append((sk, r))
        check(not wide, f"{tag}: ingen side er bredere enn skjermen", wide[:4])
        check(p2.evaluate("localStorage.getItem('vinylVault.skin')") == "rainbow", f"{tag}: skinnvalget huskes")
        c2.close()

    print("\nOversikt og diagrammer")
    go(pg, "#/mer"); pg.click("button[data-skin=dark]")
    pg.evaluate("window.__cfg=[]"); go(pg, "#/", 900)
    n = pg.evaluate("(window.__cfg||[]).length"); check(n >= 3, "diagrammene tegnes", n)
    pg.evaluate("window.__cfg=[]; refresh(); refresh()"); pg.wait_for_timeout(600)
    check(not any("Canvas is already in use" in e for e in errs), "to tegninger rett etter hverandre kolliderer ikke")

    print("\nLegg til, dobbel plate, slett og angre")
    go(pg, "#/artister")
    al = pg.evaluate("(()=>{const a=db.albums.find(a=>a.artistId&&a.owned);return {id:a.id,title:a.title,artistId:a.artistId}})()")
    n0 = pg.evaluate("db.albums.length")
    pg.evaluate(f"albumForm(null, {json.dumps(al['artistId'])})"); pg.wait_for_selector("#alf")
    pg.fill("#fTitle", "  " + al["title"].upper() + " "); pg.click("button[form=alf]"); pg.wait_for_timeout(300)
    check(pg.locator("#fWarn.on").count() == 1 and "fra før" in pg.inner_text("#fWarn"), "advarer når samme plate legges inn igjen (store/små bokstaver og mellomrom)")
    check(pg.evaluate("db.albums.length") == n0, "ingenting er lagret etter første trykk")
    pg.fill("#fTitle", "Helt ny testplate"); pg.wait_for_timeout(100)
    check(pg.inner_text("button[form=alf]") != "Lagre likevel", "advarselen forsvinner når tittelen endres")
    pg.click("button[form=alf]"); pg.wait_for_timeout(400)
    nid = pg.evaluate("(db.albums.find(a=>a.title==='Helt ny testplate')||{}).id")
    check(bool(nid) and pg.evaluate("db.albums.length") == n0 + 1, "ny plate med annen tittel lagres uten advarsel")
    pg.evaluate(f"albumForm(null, {json.dumps(al['artistId'])})"); pg.wait_for_selector("#alf")
    pg.fill("#fTitle", al["title"]); pg.click("button[form=alf]"); pg.wait_for_timeout(200); pg.click("button[form=alf]"); pg.wait_for_timeout(400)
    check(pg.evaluate("db.albums.length") == n0 + 2, "«Lagre likevel» legger inn duplikatet når du vil det")
    pg.evaluate(f"db.albums=db.albums.filter(a=>!(a.title==={json.dumps(al['title'])}&&a.id!=={json.dumps(al['id'])}))")
    go(pg, "#/album/" + nid); pg.evaluate("document.querySelector('#view [data-act=delAlbum]').click()"); pg.wait_for_selector("#cOk"); pg.click("#cOk"); pg.wait_for_timeout(400)
    check(not pg.evaluate(f"!!album('{nid}')"), "sletting fjerner platen")
    pg.click(".toast button"); pg.wait_for_timeout(300)
    check(pg.evaluate(f"!!album('{nid}')"), "angre henter den tilbake")
    pg.evaluate(f"db.albums=db.albums.filter(a=>a.id!=='{nid}'); save()")

    print("\nHar jeg denne? – strekkode")
    go(pg, "#/skann", 400)
    pg.fill("#scanCode", "123"); pg.click("#scanForm button"); pg.wait_for_timeout(200)
    check("8–14 siffer" in pg.inner_text("#scanRes"), "for kort strekkode gir melding")
    pg.fill("#scanCode", "0000000000000"); pg.click("#scanForm button"); pg.wait_for_selector("#scanRes .panel", timeout=8000)
    check("Fant ingen plate" in pg.inner_text("#scanRes"), "ukjent strekkode gir «fant ingen»")
    pg.fill("#scanCode", CODE); pg.click("#scanForm button"); pg.wait_for_selector(".scancard", timeout=8000)
    txt = pg.inner_text("#scanRes")
    check("Ikke i samlingen" in txt and "Testplate" in txt and "Testlabel" in txt, "ny plate vises med utgave-info", txt[:120])
    n0 = pg.evaluate("db.albums.length"); a0 = pg.evaluate("db.artists.length")
    pg.click("[data-sc=own]"); wait_js(pg, "location.hash.startsWith('#/album/')", 15000); pg.wait_for_timeout(300)
    new = pg.evaluate("db.albums.find(a=>a.barcode==='%s')" % CODE)
    check(new and new["owned"] and new["rgid"] == RG_NEW and new["year"] == 1985 and new["purchaseDate"], "platen er lagt til som eid med år, kjøpsdato og strekkode")
    check(new and new["tracks"] == ["Første", "Andre", "Tredje"] and new["trackSide"] == ["A", "A", "B"] and new["genre"] == "Rock", "trackliste, sider og sjanger hentes", new and [new["tracks"], new["trackSide"], new["genre"]])
    check(pg.evaluate("db.artists.length") == a0 + 1 and pg.evaluate("db.artists.some(a=>a.name==='Testband'&&a.mbid)"), "ukjent artist opprettes med MusicBrainz-kobling")
    go(pg, "#/skann", 300); pg.fill("#scanCode", CODE); pg.click("#scanForm button"); pg.wait_for_selector(".scancard", timeout=8000)
    check("Du eier denne" in pg.inner_text("#scanRes"), "samme strekkode igjen: «Du eier denne»")
    pg.evaluate("(()=>{const a=db.albums.find(a=>a.barcode==='%s');a.owned=false;a.wishlist=true;a.barcode='';a.purchaseDate=''})()" % CODE)
    go(pg, "#/skann", 300); pg.fill("#scanCode", CODE); pg.click("#scanForm button"); pg.wait_for_selector(".scancard", timeout=8000)
    check("På ønskelisten" in pg.inner_text("#scanRes"), "plate på ønskelisten kjennes igjen via MusicBrainz-gruppen")
    pg.click("[data-sc=bought]"); pg.wait_for_timeout(400)
    a = pg.evaluate("db.albums.find(a=>a.rgid==='%s')" % RG_NEW)
    check(a["owned"] and not a["wishlist"] and a["barcode"] == CODE and a["purchaseDate"], "«Merk som kjøpt» flytter den fra ønskelisten til samlingen")
    pg.evaluate("db.albums=db.albums.filter(a=>a.rgid!=='%s'); db.artists=db.artists.filter(a=>a.name!=='Testband'); save()" % RG_NEW)
    c3, p3 = page(b, {"width": 390, "height": 844}, extra=STUB_BC)
    go(p3, "#/skann", 300)
    check(p3.locator("#scanStart").count() == 1, "kameraknapp vises når nettleseren kan lese strekkoder")
    p3.click("#scanStart"); p3.wait_for_timeout(800)
    check(p3.evaluate("!!document.querySelector('#scanVid').srcObject"), "kameraet starter")
    p3.evaluate("window.__bc='%s'" % CODE); p3.wait_for_selector(".scancard", timeout=8000)
    check(p3.input_value("#scanCode") == CODE and p3.evaluate("!document.querySelector('#scanBox').classList.contains('on')"), "skannet kode slås opp, og kameraet stopper")
    p3.click("#scanStart"); p3.wait_for_timeout(500); go(p3, "#/", 300)
    check(p3.evaluate("stopCam===null"), "kameraet slås av når du forlater siden")
    check(c3.gh["puts"] == 0, "å åpne appen og skanne lagrer ingenting av seg selv", c3.gh["puts"])
    c3.close()
    c4, p4 = page(b, {"width": 390, "height": 844}, edit=False)
    go(p4, "#/skann", 300); p4.fill("#scanCode", CODE); p4.click("#scanForm button"); p4.wait_for_selector(".scancard", timeout=8000)
    check(not p4.is_visible("[data-sc=own]") and "Lås opp" in p4.inner_text("#scanRes"), "uten nøkkel: kan sjekke, men ikke legge til")
    check(p4.locator("#scanStart").count() == 0 and "Skriv inn" in p4.inner_text("#view"), "uten kamerastøtte: bare tallfelt, med forklaring")
    c4.close()

    print("\nMangler info")
    go(pg, "#/info", 400)
    js = pg.evaluate("INFO_CHECKS.map(c=>[c.k, db.albums.filter(a=>a.owned&&c.f(a)).length]).filter(x=>x[1])")
    shown = pg.evaluate("[...document.querySelectorAll('details[data-k]')].map(d=>[d.dataset.k, +d.querySelector('.nbadge').textContent, d.querySelectorAll('.row').length])")
    check([[k, n] for k, n, _ in shown] == js and all(n == rows for _, n, rows in shown), "hver seksjon viser riktig antall plater", (js, shown))
    done = pg.evaluate("db.albums.filter(a=>a.owned&&!infoGaps(a).length).length")
    check(f"{done} av {pg.evaluate('db.albums.filter(a=>a.owned).length')} plater du eier" in pg.inner_text("#view"), "oppsummering stemmer (bare eide plater)")
    ids = pg.evaluate("[...document.querySelectorAll('details[data-k] .row')].map(r=>r.getAttribute('href').split('/').pop())")
    check(ids and pg.evaluate("ids=>ids.every(id=>album(id).owned)", ids), "bare plater du eier er med i listene")
    if shown:
        pg.click(f"details[data-k={shown[0][0]}] summary"); h0 = pg.evaluate("location.hash")
        pg.locator(f"details[data-k={shown[0][0]}] .rowbtn").first.click(); pg.wait_for_timeout(300)
        check(pg.locator("#alf").count() == 1 and pg.evaluate("location.hash") == h0, "✏️ åpner skjemaet uten å forlate siden")
        pg.keyboard.press("Escape"); pg.wait_for_timeout(200); pg.evaluate("refresh()"); pg.wait_for_timeout(200)
        check(pg.evaluate(f"document.querySelector('details[data-k={shown[0][0]}]').open"), "åpne seksjoner holdes åpne etter oppdatering")
    check(pg.evaluate("infoGaps(blankAlbum({title:'X',artistId:'a',owned:false,wishlist:true})).length") == 0, "ønskeliste og manglende plater teller ikke")
    t = pg.evaluate("(()=>{const a=blankAlbum({title:'X',artistId:'a',owned:true,tracks:['a','b'],trackLen:[100,null],trackSide:['A','']});return infoGaps(a).map(c=>c.k)})()")
    check("mb" not in t and set(t) >= {"cover", "year", "genre", "lenp", "sidep", "price", "date", "cond"} and "tracks" not in t and "len" not in t, "reglene for hva som mangler", t)

    print("\nImport og stor fil")
    r = pg.evaluate("(()=>{const i={};const d=validate({artists:[{id:'a',name:'A'}],folders:[],albums:[{id:'1',artistId:'a',title:'T',barcode:'5099902987729'},{id:'1',artistId:'a',title:'U',barcode:'x'},{id:'2',artistId:'zz',title:'V'}]},i);return [i.dupes,i.dropped,d.albums.length,d.albums[0].barcode,d.albums[1].barcode]})()")
    check(r == [1, 1, 2, CODE, ""], "validering: dobbel id rettes, ukjent artist hoppes over, strekkode sjekkes", r)
    GH["big"] = False
    print("\nLagring til GitHub")
    p0 = GH["puts"]; pg.evaluate("db.albums[0].notes='test '+Date.now(); save(); void pushNow()"); wait_js(pg, "!sync.dirty", 8000)
    check(GH["puts"] == p0 + 1 and pg.evaluate("sync.sha") == GH["sha"], "endring lagres til (falsk) GitHub")
    GH["big"] = True; pg.reload(); wait_js(pg, "loadState==='ok'", 10000); pg.wait_for_timeout(300)
    check(pg.evaluate("sync.sha") == GH["sha"] and pg.locator("#modal").count() == 0, "samling over 1 MB hentes som råtekst")
    GH["big"] = False
    # appen ble lukket mens den lagret: GitHub fikk endringen, men svaret kom aldri fram
    GH["content"] = pg.evaluate("fileText(db)"); GH["sha"] = "etter-lukking"
    pg.evaluate("localStorage.setItem('vinylVault.sync', JSON.stringify({sha:'s-gammel', dirty:true}))")
    pg.reload(); wait_js(pg, "loadState==='ok'", 10000); pg.wait_for_timeout(500)
    check(pg.locator("#modal").count() == 0 and pg.evaluate("sync.sha") == "etter-lukking" and not pg.evaluate("sync.dirty"), "ingen falsk «Ulagrede endringer» når lagringen rakk å bli ferdig")

    print("\nTo enheter")
    def other(fn, sha):   # «den andre enheten» lagrer til GitHub
        d = json.loads(GH["content"]); fn(d); GH["content"] = json.dumps(d); GH["sha"] = sha
    h2 = lambda: pg.evaluate("document.querySelector('#modal h2')?.textContent||''")
    ids = pg.evaluate("db.albums.filter(a=>a.artistId).slice(0,6).map(a=>a.id)")
    al_of = lambda d, i: next(x for x in d["albums"] if x["id"] == i)
    # ulike plater, og ulike felt på samme plate
    pg.evaluate("ids=>{album(ids[0]).notes='HER'; album(ids[1]).genre='HerSjanger'; db.albums=db.albums.filter(a=>a.id!==ids[4]); save()}", ids)
    def f1(d):
        al_of(d, ids[1])["notes"] = "DER"; al_of(d, ids[2])["notes"] = "DER2"
        d["albums"] = [x for x in d["albums"] if x["id"] != ids[3]]
        d["albums"].append({**al_of(d, ids[2]), "id": "ny-der", "title": "Ny der", "rgid": ""})
    other(f1, "der-1")
    pg.evaluate("void pushNow()"); wait_js(pg, "!sync.dirty && !pushing", 8000)
    res = json.loads(GH["content"]); have = {x["id"] for x in res["albums"]}
    check(h2() == "", "endringer på ulike felt slås sammen uten spørsmål")
    check(al_of(res, ids[0])["notes"] == "HER" and al_of(res, ids[1])["genre"] == "HerSjanger" and al_of(res, ids[1])["notes"] == "DER" and al_of(res, ids[2])["notes"] == "DER2", "begge enheters endringer er lagret")
    check("ny-der" in have and ids[3] not in have and ids[4] not in have, "ny plate kommer med, og slettede plater forblir slettet")
    # samme felt endret begge steder
    for pick, want in [("mine", "HER3"), ("theirs", "DER3")]:
        pg.evaluate("i=>{album(i).notes='HER3'; album(i).genre='G'+Date.now(); save()}", ids[0])
        other(lambda d: al_of(d, ids[0]).update(notes="DER3"), "der-" + pick)
        pg.evaluate("void pushNow()"); wait_js(pg, "!!document.querySelector('.clash')", 8000)
        pg.keyboard.press("Escape"); pg.mouse.click(3, 3); pg.wait_for_timeout(200)
        check(pg.locator(".clash").count() == 1 and "HER3" in pg.inner_text(".clash") and "DER3" in pg.inner_text(".clash"), f"samme felt endret begge steder: spør, og kan ikke lukkes uten valg ({pick})")
        pg.click(f"[data-pick={pick}]"); wait_js(pg, "!sync.dirty && !pushing", 8000)
        x = al_of(json.loads(GH["content"]), ids[0]); check(x["notes"] == want and x["genre"].startswith("G"), f"valget gjelder bare feltet det er spurt om ({pick})", x["notes"])
        pg.evaluate("i=>{album(i).notes='nullstilt'; save(); void pushNow()}", ids[0]); wait_js(pg, "!sync.dirty && !pushing", 8000)
    # slettet her, endret der -> beholdes, sammen med artisten
    r = pg.evaluate("""()=>{const A={artists:[{id:'a',name:'A'}],folders:[],albums:[blankAlbum({id:'1',artistId:'a',title:'T',added:'x'})]}, c=x=>JSON.parse(JSON.stringify(x));
      const mine=c(A), th=c(A); mine.artists=[]; mine.albums=[]; th.albums[0].notes='n'; const m=merge3(A,mine,th);
      const m2=c(A), t2=c(A); m2.artists.push({id:'b1',name:'Ny'}); m2.albums.push(blankAlbum({id:'2',artistId:'b1',title:'P'})); t2.artists.push({id:'b2',name:'ny'}); t2.albums.push(blankAlbum({id:'3',artistId:'b2',title:'p',notes:'x'})); const n=merge3(A,m2,t2);
      return [m.db.albums.length,m.db.artists.length,n.db.artists.length,n.db.albums.length]}""")
    check(r == [1, 1, 2, 2], "slettet her og endret der beholdes; samme nye artist og plate på begge enheter blir én", r)
    # ulagrede endringer ved oppstart
    pg.evaluate("i=>{album(i).notes='før omstart'; writeCache(); localStorage.setItem('vinylVault.sync', JSON.stringify({sha:sync.sha, dirty:true}))}", ids[0])
    other(lambda d: al_of(d, ids[2]).update(notes="mens lukket"), "der-9")
    pg.reload(); wait_js(pg, "typeof loadState!=='undefined' && loadState==='ok' && sync.sha==='der-9'", 10000); pg.wait_for_timeout(300)
    check(h2() == "" and pg.evaluate("ids=>[album(ids[0]).notes,album(ids[2]).notes]", ids) == ["før omstart", "mens lukket"], "ulagrede endringer slås sammen ved oppstart")
    pg.evaluate("void pushNow()"); wait_js(pg, "!sync.dirty && !pushing", 8000)

    # nøkkelen går ut med ulagrede endringer
    pg.evaluate("i=>{album(i).notes='før utløp'; save(); lockOut('utløpt')}", ids[0])
    other(lambda d: al_of(d, ids[2]).update(notes="etter utløp"), "der-10")
    pg.reload(); wait_js(pg, "typeof loadState!=='undefined' && loadState==='ok'", 10000); pg.wait_for_timeout(700)
    check(pg.evaluate("i=>album(i).notes", ids[0]) == "før utløp" and pg.evaluate("sync.dirty"), "utløpt nøkkel: ulagrede endringer blir liggende på enheten")
    pg.evaluate("token='test'; ls.set(TOKEN_KEY,'test'); void afterUnlock()"); wait_js(pg, "sync.sha==='der-10'", 8000); pg.evaluate("void pushNow()"); wait_js(pg, "!sync.dirty && !pushing", 8000)
    d = json.loads(GH["content"]); check([al_of(d, i)["notes"] for i in (ids[0], ids[2])] == ["før utløp", "etter utløp"], "ny nøkkel: endringene slås sammen og lagres")

    print("\nSkjema og tilbakeknapp")
    go(pg, "#/samling"); go(pg, "#/artister"); m = lambda: pg.locator("#modal").count(); hsh = lambda: pg.evaluate("location.hash")
    pg.evaluate("albumForm(null)"); pg.keyboard.press("Escape"); pg.wait_for_timeout(300)
    check(m() == 0 and hsh() == "#/artister", "urørt skjema lukkes uten spørsmål")
    for how in ["Escape", "utenfor", "Avbryt", "tilbake"]:
        pg.evaluate("albumForm(null)"); pg.wait_for_timeout(100); pg.fill("#fTitle", "Halvferdig")
        if how == "Escape": pg.keyboard.press("Escape")
        elif how == "utenfor": pg.mouse.click(5, 450)
        elif how == "Avbryt": pg.click("#modal .acts [data-close]")
        else: pg.go_back()
        pg.wait_for_timeout(300)
        ok = pg.locator(".discard").count() == 1; pg.click("[data-dis=no]")
        check(ok and pg.input_value("#fTitle") == "Halvferdig" and hsh() == "#/artister", f"utfylt skjema spør før det forkastes ({how})")
        if how == "tilbake": pg.go_back(); pg.wait_for_timeout(300)
        else: pg.keyboard.press("Escape")
        pg.click("[data-dis=yes]"); pg.wait_for_timeout(400)
        check(m() == 0 and hsh() == "#/artister", f"«Forkast» lukker skjemaet og blir på siden ({how})")
    pg.click("[data-info]"); pg.wait_for_timeout(200); pg.go_back(); pg.wait_for_timeout(300)
    check(m() == 0 and hsh() == "#/artister", "tilbake lukker et vindu uten å bytte side")
    pg.go_back(); pg.wait_for_timeout(400); check(hsh() == "#/samling", "neste tilbake går til forrige side", hsh())
    pg.evaluate("albumForm(null)"); pg.fill("#fTitle", "Historikktest"); pg.click("button[form=alf]"); pg.wait_for_timeout(500)
    check(m() == 0 and hsh().startswith("#/artist/"), "lagring går til artisten"); pg.go_back(); pg.wait_for_timeout(500)
    check(m() == 0 and hsh() == "#/samling", "tilbake etter lagring går til forrige side", hsh())
    pg.evaluate("db.albums=db.albums.filter(a=>a.title!=='Historikktest')")

    print("\nStrekkode og dobbel plate")
    r = pg.evaluate("""()=>{const a=(t,n)=>({title:t,artistText:n,folderId:'f'}); return [
      sameBarcode('075992738729','0075992738729'), sameBarcode('0075992738729','075992738729'), sameBarcode('5099902987729','099902987729'),
      sameAlbum(a('Alive','X'),'X','Alive (Live)',''), sameAlbum(a('Alive','X'),'X','Alive (Deluxe Edition)',''), sameAlbum(a('Help!','Beatles'),'The Beatles','Help',''),
      sameAlbum(a('Help','Beatles, The'),'The Beatles','Help',''), sameAlbum(a('T','Simon & Garfunkel'),'Simon and Garfunkel','T',''), sameAlbum(a('!!!','A'),'A','???','')]}""")
    check(r == [True, True, False, False, True, True, True, True, False], "regler for lik strekkode, artist og tittel", r)
    q = []; pg.on("request", lambda x: q.append(x.url) if "barcode" in x.url else None)
    go(pg, "#/skann"); pg.fill("#scanCode", "075992738729"); pg.click("#scanForm button"); wait_js(pg, "!!document.querySelector('#scanRes .panel')", 8000)
    check(len(q) == 1 and "0075992738729" in q[0] and "OR" in q[0], "søker på strekkoden både med og uten 0 foran", q)

    print("\nSkann hylla og utgave")
    pg.evaluate("""()=>{db.artists.push({id:'tb',name:'The Testband',notes:'',mbid:''}); db.albums.push(blankAlbum({id:'t1',artistId:'tb',title:'Testplate',owned:true,price:1,tracks:['FØRSTE','Andre','Tredje'],trackLen:[111,null,null]})); save()}""")
    go(pg, "#/hylla")
    n1 = pg.evaluate("shelfDone()"); pg.fill("#scanCode", CODE); pg.click("#scanForm button"); wait_js(pg, "(shelf[0]&&shelf[0].note||'').includes('fylt ut')", 9000)
    a = pg.evaluate("album('t1')")
    check(a["barcode"] == CODE and "Testlabel" in a["edition"] and "TB 1" in a["edition"] and a["relid"], "strekkode og utgave lagres på riktig eid plate (The Testband = Testband)")
    check(a["tracks"][0] == "FØRSTE" and a["trackLen"] == [111, 150, 240] and a["trackSide"] == ["A", "A", "B"], "hull i spilletid og sider fylles, egne titler og tider beholdes", a)
    check(f"{n1 + 1} av" in pg.inner_text("#shelfN"), "telleren oppdateres")
    pg.click("[data-sh=undo]"); a = pg.evaluate("album('t1')")
    check(a["barcode"] == "" and a["edition"] == "" and a["trackLen"] == [111, None, None], "angre tar bort strekkode, utgave og utfylte spor")
    pg.select_option("[data-link]", "t1"); wait_js(pg, "album('t1').barcode!==''", 4000); check(True, "platen kan velges for hånd")
    pg.evaluate("shelf.length=0; album('t1').barcode='12345670'"); go(pg, "#/samling"); go(pg, "#/hylla")
    pg.fill("#scanCode", CODE); pg.click("#scanForm button"); wait_js(pg, "shelf[0].st==='had'", 8000); check("annen strekkode" in pg.inner_text("#shelfList") and pg.evaluate("album('t1').barcode") == "12345670", "annen utgave av en plate du eier overskriver ikke strekkoden")
    pg.evaluate("shelf.length=0; album('t1').barcode=''; album('t1').owned=false; album('t1').wishlist=true"); pg.evaluate("drawShelf()")
    pg.fill("#scanCode", CODE); pg.click("#scanForm button"); wait_js(pg, "shelf[0].st==='ask'", 8000); pg.click("[data-sh=own]"); a = pg.evaluate("album('t1')")
    check(a["owned"] and not a["wishlist"] and a["purchaseDate"], "plate på ønskelisten kan merkes som eid")
    pg.evaluate("shelf.length=0; db.albums=db.albums.filter(a=>a.id!=='t1'); db.artists=db.artists.filter(a=>a.id!=='tb'); save(); drawShelf()")
    pg.fill("#scanCode", CODE); pg.click("#scanForm button"); wait_js(pg, "shelf[0].st==='ask'", 8000); pg.click("[data-sh=new]"); wait_js(pg, "location.hash==='#/skann'&&!!document.querySelector('#scanRes .scancard')", 9000)
    check("Testplate" in pg.inner_text("#scanRes"), "ukjent plate går videre til «Har jeg denne?»")
    c5, p5 = page(b, {"width": 390, "height": 844}, extra=STUB_BC); go(p5, "#/hylla"); p5.click("#scanStart"); p5.wait_for_timeout(600)
    for c in ["12345670", "96385074"]: p5.evaluate(f"window.__bc='{c}'"); p5.wait_for_timeout(700)
    p5.evaluate("bgRefresh()"); p5.wait_for_timeout(300)
    check(p5.evaluate("shelf.length") == 2 and p5.evaluate("!!stopCam"), "kameraet står på og leser flere plater etter hverandre")
    p5.click("#scanStart"); p5.wait_for_timeout(200); check(p5.evaluate("stopCam===null") and "Start" in p5.inner_text("#scanStart"), "kameraet stoppes med knappen")
    p5.evaluate("window.__bc=''"); p5.click("#scanStart"); p5.wait_for_timeout(500); check(p5.evaluate("!!stopCam"), "og kan startes igjen"); c5.close()
    pg.evaluate("albumForm(db.albums[0].id)"); pg.fill("#fEdition", "LP · UK · 1973 · Harvest"); pg.fill("#fBarcode", "12"); pg.click("button[form=alf]"); pg.wait_for_timeout(200)
    check(pg.locator("#modal").count() == 1, "ugyldig strekkode stoppes i skjemaet"); pg.fill("#fBarcode", "5 099902-987729"); pg.click("button[form=alf]"); pg.wait_for_timeout(300)
    check(pg.evaluate("[db.albums[0].edition,db.albums[0].barcode]") == ["LP · UK · 1973 · Harvest", CODE], "utgave og strekkode kan skrives inn for hånd")
    go(pg, "#/album/" + pg.evaluate("db.albums[0].id")); check("Harvest" in pg.inner_text(".facts") and CODE in pg.inner_text(".facts"), "utgaven vises på albumsiden")
    pg.evaluate("Object.assign(db.albums[0],{edition:'',barcode:''}); save()")

    print("\nInnkjøp")
    r = pg.evaluate("""()=>{const old=db; db={artists:[],folders:[],albums:[['2023-05-01',100],['2025-12-31',50],['2025-01-01',null],['',9]].map(([d,k])=>blankAlbum({title:'x',owned:true,purchaseDate:d,price:k})).concat(blankAlbum({title:'y',owned:false,purchaseDate:'2025-02-02',price:7}))};
      const y=buyStats('ar').map(x=>[x.k,x.n,x.kr]), m=buyStats('mnd','2026-01-15'); db=old; return [y,m.length,m[0].k,m[11].k,m[10].n,m[10].kr]}""")
    check(r == [[["2023", 1, 100], ["2024", 0, 0], ["2025", 2, 50]], 12, "2025-02", "2026-01", 1, 50], "antall og kroner per år (med tomme år) og siste 12 måneder", r)
    pg.evaluate("window.__cfg=[]"); go(pg, "#/", 700); n = pg.evaluate("__cfg.length"); pg.evaluate("window.__cfg=[]"); pg.click("[data-buy=mnd]"); pg.wait_for_timeout(400)
    check(n == 6 and pg.evaluate("__cfg[1].data.labels.length") == 12, "bytte til måned tegner 12 søyler", n); pg.click("[data-buy=ar]")

    for wpx in (360, 390):
      pg.set_viewport_size({"width": wpx, "height": 844})
      for st in ["pending", "saving", "ok", "error", ""]:
          pg.evaluate(f"setSync('{st}')"); pg.wait_for_timeout(60)
          r = pg.evaluate("(()=>{const i=[...document.querySelectorAll('[data-info]')].find(x=>x.offsetWidth).getBoundingClientRect(), l=[...document.querySelector('#lockTop').children].map(x=>x.getBoundingClientRect()).filter(x=>x.width); return [Math.round(i.right), Math.round(Math.min(...l.map(x=>x.left)))]})()")
          check(r[0] + 4 <= r[1], f"(i)-knappen er ikke dekket på {wpx} px ({st or 'uten status'})", r)
    pg.set_viewport_size({"width": 1366, "height": 900})

    print("\nSjangre")
    pg.evaluate("ui.genres=null; db.albums[0].genre='Tst A'; db.albums[1].genre='Tst B'; db.albums[2].genre='Tst B'; save()"); go(pg, "#/sjangre")
    check(pg.is_disabled("#gBtn"), "knappen er av til noe er valgt")
    pg.check("[data-genre='Tst A']"); pg.check("[data-genre='Tst B']"); check("2 sjangre" in pg.inner_text("#gBtn") and pg.locator("details[open]").count() == 0, "avkryssing åpner ikke lista")
    pg.click("#gBtn"); check(pg.input_value("#gName") == "Tst B", "forslaget er den mest brukte"); pg.fill("#gName", "Tst C"); pg.click("button[form=gf]"); pg.wait_for_timeout(300)
    check(pg.evaluate("db.albums.slice(0,3).map(a=>a.genre).join()") == "Tst C,Tst C,Tst C" and pg.locator("#modal").count() == 0, "sjangrene slås sammen")
    pg.click(".toast button"); pg.wait_for_timeout(200); check(pg.evaluate("db.albums.slice(0,3).map(a=>a.genre).join()") == "Tst A,Tst B,Tst B", "angre gir de gamle sjangrene tilbake")

    print("\nInstallering og uten nett")
    mf = json.load(open(os.path.join(ROOT, "manifest.webmanifest"), encoding="utf8"))
    check({"192x192", "512x512"} <= {i["sizes"] for i in mf["icons"]} and all(os.path.exists(os.path.join(ROOT, i["src"])) for i in mf["icons"]) and mf["display"] == "standalone" and mf["id"] == "/Vinyl-Vault.io/", "manifest med navn, ikoner og egen id")
    c6 = b.new_context(viewport={"width": 390, "height": 844}); p6 = c6.new_page(); p6.on("pageerror", lambda e: errs.append("uten nett: " + str(e)[:200]))
    for d in ["https://**"]: c6.route(d, lambda r: r.abort())
    L = f"http://localhost:{PORT}/"
    p6.goto(L); wait_js(p6, "loadState==='ok'"); wait_js(p6, "!!navigator.serviceWorker.controller", 10000); p6.wait_for_timeout(1000)
    N = p6.evaluate("db.albums.length"); srv.terminate(); srv.wait(); c6.set_offline(True)
    p6.goto(L + "index.html#/samling"); p6.reload(); wait_js(p6, "loadState==='ok'"); p6.wait_for_timeout(500)
    check(p6.evaluate("db.albums.length") == N and p6.locator(".card").count() > 0, "appen åpner uten nett med hele samlingen")
    p6.goto(L + "#/"); p6.wait_for_timeout(900); check(p6.evaluate("typeof Chart!=='undefined' && charts.length") == 6, "diagrammene virker uten nett")
    p6.goto(L + "#/skann"); p6.wait_for_timeout(300); p6.fill("#scanCode", CODE); p6.click("#scanForm button"); wait_js(p6, "!!document.querySelector('#scanRes .panel')", 15000)
    check("Uten nett" in p6.inner_text("#scanRes"), "«Har jeg denne?» forklarer hva som virker uten nett"); c6.close()

    print("\nFeil i nettleseren")
    check(not errs, "ingen JavaScript-feil", errs[:3])
    check(not csp, "ingen brudd på innholdspolicyen (CSP)", csp[:3])
    b.close()

srv.terminate(); shutil.rmtree(work, ignore_errors=True)
print(f"\n{passed} ok, {len(failed)} feilet")
sys.exit(1 if failed else 0)
