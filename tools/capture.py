"""Chụp ảnh giao diện Shiba Auto cho landing page.

Chạy đúng frontend của dashboard (../VLCM-auto/shiba-auto-v2/res/www) trong trình duyệt,
thay API / WebSocket bằng dữ liệu mẫu bên dưới. Không mở game, không đọc tài khoản thật.

    python tools/capture.py            # cần: pip install playwright pillow, có sẵn Chrome
"""
import io, json, mimetypes, pathlib, sys, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
AUTO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "VLCM-auto"
WWW, OUT = AUTO / "shiba-auto-v2/res/www", ROOT / "shots"
HOST = "http://shiba.local"
feat = json.loads((AUTO / "shiba-auto/res/features.json").read_text("utf-8-sig"))

# ---- catalog (như AppCore.CatalogJson, bỏ mục Vip / Custom)
low = lambda k: k[0].lower() + k[1:]
def task(t):
    r = dict(id="", label="", group="", hint="", tabs=[], panelTab="", workTab="", exclusive=False, implemented=False,
             queue=True, background=False, todo="", demo=False, priority=False, help="", doingName="")
    r.update({low(k): v for k, v in t.items()})
    r["tabs"] = t.get("SettingsTabs") or []
    r["queueable"] = bool(r["exclusive"] and r["queue"] and r["implemented"])
    return r
def setting(s):
    r = dict(key="", label="", tab="", type="bool", hint="", suffix="", note="", hidden=False, oneLine=False, treeChild=False,
             half=False, width=0, height=0, plain=False, min=0, max=999999, section="", group="", inlineWith="", disabled=False,
             placeholder="", optionsFrom="", dependsOn="", dependsValue="1", dependsOn2="", dependsValue2="1")
    r.update({low(k): v for k, v in s.items()})
    r["def"] = str(s.get("Default", "") if s.get("Default") is not None else "")
    r["options"] = [(o.split("=", 1) if "=" in o else [o, o]) for o in s.get("Options") or []]
    return r
catalog = dict(tasks=[task(t) for t in feat["Tasks"] if not t.get("Vip")],
               settings=[setting(s) for s in feat["Settings"] if not s.get("Vip") and not s.get("Custom")],
               syncGroups=[], shibaGiftTools=True)

# ---- tài khoản mẫu: tên bịa
now = int(time.time())
#        tên           lv  đang làm         kênh map             quái   đồng     tp   túi  LT       hoa    nhóm      phút
DEMO = [("TiểuShiba",   92, "Phó bản 25",      3, "Doanh Trại",     18420, 8.4e6, 320, 96,  (300, 42), (5, 3), "N1(ĐT)", 754),
        ("KiếmVôDanh",  90, "Phó bản 15",      2, "Liên Trảm",       9310, 6.1e6, 210, 71,  (400, 55), (2, 5), "N1",     748),
        ("MộcUyểnNhi",  88, "Vận tiêu",        1, "Chung Nam Sơn",   7245, 4.7e6, 180, 64,  None,      (8, 2), "N1",     741),
        ("ThiênNhai",   91, "Săn BOSS",        4, "Tuyệt Tình Cốc", 12080, 9.9e6, 455, 118, (200, 18), (0, 5), "N2(ĐT)", 702),
        ("LãnhNguyệt",  85, "NV Ngày",         2, "Tương Dương",     5160, 3.2e6, 95,  52,  None,      (3, 4), "N2",     698),
        ("PhongVân",    87, "Treo máy",        5, "Cổ Mộ",          15890, 5.5e6, 140, 103, (300, 27), (1, 5), "N2",     690),
        ("TốTốNương",   86, "NV Tuần",         3, "Hoa Sơn",         8820, 4.0e6, 160, 88,  (500, 33), (6, 1), "N3(ĐT)", 655),
        ("HắcMãKỵSĩ",   89, "Treo máy",        1, "Ngư Thôn",       16730, 7.3e6, 275, 91,  (100, 9),  (4, 3), "N3",     641),
        ("TuyếtSơn",    84, "Treo máy",        2, "Tuyệt Tình Cốc", 11240, 3.8e6, 120, 77,  (200, 36), (2, 4), "",       633)]
def account(i, d):
    n, lv, do, ln, mp, mob, cu, tp, bag, lt, ro, grp, mins = d
    return dict(k=f"demo{i}", user=f"demo{i}", sv=1012, svLabel="S13", ch=ln, hidden=True, group="", name=f"[S13]{n}", grp=grp, grpId=0,
                state="Online", err="", hasPw=True, queue=True, proxy="Direct" if i % 3 == 0 else f"P{i % 3}", win=True, onSince=now - mins * 60,
                lic=dict(kind="ok", text="", err=""),
                char=dict(monsters=mob, copperGain=0, tpointGain=0, name=n, lv=lv, hp=1, mhp=1, scene=mp, sceneId=1, x=1, y=1, line=ln, doing=do,
                          net="open", copper=cu, tpoint=tp, owner="", bagUsed=bag, bagTotal=180, streakLv=lt[0] if lt else 0, streakMin=lt[1] if lt else 0,
                          vll="on", vllMin=4000 + 700 * i, rose=ro[0], roseFree=ro[1]))
accounts = [account(i, d) for i, d in enumerate(DEMO)]
state = dict(t="state", accounts=accounts, running=len(accounts), total=len(accounts), chromium="", gpuMode="", windowMode=False, realView=False, isMac=False,
             release=True, queuePaused="", license=dict(has=True, masked="SHIBA-••••-DEMO", kind="ok", tabs=100, daysLeft=30, expiryMs=1))

row = lambda id, st="Idle", en=True, rem=0, mx=0, wait="": dict(id=id, label="", enabled=en, state=st, waitUntil=wait, rem=rem, max=mx, hold="")
OFF = [row(i, en=False) for i in ("mainlineQuest", "sideQuest", "phoban40", "phoban60", "phoban70", "wedding", "socbau", "vantieuGuild", "doiNhanVat")]
# demo0: đang đi PB25, việc sau còn chờ. demo5: xong hết việc trong ngày nên Treo máy
BUSY = [row("dailyQuest", "Done", mx=20), row("phoban15", "Done", mx=2), row("phoban20", "Done", mx=2), row("phoban25", "Running", rem=1, mx=2),
        row("vantieu"), row("boss", "Waiting", wait="21:30"), row("weeklyQuest")] + OFF + [row("train")]
IDLE = [row("dailyQuest", "Done", mx=20), row("phoban15", "Done", mx=2)] + OFF + [row("train", "Running")]
VALUES = {k: "1" for k in ("phobanRun15", "phobanRun20", "phobanRun25", "growMeridian", "mailClaim", "tuiPhucAuto", "quayThong", "liantiAuto", "dichCanAuto")}
def detail(k):
    a = next(x for x in accounts if x["k"] == k)
    on = {t["id"]: t["id"] in ("train", "horseCatch") for t in catalog["tasks"]}
    return dict(account=a, values=VALUES, queueRows=IDLE if k == "demo5" else BUSY, queueOn=True, queuePaused="", tasksOn=on, viewing=False, pbLeft={}, cycle=dict(mode="", cur=0, next=0, index=0, total=0, boxes=[]))
SPOTS = dict(ok=True, active=0, list=[dict(name="Bãi 1", map="Hoa Sơn", xy="112,86"), dict(name="Bãi 2", map="Hoa Sơn", xy="74,131"), dict(name="Bãi 3", map="Cổ Mộ", xy="58,92")])

def handle(route):
    req = route.request; u = urlparse(req.url); p = u.path
    if not p.startswith("/api/"):
        f = WWW / ("index.html" if p == "/" else p.lstrip("/"))
        if not f.is_file(): return route.fulfill(status=404, body="")
        b = f.read_bytes()
        if p == "/": b = b.replace(b"{{TITLE}}", b"Shiba Auto")
        return route.fulfill(body=b, content_type=(mimetypes.guess_type(f.name)[0] or "text/plain").replace("text/plain", "application/javascript" if f.suffix == ".js" else "text/plain") + "; charset=utf-8")
    body = json.loads(req.post_data or "{}") if req.method == "POST" else {}
    r = dict(ok=True, list=[])
    if p == "/api/auth": r = dict(required=False, ok=True, release=True)
    elif p == "/api/features": r = catalog
    elif p == "/api/account": r = detail(parse_qs(u.query)["k"][0])
    elif p == "/api/update/pending": r = dict(available=False)
    elif p == "/api/tool" and body.get("op") == "spots": r = SPOTS
    route.fulfill(body=json.dumps(r), content_type="application/json")

FAKE_WS = """window.WebSocket = class { constructor(){ setTimeout(()=>{ this.onopen&&this.onopen(); this.onmessage&&this.onmessage({data: %s}); }, 60); } send(){} close(){} };
""" % json.dumps(json.dumps(state))

def shoot(browser, name, tab, before=None, acc="demo0", crop=".lcol"):
    """Hai ảnh mỗi màn: cả cửa sổ (máy tính) và riêng khung `crop` (điện thoại, chữ đủ to để đọc)."""
    for suffix, w, h, scale in (("", 1280, 860, 1.5), ("-m", 960, 1040, 2)):
        ctx = browser.new_context(viewport=dict(width=w, height=h), device_scale_factor=scale, locale="vi-VN", timezone_id="Asia/Ho_Chi_Minh")
        pg = ctx.new_page(); pg.on("pageerror", lambda e: print("  LỖI JS", name, e))
        pg.add_init_script(FAKE_WS); pg.route("**/*", handle)
        pg.goto(f"{HOST}/#acc={acc}&tab={tab}"); pg.wait_for_selector("#gridBody tr"); pg.wait_for_timeout(500)
        if before: before(pg); pg.wait_for_timeout(300)
        png = pg.locator(crop).first.screenshot() if suffix else pg.screenshot()
        im = Image.open(io.BytesIO(png)).convert("RGB")
        f = OUT / f"{name}{suffix}.webp"; im.save(f, quality=84, method=6)
        print(f.name, im.size, f.stat().st_size // 1024, "KB"); ctx.close()

pick = lambda id: lambda pg: pg.click(f'.trow[data-id="{id}"] .name .tt')
def manual(pg): pg.click('.ftab[data-m="m"]'); pick("liendau")(pg)

def og():
    """Ảnh 1200x630 hiện khi chia sẻ link (Zalo, Facebook)."""
    html = f"""<meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@600;800&display=swap" rel=stylesheet>
<style>*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;overflow:hidden;color:#fff;font-family:'Be Vietnam Pro',sans-serif;padding:44px 60px;
background:radial-gradient(70% 90% at 5% 0,rgba(255,122,41,.65),transparent 70%),radial-gradient(70% 90% at 100% 0,rgba(168,58,214,.6),transparent 70%),#1a1028}}
h1{{font-size:50px;font-weight:800;letter-spacing:-1px}}p{{font-size:25px;font-weight:600;color:#ffd9a8;margin:8px 0 30px}}
.t{{display:flex;gap:22px;align-items:center}}.t img{{width:104px}}.s{{width:1080px;border-radius:12px;display:block}}</style>
<div class=t><img src="{(ROOT / 'shiba-icon-512.png').as_uri()}"><div><h1>Shiba Auto · Auto VLCM</h1>
<p>Mộng Kiếm Hiệp, Mộng Chí Tôn, Chân Mệnh, Cửu Mệnh</p></div></div><img class=s src="{(OUT / 'hang-doi.webp').as_uri()}">"""
    tmp = OUT / "_og.html"; tmp.write_text(html, "utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="chrome"); pg = b.new_page(viewport=dict(width=1200, height=630))
        pg.goto(tmp.as_uri(), wait_until="networkidle"); pg.screenshot(path=OUT / "og.jpg", type="jpeg", quality=86); b.close()
    tmp.unlink(); print("og.jpg", (OUT / "og.jpg").stat().st_size // 1024, "KB")

SHOTS = [("hang-doi", "features", pick("pb25")), ("treo-may", "features", pick("train"), "demo5", ".dcol"), ("bat-tay", "features", manual),
         ("auto-pk", "Auto PK", None, "demo0", '.card:has(h4:text("Mục tiêu"))'), ("tien-ich", "Tiện ích")]
def run(args):
    with sync_playwright() as pw:      # mỗi luồng một trình duyệt riêng
        b = pw.chromium.launch(channel="chrome"); shoot(b, *args); b.close()

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(run, SHOTS))
    og()
