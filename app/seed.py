"""Demo veritabanı + demo görselleri üretir.

Kullanım:
    python run.py seed          (veya: python -m app.seed)
"""
import json
import os
import random
import shutil
import sqlite3
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from werkzeug.security import generate_password_hash

from . import db as dbm
from .seed_data import CATEGORIES, CITIES, DISTRICTS, USERS
from .seed_listings import LISTINGS
from .utils import fold, slugify, utc_str

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "app" / "static" / "uploads"

IMG_W, IMG_H = 1200, 900

# Fotoğraf yerine geçen markalı gradyan paletleri (başlangıç, bitiş)
PALETTES = [
    ((15, 32, 39), (44, 83, 100)), ((26, 41, 128), (38, 208, 206)), ((66, 39, 90), (115, 75, 109)),
    ((19, 78, 94), (113, 178, 128)), ((43, 88, 118), (78, 67, 118)), ((135, 0, 0), (25, 10, 5)),
    ((9, 48, 40), (35, 122, 87)), ((95, 44, 130), (73, 160, 157)), ((195, 20, 50), (36, 11, 54)),
    ((60, 59, 63), (96, 92, 60)), ((22, 78, 99), (245, 158, 11)), ((52, 73, 94), (44, 62, 80)),
    ((30, 60, 114), (56, 160, 200)), ((112, 42, 72), (190, 92, 70)),
]

_FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
_BUNDLED_FONT_DIR = Path(__file__).resolve().parent / "fonts"   # app/fonts (Inter, SIL OFL)
_FONT_CACHE = {}


def _font_candidates(bold: bool):
    """Önce Windows sistem fontları, sonra Linux sistem fontları, en sona depodaki Inter."""
    names = ("segoeuib.ttf", "arialbd.ttf") if bold else ("segoeui.ttf", "arial.ttf")
    for name in names:
        yield _FONT_DIR / name
    linux_names = (("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf", "NotoSans-Bold.ttf") if bold
                   else ("DejaVuSans.ttf", "LiberationSans-Regular.ttf", "NotoSans-Regular.ttf"))
    for folder in ("truetype/dejavu", "dejavu", "truetype/liberation", "truetype/liberation2",
                   "truetype/noto", "truetype/noto/notosans"):
        for name in linux_names:
            yield Path("/usr/share/fonts") / folder / name
    yield _BUNDLED_FONT_DIR / ("Inter-Bold.ttf" if bold else "Inter-Regular.ttf")


def _font(bold: bool, size: int):
    key = (bold, size)
    if key not in _FONT_CACHE:
        font = None
        for path in _font_candidates(bold):
            if path.exists():
                try:
                    font = ImageFont.truetype(str(path), size)
                    break
                except OSError:
                    continue
        _FONT_CACHE[key] = font or ImageFont.load_default()
    return _FONT_CACHE[key]


def _hex_to_rgb(value: str):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _gradient(size, c1, c2, mode="diag"):
    w, h = 48, 36
    base = Image.new("RGB", (w, h))
    px = base.load()
    for y in range(h):
        for x in range(w):
            if mode == "v":
                t = y / (h - 1)
            elif mode == "diag2":
                t = ((w - 1 - x) + y) / (w + h - 2)
            else:
                t = (x + y) / (w + h - 2)
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))
    return base.resize(size, Image.BICUBIC)


def _wrap(draw, text, font, max_width, max_lines=2):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) == max_lines:
                break
    if current and len(lines) < max_lines:
        lines.append(current)
    # Sığmayan kalan kelimeler varsa son satıra üç nokta ekle
    consumed = len(" ".join(lines).split())
    if consumed < len(words) and lines:
        last = lines[-1]
        while draw.textlength(last + "…", font=font) > max_width and len(last) > 4:
            last = last[:-1].rstrip()
        lines[-1] = last + "…"
    return lines


def generate_listing_image(title: str, category_label: str, price_text: str, seed: int, variant: int,
                           out_path: Path, thumb_path: Path, brand: str) -> None:
    """İlan için markalı bir 'fotoğraf' ve onun 480×360 küçük resmini üretir."""
    rng = random.Random(seed * 100 + variant)
    c1, c2 = PALETTES[seed % len(PALETTES)]
    if variant == 1:
        c1, c2 = c2, c1
    mode = ("diag", "v", "diag2")[variant % 3]
    img = _gradient((IMG_W, IMG_H), c1, c2, mode)

    # Dekoratif şekiller
    layer = Image.new("RGBA", (IMG_W, IMG_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(4):
        r = rng.randint(90, 340)
        cx = rng.randint(-40, IMG_W + 40)
        cy = rng.randint(-60, IMG_H - 150)
        alpha = rng.randint(14, 34)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, alpha))
    for _ in range(2):
        r = rng.randint(140, 300)
        cx = rng.randint(100, IMG_W - 100)
        cy = rng.randint(80, IMG_H - 300)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 46), width=3)
    # Sağ alt köşede büyük yarım daire
    d.ellipse([IMG_W - 260, IMG_H - 260, IMG_W + 260, IMG_H + 260], fill=(255, 255, 255, 16))
    img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")

    # Alt kısma metin okunabilirliği için karartma
    scrim = Image.new("RGBA", (IMG_W, IMG_H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    start = int(IMG_H * 0.42)
    for y in range(start, IMG_H):
        t = (y - start) / (IMG_H - start)
        sd.line([(0, y), (IMG_W, y)], fill=(6, 10, 22, int(190 * (t ** 1.3))))
    # Üst kısma hafif karartma (marka yazısı için)
    for y in range(0, 130):
        t = 1 - y / 130
        sd.line([(0, y), (IMG_W, y)], fill=(6, 10, 22, int(70 * t)))
    img = Image.alpha_composite(img.convert("RGBA"), scrim).convert("RGB")

    draw = ImageDraw.Draw(img)
    # Marka yazısı (sağ üst)
    brand_font = _font(True, 30)
    bw = draw.textlength(brand, font=brand_font)
    draw.text((IMG_W - 44 - bw, 36), brand, font=brand_font, fill=(255, 255, 255, 235), anchor="la")
    draw.ellipse([IMG_W - 44 - bw - 30, 46, IMG_W - 44 - bw - 12, 64], fill=(255, 194, 51, 255))

    # Kategori rozeti + başlık + fiyat: alttan yukarı doğru yerleşim (üst üste binmesin)
    pill_font = _font(True, 24)
    title_font = _font(True, 50)
    price_font = _font(True, 38)
    label = category_label.upper()
    lw = draw.textlength(label, font=pill_font)
    lines = _wrap(draw, title, title_font, IMG_W - 108, max_lines=2)
    line_h = 60
    block_h = 46 + 14 + len(lines) * line_h + 8 + 48
    top = IMG_H - 50 - block_h

    draw.rounded_rectangle([54, top, 54 + lw + 40, top + 46], radius=23, fill=(10, 16, 32, 175))
    draw.text((74, top + 23), label, font=pill_font, fill=(255, 255, 255), anchor="lm")

    ty = top + 46 + 14
    for line in lines:
        draw.text((54, ty), line, font=title_font, fill=(255, 255, 255))
        ty += line_h

    draw.text((54, ty + 8), price_text, font=price_font, fill=(255, 194, 51))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "JPEG", quality=82, optimize=True, progressive=True)
    thumb = img.resize((480, 360), Image.LANCZOS)
    thumb.save(thumb_path, "JPEG", quality=80, optimize=True)


def generate_store_logo(name: str, slug: str, seed: int, out_path: Path) -> None:
    c1, c2 = PALETTES[(seed + 3) % len(PALETTES)]
    img = _gradient((240, 240), c1, c2, "diag")
    layer = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([-40, 130, 160, 330], fill=(255, 255, 255, 26))
    d.ellipse([120, -60, 320, 140], fill=(255, 255, 255, 20))
    img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    draw = ImageDraw.Draw(img)
    words = [w for w in name.split() if w]
    initials = "".join(w[0] for w in words[:2]).upper() if words else "M"
    draw.text((120, 112), initials, font=_font(True, 100), fill=(255, 255, 255), anchor="mm")
    draw.rounded_rectangle([92, 184, 148, 190], radius=3, fill=(255, 194, 51))
    img.save(out_path, "JPEG", quality=90)


def generate_store_banner(name: str, slug: str, seed: int, out_path: Path, brand: str) -> None:
    W, H = 1200, 330
    c1, c2 = PALETTES[(seed + 5) % len(PALETTES)]
    img = _gradient((W, H), c1, c2, "diag")
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for cx, cy, r, a in [(1020, 60, 220, 26), (940, 300, 180, 20), (160, 330, 200, 18), (60, 40, 120, 22)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, a))
    img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    draw = ImageDraw.Draw(img)
    draw.text((64, 104), name, font=_font(True, 64), fill=(255, 255, 255), anchor="lm")
    draw.rounded_rectangle([64, 158, 300, 200], radius=21, fill=(255, 194, 51, 235))
    draw.text((182, 178), "MAĞAZA VİTRİNİ", font=_font(True, 20), fill=(14, 22, 40), anchor="mm")
    bw = draw.textlength(brand, font=_font(True, 28))
    draw.text((W - 56 - bw, 46), brand, font=_font(True, 28), fill=(255, 255, 255), anchor="la")
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "JPEG", quality=86, optimize=True)


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _price_text(value: float) -> str:
    if abs(value - round(value)) < 0.005:
        return f"{int(round(value)):,}".replace(",", ".") + " TL"
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " TL"


def seed_database(db_path=None, upload_dir=None, brand="İlanPazar", verbose=True, reuse_images=False) -> dict:
    """Veritabanını sıfırlar, demo verileri ve görselleri üretir.

    reuse_images=True: upload dizininde zaten bulunan demo görselleri yeniden üretmez
    (bootstrap paketinden çıkarılan hazır görsellerle hızlı kurulum için).
    """
    db_path = str(db_path or dbm.Path(dbm.__file__).resolve().parent.parent / "instance" / "ilanpazar.sqlite3")
    upload_dir = Path(upload_dir or UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)

    dbm.init_db(db_path)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()
    now = datetime.now(timezone.utc)
    log = (lambda *a: print(*a)) if verbose else (lambda *a: None)

    # ---------------- Şehirler / ilçeler ----------------
    city_ids, district_ids = {}, {}
    for plate, name in CITIES:
        slug = slugify(name)
        cur.execute("INSERT INTO cities (id, name, slug) VALUES (?, ?, ?)", (plate, name, slug))
        city_ids[name] = plate
        for dname in DISTRICTS.get(name, []):
            cur.execute("INSERT INTO districts (city_id, name, slug) VALUES (?, ?, ?)", (plate, dname, slugify(dname)))
            district_ids[(name, dname)] = cur.lastrowid

    # ---------------- Kullanıcılar ----------------
    user_ids, user_rows = {}, {}
    for idx, u in enumerate(USERS):
        store = u.get("store")
        store_slug = logo_name = banner_name = None
        if store:
            store_slug = slugify(store["name"])
            logo_name = f"store_{store_slug}_logo.jpg"
            banner_name = f"store_{store_slug}_banner.jpg"
            logo_path, banner_path = upload_dir / logo_name, upload_dir / banner_name
            if not (reuse_images and logo_path.exists()):
                generate_store_logo(store["name"], store_slug, idx, logo_path)
            if not (reuse_images and banner_path.exists()):
                generate_store_banner(store["name"], store_slug, idx, banner_path, brand)
        created = _iso(now - timedelta(days=420 - idx * 17))
        cur.execute(
            """INSERT INTO users (name, email, password_hash, phone, city_id, district_id, is_admin, is_store,
                                  is_banned, store_name, store_slug, store_about, store_phone, store_logo,
                                  store_banner, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (u["name"], u["email"], generate_password_hash(u["password"]), u["phone"], city_ids[u["city"]],
             district_ids.get((u["city"], u["district"])), 1 if u.get("is_admin") else 0,
             1 if store else 0, 1 if u.get("is_banned") else 0, store["name"] if store else None, store_slug,
             store["about"] if store else None, u["phone"] if store else None, logo_name, banner_name, created),
        )
        user_ids[u["key"]] = cur.lastrowid
        user_rows[u["key"]] = u

    # ---------------- Kategoriler + özellikler ----------------
    cat_ids_by_key, attr_defs = {}, {}
    used_slugs = set()
    order_counter = [0]

    def insert_category(node, parent_id=None, inherited_attrs=None):
        order_counter[0] += 1
        plain = slugify(node["name"])
        slug = plain
        if slug in used_slugs:
            slug = f"{plain}-{parent_id}"
            n = 2
            while slug in used_slugs:
                slug = f"{plain}-{parent_id}-{n}"
                n += 1
        used_slugs.add(slug)
        cur.execute("INSERT INTO categories (parent_id, name, slug, icon, sort_order) VALUES (?, ?, ?, ?, ?)",
                    (parent_id, node["name"], slug, node.get("icon"), order_counter[0] * 10))
        cid = cur.lastrowid
        chain = list(inherited_attrs or [])
        for i, attr in enumerate(node.get("attrs", [])):
            cur.execute(
                """INSERT INTO category_attrs (category_id, key, label, type, options, unit, required, filterable, sort_order)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (cid, attr["key"], attr["label"], attr["type"],
                 json.dumps(attr["options"], ensure_ascii=False) if attr["options"] else None,
                 attr["unit"], 1 if attr["required"] else 0, 1 if attr["filterable"] else 0, (i + 1) * 10),
            )
            chain.append(attr)
        children = node.get("children", [])
        if not children:
            cat_ids_by_key[plain] = cid
            attr_defs[plain] = chain
        else:
            # Alt kategorisi olan düğümler de (ör. Özel Ders) kendi özelliklerini çocuklara miras bırakır
            for child in children:
                insert_category(child, cid, chain)
        return cid

    for top in CATEGORIES:
        insert_category(top)

    # ---------------- İlanlar + görseller ----------------
    title_to_id, attr_warnings = {}, []
    for i, item in enumerate(LISTINGS):
        cat_key = item["cat"]
        if cat_key not in cat_ids_by_key:
            raise RuntimeError(f"Seed hatası: bilinmeyen kategori '{cat_key}' ({item['title']})")
        cid = cat_ids_by_key[cat_key]
        rng = random.Random(4242 + i)
        created = now - timedelta(hours=item["hours"])
        bumped = created + timedelta(hours=min(item["hours"] * 0.4, rng.randint(1, 30)))
        views = 35 + (i * 53) % 620 + int(min(item["hours"], 600) * 1.4)
        if item["vitrin"]:
            views = int(views * 2.2) + 180
        if item["acil"]:
            views += 90
        search_text = fold(item["title"] + " " + item["desc"])
        cur.execute(
            """INSERT INTO listings (user_id, category_id, title, description, price, city_id, district_id, status,
                                     is_featured, is_urgent, views, search_text, created_at, updated_at, bumped_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (user_ids[item["user"]], cid, item["title"], item["desc"], float(item["price"]),
             city_ids[item["city"]], district_ids.get((item["city"], item["district"])), item["status"],
             1 if item["vitrin"] else 0, 1 if item["acil"] else 0, views, search_text,
             _iso(created), _iso(created), _iso(bumped)),
        )
        lid = cur.lastrowid
        title_to_id[item["title"]] = lid

        # Özellikler (doğrulamalı)
        defs = {a["key"]: a for a in attr_defs[cat_key]}
        for key, value in item["attrs"].items():
            if key not in defs:
                attr_warnings.append(f"[{cat_key}] tanımsız anahtar: {key}")
                continue
            definition = defs[key]
            text_value = str(value)
            if definition["type"] == "select":
                if text_value not in definition["options"]:
                    attr_warnings.append(f"[{cat_key}.{key}] seçenek dışı değer: {text_value!r}")
            elif definition["type"] == "number":
                try:
                    float(text_value)
                except ValueError:
                    attr_warnings.append(f"[{cat_key}.{key}] sayı olmayan değer: {text_value!r}")
                else:
                    num = float(text_value)
                    text_value = str(int(num)) if num == int(num) else str(num)
            cur.execute("INSERT INTO listing_attrs (listing_id, attr_key, value) VALUES (?, ?, ?)",
                        (lid, key, text_value))
        # Zorunlu alan eksik mi?
        for key, definition in defs.items():
            if definition["required"] and key not in item["attrs"]:
                attr_warnings.append(f"[{cat_key}] zorunlu alan eksik: {key} ({item['title'][:30]})")

        # Fotoğraflar (3 varyasyon: 2 ya da 3)
        photo_count = 2 if i % 7 == 3 else 3
        cat_label = next(c["name"] for c in _iter_nodes(CATEGORIES) if slugify(c["name"]) == cat_key)
        price_text = _price_text(item["price"])
        for v in range(photo_count):
            token = f"{i:03d}{v}"
            full_name = f"l_seed{token}.jpg"
            thumb_file = f"t_seed{token}.jpg"
            full_path, thumb_path = upload_dir / full_name, upload_dir / thumb_file
            if not (reuse_images and full_path.exists() and thumb_path.exists()):
                generate_listing_image(item["title"], cat_label, price_text, i, v, full_path, thumb_path, brand)
            cur.execute("INSERT INTO listing_images (listing_id, filename, sort_order) VALUES (?, ?, ?)",
                        (lid, full_name, v))

    # ---------------- Favoriler ----------------
    demo_id = user_ids["demo"]
    fav_titles = [
        "2021 BMW 320i M Sport",
        "2021 Volvo XC60 B4 Inscription",
        'MacBook Air M2 13"',
        "2019 Beneteau Oceanis 38.1",
    ]
    for t in fav_titles:
        lid = _find(title_to_id, t)
        cur.execute("INSERT OR IGNORE INTO favorites (user_id, listing_id, created_at) VALUES (?, ?, ?)",
                    (demo_id, lid, _iso(now - timedelta(hours=20))))

    # ---------------- Mesajlar ----------------
    def add_message(prefix, sender, receiver, body, hours_ago, read=True):
        when = _iso(now - timedelta(hours=hours_ago))
        cur.execute(
            """INSERT INTO messages (listing_id, sender_id, receiver_id, body, created_at, read_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (_find(title_to_id, prefix), user_ids[sender], user_ids[receiver], body, when, when if read else None),
        )

    add_message("2021 BMW 320i M Sport", "demo", "bogaz",
                "Merhaba, araç hâlâ satışta mı? Hafta sonu görmeye gelebilirim.", 30, read=True)
    add_message("2021 BMW 320i M Sport", "bogaz", "demo",
                "Merhaba Ahmet Bey, evet araç satışta. Cumartesi 14:00 için showroom'da yer ayırabilirim. "
                "Gelmeden önce aracı hazır ettirmek ister misiniz?", 6, read=False)
    add_message("iPhone 13 128 GB", "can", "demo",
                "Merhaba, telefon hâlâ duruyor mu? Pil sağlığı dışında bir sorunu var mı?", 2, read=False)
    add_message("Seiko 5 Sports", "ayse", "demo",
                "Saat için son fiyatınız nedir? Kordonu kısaltılmış mı?", 5, read=False)
    add_message("2023 Honda PCX 125", "demo", "ege",
                "Merhaba, takas düşünüyor musunuz? Temiz 2019 PCX'im var.", 52, read=True)
    add_message("2023 Honda PCX 125", "ege", "demo",
                "Merhaba, takas düşünmüyoruz ancak nakit alıcıya fiyatta yardımcı oluruz. Yerinde inceleyebilirsiniz.",
                40, read=True)

    # ---------------- Şikayetler ----------------
    cur.execute("INSERT INTO reports (listing_id, user_id, reason, note, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (_find(title_to_id, "Samsung Galaxy S24 Ultra"), user_ids["can"], "Yanıltıcı bilgi",
                 "Fotoğraflar ürünle uyuşmuyor, teşhir ürünü olabilir.", "open", _iso(now - timedelta(hours=7))))
    cur.execute("INSERT INTO reports (listing_id, user_id, reason, note, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (_find(title_to_id, "2015 Ford Focus 1.6 TDCi"), user_ids["mehmet"], "Şüpheli ilan",
                 "Fiyat piyasanın çok altında, kapora dolandırıcılığı olabilir.", "open",
                 _iso(now - timedelta(hours=1))))
    cur.execute("INSERT INTO reports (listing_id, user_id, reason, note, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (_find(title_to_id, "2019 Mondial Rx1i 150"), user_ids["zeynep"], "Yanlış kategori",
                 "İlan motosiklet yerine aksesuar kategorisinde olmalı.", "resolved",
                 _iso(now - timedelta(days=3))))

    # ---------------- Kayıtlı aramalar ----------------
    cur.execute("INSERT INTO saved_searches (user_id, name, query, created_at) VALUES (?, ?, ?, ?)",
                (demo_id, "İstanbul satılık daire (5 milyon altı)",
                 f"cat={cat_ids_by_key['satilik-daire']}&city=34&price_max=5000000&sort=price_asc",
                 _iso(now - timedelta(days=2))))
    cur.execute("INSERT INTO saved_searches (user_id, name, query, created_at) VALUES (?, ?, ?, ?)",
                (demo_id, "BMW otomobil", f"cat={cat_ids_by_key['otomobil']}&q=bmw",
                 _iso(now - timedelta(days=5))))

    conn.commit()
    counts = {
        "cities": cur.execute("SELECT COUNT(*) FROM cities").fetchone()[0],
        "districts": cur.execute("SELECT COUNT(*) FROM districts").fetchone()[0],
        "categories": cur.execute("SELECT COUNT(*) FROM categories").fetchone()[0],
        "attrs": cur.execute("SELECT COUNT(*) FROM category_attrs").fetchone()[0],
        "users": cur.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        "listings": cur.execute("SELECT COUNT(*) FROM listings").fetchone()[0],
        "images": cur.execute("SELECT COUNT(*) FROM listing_images").fetchone()[0],
        "messages": cur.execute("SELECT COUNT(*) FROM messages").fetchone()[0],
        "reports": cur.execute("SELECT COUNT(*) FROM reports").fetchone()[0],
    }
    conn.close()

    log(f"Veritabanı hazır: {db_path}")
    log("  " + ", ".join(f"{k}={v}" for k, v in counts.items()))
    if attr_warnings:
        log("  UYARILAR:")
        for w in attr_warnings:
            log("   - " + w)
    return {"counts": counts, "warnings": attr_warnings}


# ---------------------------------------------------------------------------
# Otomatik kurulum (ücretsiz sunucularda ilk açılış / disk sıfırlandığında)
# ---------------------------------------------------------------------------
def needs_seed(db_path: str) -> bool:
    """Veritabanı yoksa, şeması eksikse ya da hiç ilan/kullanıcı yoksa True döner."""
    if not Path(db_path).exists():
        return True
    try:
        conn = sqlite3.connect(db_path)
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        if "listings" not in tables or "users" not in tables:
            conn.close()
            return True
        listings = conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0]
        users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        conn.close()
        return listings == 0 or users == 0
    except sqlite3.Error:
        return True


def extract_seed_images(zip_path, upload_dir) -> int:
    """bootstrap/seed_images.zip içindeki hazır demo görsellerini upload dizinine çıkarır."""
    upload_dir = Path(upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            name = Path(info.filename).name
            # Yalnızca paket kökündeki .jpg dosyalarına izin ver (yol geçişi koruması)
            if name != info.filename or not name.lower().endswith(".jpg"):
                continue
            with zf.open(info) as src, open(upload_dir / name, "wb") as dst:
                shutil.copyfileobj(src, dst)
            count += 1
    return count


def ensure_demo_data(db_path, upload_dir, brand="İlanPazar", images_zip=None, verbose=True) -> bool:
    """Veritabanı ve/veya demo görselleri eksikse hazırlar.

    Görseller `images_zip` paketinden çıkarılır, veritabanı taze tarihlerle yeniden kurulur.
    Hiçbir şey yapılmadıysa False, kurulum yapıldıysa True döner.
    """
    db_path = str(db_path)
    upload_dir = Path(upload_dir)
    log = (lambda *a: print(*a)) if verbose else (lambda *a: None)

    need_db = needs_seed(db_path)
    has_images = upload_dir.exists() and any(upload_dir.glob("*.jpg"))
    if not need_db and has_images:
        return False

    if not has_images and images_zip and Path(images_zip).is_file():
        count = extract_seed_images(images_zip, upload_dir)
        log(f"Demo görselleri paketten çıkarıldı: {count} dosya")
        has_images = count > 0

    if need_db:
        log("İlk kurulum: demo verileri hazırlanıyor...")
        seed_database(db_path, upload_dir, brand=brand, verbose=verbose, reuse_images=has_images)
    return True


def _iter_nodes(nodes):
    for node in nodes:
        yield node
        yield from _iter_nodes(node.get("children", []))


def _find(title_to_id, prefix):
    for title, lid in title_to_id.items():
        if title.startswith(prefix):
            return lid
    raise RuntimeError(f"Seed hatası: ilan bulunamadı -> {prefix}")


if __name__ == "__main__":
    result = seed_database()
    if result["warnings"]:
        sys.exit(1)
