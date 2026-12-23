"""Sitenin tamamen statik HTML sürümünü üretir (GitHub Pages için docs/ klasörü).

Flask uygulaması yerelde çalıştırılıp her sayfa gerçek çıktısıyla dışa aktarılır;
bağlantılar göreli yollara çevrilir, arama sayfası tarayıcıda çalışan bir filtreye dönüşür.

    .\\.venv\\Scripts\\python.exe tools\\build_static_site.py

Çıktı: docs/  (GitHub Pages: Settings > Pages > Deploy from branch > main /docs)
"""
import html as html_mod
import json
import os
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import catalog, create_app, db  # noqa: E402
from config import SITE_NAME  # noqa: E402

OUT = ROOT / "docs"
PUBLIC_BASE = "https://muratelenza-cmd.github.io/ilanpazar"

app = create_app({"TESTING": True, "AUTO_SEED": False, "SERVER_NAME": None, "SECRET_KEY": "static-build"})

# ---------------------------------------------------------------------------
# Sayfa planı
# ---------------------------------------------------------------------------
jobs = []          # (client, url, out_rel)


def add(client, url, out):
    jobs.append((client, url, out))


def login(client, email, password):
    page = client.get("/giris").get_data(as_text=True)
    token = re.search(r'name="csrf-token" content="([^"]+)"', page).group(1)
    resp = client.post("/giris", data={"_csrf": token, "email": email, "password": password})
    assert resp.status_code == 302, f"giriş başarısız: {email} ({resp.status_code})"


with app.app_context():
    listing_ids = [r["id"] for r in db.query("SELECT id FROM listings WHERE status = 'active' ORDER BY id")]
    listing_phones = {}
    for r in db.query("""SELECT l.id, u.phone, u.store_phone, u.is_store FROM listings l
                         JOIN users u ON u.id = l.user_id"""):
        listing_phones[r["id"]] = (r["store_phone"] if r["is_store"] and r["store_phone"] else r["phone"]) or ""
    stores = db.query(
        """SELECT u.store_slug, (SELECT COUNT(*) FROM listings l WHERE l.user_id = u.id AND l.status = 'active') AS n
           FROM users u WHERE u.is_store = 1 AND u.is_banned = 0 AND u.store_slug IS NOT NULL
           ORDER BY u.store_name"""
    )
    leaves = catalog.leaf_categories()
    DISTRICTS_JSON = json.dumps({str(k): [{"id": d["id"], "name": d["name"]} for d in v]
                                 for k, v in catalog.districts_by_city().items()}, ensure_ascii=False)
    threads = db.query(
        """SELECT DISTINCT listing_id, CASE WHEN sender_id = 2 THEN receiver_id ELSE sender_id END AS other_id
           FROM messages WHERE sender_id = 2 OR receiver_id = 2"""
    )

public = app.test_client()
demo = app.test_client()
login(demo, "demo@ilanpazar.demo", "demo1234")
admin = app.test_client()
login(admin, "admin@ilanpazar.demo", "admin1234")

add(public, "/", "index.html")
add(public, "/ara", "ara.html")
add(public, "/yardim", "yardim/index.html")
add(public, "/magazalar", "magaza/index.html")
add(public, "/giris", "giris.html")
add(public, "/kayit-ol", "kayit.html")
add(demo, "/ilan-ver", "ilan-ver/index.html")
for cat in leaves:
    add(demo, f"/ilan-ver?cat={cat['id']}", f"ilan-ver/{cat['id']}/index.html")
for listing_id in listing_ids:
    add(public, f"/ilan/{listing_id}", f"ilan/{listing_id}/index.html")
for st in stores:
    pages = max(1, (st["n"] + 11) // 12)
    add(public, f"/magaza/{st['store_slug']}", f"magaza/{st['store_slug']}/index.html")
    for p in range(2, pages + 1):
        add(public, f"/magaza/{st['store_slug']}?page={p}", f"magaza/{st['store_slug']}/sayfa/{p}/index.html")

# Demo kullanıcısının hesabı
add(demo, "/hesabim/", "hesabim/index.html")
add(demo, "/hesabim/ilanlar", "hesabim/ilanlar/index.html")
for durum in ("active", "passive", "sold", "rejected"):
    add(demo, f"/hesabim/ilanlar?durum={durum}", f"hesabim/ilanlar/{durum}/index.html")
add(demo, "/hesabim/favoriler", "hesabim/favoriler/index.html")
add(demo, "/hesabim/mesajlar", "hesabim/mesajlar/index.html")
for t in threads:
    add(demo, f"/hesabim/mesajlar/{t['listing_id']}/{t['other_id']}",
        f"hesabim/mesajlar/{t['listing_id']}/{t['other_id']}/index.html")
add(demo, "/hesabim/aramalar", "hesabim/aramalar/index.html")
add(demo, "/hesabim/magaza", "hesabim/magaza/index.html")
add(demo, "/hesabim/profil", "hesabim/profil/index.html")

# Yönetim paneli (yönetici oturumu)
add(admin, "/admin/", "admin/index.html")
add(admin, "/admin/ilanlar", "admin/ilanlar/index.html")
add(admin, "/admin/kullanicilar", "admin/kullanicilar/index.html")
add(admin, "/admin/sikayetler", "admin/sikayetler/index.html")
add(admin, "/admin/kategoriler", "admin/kategoriler/index.html")

AVAILABLE = {Path(out).as_posix() for _, _, out in jobs}


# ---------------------------------------------------------------------------
# URL -> statik dosya eşlemesi
# ---------------------------------------------------------------------------
def norm_qs(qs):
    pairs = sorted((k, v) for k, vs in parse_qs(qs, keep_blank_values=True).items() for v in vs)
    return urlencode(pairs)


EXACT = {}
FIRST = {}
for _, url, out in jobs:
    parts = urlsplit(url)
    key = parts.path + ("?" + norm_qs(parts.query) if parts.query else "")
    EXACT.setdefault(key, out)
    FIRST.setdefault(parts.path, out)


def avail(rel):
    return rel if rel in AVAILABLE else None


def rel_link(target, cur):
    """cur (göreli dosya yolu) sayfasından target dosyasına göreli bağlantı."""
    target, cur = OUT / target, OUT / cur
    if target.name == "index.html":
        dist = os.path.relpath(target.parent, cur.parent).replace("\\", "/")
        return "./" if dist == "." else dist.rstrip("/") + "/"
    return os.path.relpath(target, cur.parent).replace("\\", "/")


def resolve(url, cur):
    if not url:
        return url
    if url.startswith(("mailto:", "tel:", "data:", "javascript:")):
        return url
    if url.startswith("#"):
        return url
    parts = urlsplit(url)
    if parts.scheme in ("http", "https"):
        if parts.netloc in ("127.0.0.1:5000", "localhost:5000"):
            return PUBLIC_BASE + parts.path + (("?" + parts.query) if parts.query else "") + \
                (("#" + parts.fragment) if parts.fragment else "")
        return url
    path, qs, frag = parts.path, parts.query, parts.fragment
    tail = (("#" + frag) if frag else "")

    if path.startswith("/static/"):
        return rel_link(path.lstrip("/"), cur)
    if path == "/ara":
        return rel_link("ara.html", cur) + (("?" + qs) if qs else "") + tail
    if path.startswith("/kategori/"):
        cid = path.rsplit("/", 1)[-1]
        return rel_link("ara.html", cur) + f"?cat={cid}" + tail
    if path == "/ilan-ver" and parse_qs(qs).get("cat"):
        rel = avail(f"ilan-ver/{parse_qs(qs)['cat'][0]}/index.html")
        if rel:
            return rel_link(rel, cur) + tail
    if path == "/cikis":
        return "#cikis"

    key = path + ("?" + norm_qs(qs) if qs else "")
    if key in EXACT:
        return rel_link(EXACT[key], cur) + tail
    if path in FIRST and (path.startswith(("/admin", "/hesabim")) or path in ("/giris", "/kayit-ol", "/yardim", "/magazalar")):
        return rel_link(FIRST[path], cur) + tail
    if path in ("/", "/ilan-ver"):
        return rel_link(FIRST[path], cur) + tail
    return "#demo"


# ---------------------------------------------------------------------------
# HTML dönüşümü
# ---------------------------------------------------------------------------
ATTR_RE = re.compile(r'(?P<pre>\b(?:href|src|action|data-src|data-url|data-copy-url)=")(?P<val>[^"]*)(?P<post>")')


def rewrite(html, out_rel):
    def repl(m):
        raw = html_mod.unescape(m.group("val"))
        new = resolve(raw, out_rel)
        return m.group("pre") + html_mod.escape(new, quote=True) + m.group("post")

    return ATTR_RE.sub(repl, html)


def page_root(out_rel):
    return os.path.relpath(OUT, (OUT / out_rel).parent).replace("\\", "/") + "/"


def inject(html, out_rel, extra_body=""):
    root = page_root(out_rel)
    if "data-district-target" in html and 'id="districts-data"' not in html:
        html = html.replace("</body>", f'<script type="application/json" id="districts-data">{DISTRICTS_JSON}</script>\n</body>', 1)
    html = html.replace("</head>", f'<link rel="stylesheet" href="{root}static/css/static.css">\n</head>', 1)
    body = f'<script>window.SITE_ROOT = {json.dumps(root)};</script>\n' \
           f'<script src="{root}static/js/static-app.js" defer></script>'
    if extra_body:
        body += "\n" + extra_body
    return html.replace("</body>", body + "\n</body>", 1)


# ---------------------------------------------------------------------------
# Arama sayfası için veri (tarayıcıda filtreleme)
# ---------------------------------------------------------------------------
with app.app_context():
    covers = {}
    for im in db.query("SELECT listing_id, filename FROM listing_images ORDER BY sort_order, id"):
        covers.setdefault(im["listing_id"], im["filename"])
    attrs_by_listing = {}
    for r in db.query("SELECT listing_id, attr_key, value FROM listing_attrs"):
        attrs_by_listing.setdefault(r["listing_id"], {})[r["attr_key"]] = r["value"]
    rows = db.query(
        """SELECT l.id, l.title, l.description, l.price, l.city_id, l.district_id, l.category_id,
                  l.created_at, l.bumped_at, l.is_featured, l.is_urgent, l.views, l.search_text,
                  c.name AS category_name, ci.name AS city_name, d.name AS district_name,
                  u.is_store, u.store_name, u.name AS seller_name
           FROM listings l
           JOIN categories c ON c.id = l.category_id
           JOIN cities ci ON ci.id = l.city_id
           LEFT JOIN districts d ON d.id = l.district_id
           JOIN users u ON u.id = l.user_id
           WHERE l.status = 'active' AND u.is_banned = 0
           ORDER BY l.id"""
    )
    static_data = {
        "listings": [{
            "id": r["id"], "title": r["title"], "description": r["description"], "price": r["price"],
            "cat": r["category_id"], "city": r["city_id"], "district": r["district_id"],
            "created": r["created_at"], "bumped": r["bumped_at"], "featured": r["is_featured"],
            "urgent": r["is_urgent"], "views": r["views"], "st": r["search_text"],
            "cat_name": r["category_name"], "city_name": r["city_name"], "district_name": r["district_name"],
            "seller": (r["store_name"] if r["is_store"] and r["store_name"] else r["seller_name"]),
            "cover": covers.get(r["id"]), "attrs": attrs_by_listing.get(r["id"], {}),
        } for r in rows],
        "categories": [{"id": c["id"], "parent": c["parent_id"], "name": c["name"], "icon": c["icon"],
                        "active": c["is_active"], "sort": c["sort_order"]} for c in catalog._catalog()["cats"]],
        "cities": [{"id": c["id"], "name": c["name"]} for c in catalog.cities()],
        "attrs": [{"id": a["id"], "cat": a["category_id"], "key": a["key"], "label": a["label"], "type": a["type"],
                   "options": a["options"], "unit": a["unit"], "filterable": a["filterable"],
                   "sort": a["sort_order"]} for a in catalog._catalog()["attrs"].values() for a in a],
    }

# ---------------------------------------------------------------------------
# Sayfaları üret
# ---------------------------------------------------------------------------
for path in (OUT,):
    if path.exists():
        shutil.rmtree(path)
OUT.mkdir(parents=True)

errors = 0
for client, url, out_rel in jobs:
    resp = client.get(url)
    if resp.status_code != 200:
        print(f"UYARI: {url} -> {resp.status_code}")
        errors += 1
        continue
    html = resp.get_data(as_text=True)

    m = re.fullmatch(r"ilan/(\d+)/index\.html", out_rel)
    if m and listing_phones.get(int(m.group(1))):
        phone = html_mod.escape(listing_phones[int(m.group(1))], quote=True)
        html = re.sub(r'(<form[^>]*data-phone-form[^>]*)(>)',
                      lambda mm: mm.group(1) + f' data-demo-phone="{phone}"' + mm.group(2), html, count=1)

    html = rewrite(html, out_rel)
    extra = ""
    if out_rel == "ara.html":
        extra = ('<script type="application/json" id="static-data">'
                 + json.dumps(static_data, ensure_ascii=False).replace("</", "<\\/")
                 + '</script>\n'
                 + f'<script src="{page_root(out_rel)}static/js/static-search.js" defer></script>')
    html = inject(html, out_rel, extra)

    target = OUT / out_rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8", newline="\n")

# Statik dosyalar (CSS/JS) ve görseller
shutil.copytree(ROOT / "app" / "static" / "css", OUT / "static" / "css")
shutil.copytree(ROOT / "app" / "static" / "js", OUT / "static" / "js")
shutil.copytree(ROOT / "app" / "static" / "uploads", OUT / "static" / "uploads")
(OUT / ".nojekyll").write_text("", encoding="utf-8")

print(f"Tamamlandı: {len(jobs) - errors} sayfa, {len(list((OUT / 'static' / 'uploads').glob('*.jpg')))} görsel -> {OUT}")
if errors:
    print(f"{errors} sayfa atlandı")
    sys.exit(1)
