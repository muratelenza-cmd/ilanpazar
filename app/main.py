"""Ana sayfa, arama, ilan detayı, mağaza vitrinleri ve yardımcı uçlar."""
import math
from urllib.parse import urlencode

from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, session, url_for

from . import catalog, db
from .security import login_required
from .utils import fold

bp = Blueprint("main", __name__)


def url_without(*keys):
    """Geçerli adresin sorgu parametrelerinden verilen anahtarları çıkarır (page sıfırlanır)."""
    args = request.args.to_dict(flat=True)
    for key in ("page", *keys):
        args.pop(key, None)
    pairs = [(k, v) for k, v in args.items() if v not in (None, "")]
    qs = urlencode(pairs)
    return request.path + (("?" + qs) if qs else "")

SORT_OPTIONS = [
    ("default", "Öne Çıkanlar"),
    ("date_desc", "En Yeni"),
    ("price_asc", "Fiyat: Düşükten Yükseğe"),
    ("price_desc", "Fiyat: Yüksekten Düşüğe"),
]
SORT_SQL = {
    "default": "l.is_featured DESC, COALESCE(l.bumped_at, l.created_at) DESC, l.id DESC",
    "date_desc": "l.created_at DESC, l.id DESC",
    "price_asc": "l.price ASC, l.id DESC",
    "price_desc": "l.price DESC, l.id DESC",
}

REPORT_REASONS = [
    "Yanıltıcı bilgi",
    "Şüpheli ilan / dolandırıcılık",
    "Yanlış kategori",
    "Yasaklı / yasa dışı ürün",
    "Tekrarlanan ilan",
    "Hakaret veya uygunsuz içerik",
    "Diğer",
]


# ---------------------------------------------------------------------------
# Yardımcılar
# ---------------------------------------------------------------------------
def _to_int(value):
    try:
        return int(str(value))
    except (TypeError, ValueError):
        return None


def _to_float(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        result = float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        return None
    if math.isnan(result) or math.isinf(result):
        return None
    return result


def _like(token: str) -> str:
    escaped = token.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def parse_search(args):
    """Sorgu parametrelerini güvenli bir filtre sözlüğüne ve SQL parçalarına çevirir."""
    filters = {
        "q": " ".join((args.get("q") or "").split())[:100],
        "cat": None, "city": None, "district": None,
        "price_min": None, "price_max": None,
        "sort": "default", "page": 1,
        "attrs": {}, "ranges": {},
    }
    where = ["l.status = 'active'", "u.is_banned = 0"]
    params = []

    cat_id = _to_int(args.get("cat"))
    cat = catalog.get_category(cat_id) if cat_id else None
    if cat:
        filters["cat"] = cat["id"]
        ids = sorted(catalog.descendant_ids(cat["id"]))
        where.append(f"l.category_id IN ({','.join('?' for _ in ids)})")
        params.extend(ids)

    city = catalog.city_by_id(_to_int(args.get("city")))
    if city:
        filters["city"] = city["id"]
        where.append("l.city_id = ?")
        params.append(city["id"])

    district_id = _to_int(args.get("district"))
    if district_id:
        if filters["city"]:
            valid = {d["id"] for d in catalog.districts_by_city().get(filters["city"], [])}
        else:
            valid = {d["id"] for lst in catalog.districts_by_city().values() for d in lst}
        if district_id in valid:
            filters["district"] = district_id
            where.append("l.district_id = ?")
            params.append(district_id)

    if filters["q"]:
        for token in filters["q"].split()[:6]:
            where.append("l.search_text LIKE ? ESCAPE '\\'")
            params.append(_like(fold(token)))

    pmin, pmax = _to_float(args.get("price_min")), _to_float(args.get("price_max"))
    if pmin is not None and pmin >= 0:
        filters["price_min"] = pmin
        where.append("l.price >= ?")
        params.append(pmin)
    if pmax is not None and pmax >= 0:
        filters["price_max"] = pmax
        where.append("l.price <= ?")
        params.append(pmax)

    # Dinamik kategori özellikleri (yalnızca seçili kategorinin zincirindekiler)
    attr_defs = catalog.filterable_attrs(cat["id"]) if cat else []
    filters["attr_defs"] = attr_defs
    for attr in attr_defs:
        key = attr["key"]
        if attr["type"] == "select":
            value = args.get(f"attr_{key}")
            if value in attr["options"]:
                filters["attrs"][key] = value
                where.append(
                    "EXISTS (SELECT 1 FROM listing_attrs la WHERE la.listing_id = l.id "
                    "AND la.attr_key = ? AND la.value = ?)"
                )
                params.extend([key, value])
        elif attr["type"] == "number":
            low = _to_float(args.get(f"attr_{key}_min"))
            high = _to_float(args.get(f"attr_{key}_max"))
            if low is not None:
                filters["ranges"][key] = [low, high]
                where.append(
                    "EXISTS (SELECT 1 FROM listing_attrs la WHERE la.listing_id = l.id "
                    "AND la.attr_key = ? AND CAST(la.value AS REAL) >= ?)"
                )
                params.extend([key, low])
            if high is not None:
                filters["ranges"].setdefault(key, [low, high])
                where.append(
                    "EXISTS (SELECT 1 FROM listing_attrs la WHERE la.listing_id = l.id "
                    "AND la.attr_key = ? AND CAST(la.value AS REAL) <= ?)"
                )
                params.extend([key, high])

    sort = args.get("sort")
    if sort in SORT_SQL:
        filters["sort"] = sort

    filters["page"] = max(1, _to_int(args.get("page")) or 1)
    filters["where_sql"] = " AND ".join(where)
    filters["params"] = params
    return filters


def _clean_query_params(filters) -> str:
    """Kayıtlı arama için sadeleştirilmiş sorgu dizesi."""
    pairs = []
    if filters["q"]:
        pairs.append(("q", filters["q"]))
    if filters["cat"]:
        pairs.append(("cat", filters["cat"]))
    if filters["city"]:
        pairs.append(("city", filters["city"]))
    if filters["district"]:
        pairs.append(("district", filters["district"]))
    if filters["price_min"] is not None:
        pairs.append(("price_min", _num(filters["price_min"])))
    if filters["price_max"] is not None:
        pairs.append(("price_max", _num(filters["price_max"])))
    for key, value in filters["attrs"].items():
        pairs.append((f"attr_{key}", value))
    for key, (low, high) in filters["ranges"].items():
        if low is not None:
            pairs.append((f"attr_{key}_min", _num(low)))
        if high is not None:
            pairs.append((f"attr_{key}_max", _num(high)))
    if filters["sort"] != "default":
        pairs.append(("sort", filters["sort"]))
    return urlencode(pairs)


def _num(value):
    return str(int(value)) if float(value) == int(value) else str(value)


# ---------------------------------------------------------------------------
# Ana sayfa
# ---------------------------------------------------------------------------
@bp.route("/")
def home():
    uid = g.user["id"] if g.user else 0
    not_banned = "l.status = 'active' AND u.is_banned = 0"
    featured = catalog.card_query(not_banned + " AND l.is_featured = 1", limit=8, user_id=uid)
    latest = catalog.card_query(not_banned, order_sql="l.created_at DESC, l.id DESC", limit=8, user_id=uid)
    urgent = catalog.card_query(not_banned + " AND l.is_urgent = 1", order_sql="l.created_at DESC, l.id DESC",
                                limit=4, user_id=uid)
    fresh_count = max(0, 8 - len(featured))
    if fresh_count:
        fresh = catalog.card_query(not_banned, order_sql="l.created_at DESC, l.id DESC", limit=fresh_count,
                                   user_id=uid)
        featured = featured + fresh

    stores = db.query(
        """SELECT u.id, u.store_name, u.store_slug, u.store_logo, u.store_about, c.name AS city_name,
                  (SELECT COUNT(*) FROM listings l WHERE l.user_id = u.id AND l.status = 'active') AS listing_count
           FROM users u LEFT JOIN cities c ON c.id = u.city_id
           WHERE u.is_store = 1 AND u.is_banned = 0
           ORDER BY listing_count DESC, u.store_name LIMIT 4"""
    )
    counts = catalog.count_listings_by_category()
    popular = []
    for root in catalog.top_categories():
        children = [{"id": ch["id"], "name": ch["name"], "count": counts.get(ch["id"], 0)}
                    for ch in root["children"]]
        popular.append({"id": root["id"], "name": root["name"], "icon": root["icon"],
                        "count": counts.get(root["id"], 0), "children": children})

    stats = {
        "listings": db.scalar("SELECT COUNT(*) FROM listings l JOIN users u ON u.id=l.user_id "
                              "WHERE l.status='active' AND u.is_banned=0") or 0,
        "stores": db.scalar("SELECT COUNT(*) FROM users WHERE is_store=1 AND is_banned=0") or 0,
        "cities": db.scalar("SELECT COUNT(DISTINCT city_id) FROM listings WHERE status='active'") or 0,
    }
    return render_template("home.html", featured=featured, latest=latest, urgent=urgent, stores=stores,
                           popular=popular, stats=stats, cities=catalog.cities())


# ---------------------------------------------------------------------------
# Arama / listeleme
# ---------------------------------------------------------------------------
@bp.route("/ara")
def search():
    filters = parse_search(request.args)
    uid = g.user["id"] if g.user else 0
    per_page = 12

    total = db.scalar(
        "SELECT COUNT(*) FROM listings l JOIN users u ON u.id = l.user_id WHERE " + filters["where_sql"],
        filters["params"],
    ) or 0
    pages = max(1, (total + per_page - 1) // per_page)
    filters["page"] = min(filters["page"], pages)
    offset = (filters["page"] - 1) * per_page

    items = catalog.card_query(filters["where_sql"], filters["params"], SORT_SQL[filters["sort"]],
                               limit=per_page, offset=offset, user_id=uid)

    cat = catalog.get_category(filters["cat"]) if filters["cat"] else None
    path = catalog.category_path(filters["cat"]) if filters["cat"] else []
    # Seçili kategoriye göre filtrelenebilir diğer kategoriler (çip olarak)
    subcats = [ch for ch in (cat["children"] if cat else []) if ch["is_active"]]

    city = catalog.city_by_id(filters["city"]) if filters["city"] else None
    district = None
    if filters["district"] and city:
        district = next((d for d in catalog.districts_by_city().get(city["id"], []) if d["id"] == filters["district"]), None)

    # Aktif filtre çipleri
    chips = []
    if filters["q"]:
        chips.append({"label": f"“{filters['q']}”", "remove": url_without("q")})
    if cat:
        chips.append({"label": cat["name"], "remove": url_without("cat")})
    if city:
        chips.append({"label": city["name"], "remove": url_without("city")})
    if district:
        chips.append({"label": district["name"], "remove": url_without("district")})
    if filters["price_min"] is not None:
        chips.append({"label": f"Min. {filters['price_min']:,.0f} TL".replace(",", "."), "remove": url_without("price_min")})
    if filters["price_max"] is not None:
        chips.append({"label": f"Maks. {filters['price_max']:,.0f} TL".replace(",", "."), "remove": url_without("price_max")})
    for attr in filters["attr_defs"]:
        key = attr["key"]
        if key in filters["attrs"]:
            chips.append({"label": f"{attr['label']}: {filters['attrs'][key]}", "remove": url_without(f"attr_{key}")})
        if key in filters["ranges"]:
            low, high = filters["ranges"][key]
            unit = f" {attr['unit']}" if attr["unit"] else ""
            if low is not None and high is not None:
                text = f"{_num(low)} – {_num(high)}{unit}"
            elif low is not None:
                text = f"≥ {_num(low)}{unit}"
            else:
                text = f"≤ {_num(high)}{unit}"
            chips.append({"label": f"{attr['label']}: {text}", "remove": url_without(f"attr_{key}_min", f"attr_{key}_max")})

    pages_list = list(range(max(1, filters["page"] - 2), min(pages, filters["page"] + 2) + 1))
    pagination = {
        "page": filters["page"], "pages": pages, "total": total, "numbers": pages_list,
        "has_prev": filters["page"] > 1, "has_next": filters["page"] < pages,
    }
    return render_template(
        "search.html", items=items, filters=filters, cat=cat, path=path, subcats=subcats, city=city,
        district=district, chips=chips, pagination=pagination, sort_options=SORT_OPTIONS,
        total=total, cities=catalog.cities(), districts_map=catalog.districts_by_city(),
        current_query=_clean_query_params(filters), result_pages=pagination,
    )


@bp.route("/kategori/<int:cat_id>")
def category_redirect(cat_id):
    if not catalog.get_category(cat_id):
        abort(404)
    return redirect(url_for("main.search", cat=cat_id))


# ---------------------------------------------------------------------------
# İlan detayı
# ---------------------------------------------------------------------------
def _listing_row(listing_id):
    return db.query_one(
        """SELECT l.*, c.name AS category_name, c.slug AS category_slug, ci.name AS city_name,
                  d.name AS district_name, u.name AS seller_name, u.is_store, u.store_name, u.store_slug,
                  u.store_logo, u.is_banned AS seller_banned, u.created_at AS seller_since
           FROM listings l
           JOIN categories c ON c.id = l.category_id
           JOIN cities ci ON ci.id = l.city_id
           LEFT JOIN districts d ON d.id = l.district_id
           JOIN users u ON u.id = l.user_id
           WHERE l.id = ?""",
        (listing_id,),
    )


@bp.route("/ilan/<int:listing_id>")
def listing_detail(listing_id):
    row = _listing_row(listing_id)
    if row is None:
        abort(404)
    listing = dict(row)
    user = g.user
    is_owner = bool(user and user["id"] == listing["user_id"])
    is_admin = bool(user and user["is_admin"])
    if listing["status"] != "active" and not (is_owner or is_admin):
        abort(404)
    if listing["seller_banned"] and not is_admin:
        abort(404)

    # Görüntülenme sayacı (ilan sahibi hariç, oturum başına bir kez)
    viewed = session.get("viewed", [])
    if listing["status"] == "active" and not is_owner and listing_id not in viewed:
        db.execute("UPDATE listings SET views = views + 1 WHERE id = ?", (listing_id,))
        listing["views"] += 1
        session["viewed"] = (viewed + [listing_id])[-60:]

    images = db.query("SELECT * FROM listing_images WHERE listing_id = ? ORDER BY sort_order, id", (listing_id,))
    attrs = []
    stored = {r["attr_key"]: r["value"] for r in
              db.query("SELECT attr_key, value FROM listing_attrs WHERE listing_id = ?", (listing_id,))}
    for attr in catalog.attrs_for(listing["category_id"]):
        value = stored.get(attr["key"])
        if value is None or value == "":
            continue
        attrs.append({"label": attr["label"], "value": value, "unit": attr["unit"] or ""})

    is_fav = False
    if user:
        is_fav = db.query_one("SELECT 1 FROM favorites WHERE user_id=? AND listing_id=?", (user["id"], listing_id)) is not None

    # Benzer ilanlar: önce aynı kategori, eksikse aynı üst kategori
    sim_where = "l.status='active' AND u.is_banned=0 AND l.id != ?"
    similar = catalog.card_query(sim_where + " AND l.category_id = ?", (listing_id, listing["category_id"]),
                                 "l.is_featured DESC, COALESCE(l.bumped_at,l.created_at) DESC", limit=4,
                                 user_id=user["id"] if user else 0)
    if len(similar) < 4:
        path = catalog.category_path(listing["category_id"])
        root_id = path[0]["id"] if path else None
        if root_id:
            ids = sorted(catalog.descendant_ids(root_id))
            seen = {s["id"] for s in similar} | {listing_id}
            marks = ",".join("?" for _ in ids)
            extra = catalog.card_query(
                sim_where + f" AND l.category_id IN ({marks})",
                [listing_id, *ids],
                "l.is_featured DESC, COALESCE(l.bumped_at,l.created_at) DESC", limit=4 + len(seen),
                user_id=user["id"] if user else 0,
            )
            for item in extra:
                if item["id"] not in seen and len(similar) < 4:
                    seen.add(item["id"])
                    similar.append(item)

    seller_listing_count = db.scalar(
        "SELECT COUNT(*) FROM listings WHERE user_id=? AND status='active' AND id != ?",
        (listing["user_id"], listing_id),
    ) or 0
    seller = {
        "name": listing["store_name"] if listing["is_store"] and listing["store_name"] else listing["seller_name"],
        "is_store": listing["is_store"], "store_slug": listing["store_slug"], "store_logo": listing["store_logo"],
        "since": listing["seller_since"], "listing_count": seller_listing_count, "id": listing["user_id"],
    }
    return render_template(
        "listing_detail.html", listing=listing, images=images, attrs=attrs, is_fav=is_fav, is_owner=is_owner,
        is_admin=is_admin, similar=similar, seller=seller, path=catalog.category_path(listing["category_id"]),
        report_reasons=REPORT_REASONS, can_message=bool(user and user["id"] != listing["user_id"] and listing["status"] == "active"),
    )


@bp.route("/ilan/<int:listing_id>/favori", methods=["POST"])
def favorite_toggle(listing_id):
    if g.user is None:
        return jsonify({"ok": False, "login": True, "message": "Favorilere eklemek için giriş yapmalısınız."}), 401
    listing = db.query_one("SELECT id FROM listings WHERE id = ?", (listing_id,))
    if listing is None:
        return jsonify({"ok": False, "message": "İlan bulunamadı."}), 404
    existing = db.query_one("SELECT 1 FROM favorites WHERE user_id=? AND listing_id=?", (g.user["id"], listing_id))
    if existing:
        db.execute("DELETE FROM favorites WHERE user_id=? AND listing_id=?", (g.user["id"], listing_id))
        favorited = False
        message = "Favorilerden çıkarıldı."
    else:
        db.execute("INSERT OR IGNORE INTO favorites (user_id, listing_id, created_at) VALUES (?, ?, datetime('now'))",
                   (g.user["id"], listing_id))
        favorited = True
        message = "Favorilere eklendi."
    count = db.scalar("SELECT COUNT(*) FROM favorites WHERE listing_id=?", (listing_id,)) or 0
    return jsonify({"ok": True, "favorited": favorited, "count": count, "message": message})


@bp.route("/ilan/<int:listing_id>/telefon", methods=["POST"])
def listing_phone(listing_id):
    if g.user is None:
        return jsonify({"ok": False, "login": True, "message": "Telefonu görmek için giriş yapmalısınız."}), 401
    row = db.query_one(
        """SELECT u.phone, u.store_phone, u.is_store FROM listings l JOIN users u ON u.id = l.user_id
           WHERE l.id = ?""",
        (listing_id,),
    )
    if row is None:
        return jsonify({"ok": False, "message": "İlan bulunamadı."}), 404
    phone = row["store_phone"] if row["is_store"] and row["store_phone"] else row["phone"]
    return jsonify({"ok": True, "phone": phone or "Telefon numarası paylaşılmamış."})


@bp.route("/ilan/<int:listing_id>/sikayet", methods=["POST"])
@login_required
def listing_report(listing_id):
    listing = db.query_one("SELECT id FROM listings WHERE id = ?", (listing_id,))
    if listing is None:
        abort(404)
    reason = (request.form.get("reason") or "").strip()
    note = " ".join((request.form.get("note") or "").split())[:500]
    if reason not in REPORT_REASONS:
        flash("Lütfen geçerli bir şikayet nedeni seçin.", "error")
        return redirect(url_for("main.listing_detail", listing_id=listing_id) + "#sikayet")
    exists = db.query_one(
        "SELECT 1 FROM reports WHERE listing_id=? AND user_id=? AND status='open'", (listing_id, g.user["id"])
    )
    if exists:
        flash("Bu ilan için zaten açık bir şikayetiniz bulunuyor. Ekibimiz inceleyecektir.", "info")
    else:
        db.execute(
            "INSERT INTO reports (listing_id, user_id, reason, note, status, created_at) VALUES (?, ?, ?, ?, 'open', datetime('now'))",
            (listing_id, g.user["id"], reason, note or None),
        )
        flash("Şikayetiniz alındı. İnceleme ekibimiz en kısa sürede değerlendirecektir.", "success")
    return redirect(url_for("main.listing_detail", listing_id=listing_id))


# ---------------------------------------------------------------------------
# Mağaza vitrinleri
# ---------------------------------------------------------------------------
@bp.route("/magazalar")
def stores():
    rows = db.query(
        """SELECT u.id, u.store_name, u.store_slug, u.store_logo, u.store_about, c.name AS city_name,
                  (SELECT COUNT(*) FROM listings l WHERE l.user_id = u.id AND l.status = 'active') AS listing_count
           FROM users u LEFT JOIN cities c ON c.id = u.city_id
           WHERE u.is_store = 1 AND u.is_banned = 0
           ORDER BY listing_count DESC, u.store_name"""
    )
    return render_template("stores.html", stores=rows)


@bp.route("/magaza/<slug>")
def store_detail(slug):
    store = db.query_one(
        """SELECT u.*, c.name AS city_name FROM users u LEFT JOIN cities c ON c.id = u.city_id
           WHERE u.store_slug = ? AND u.is_store = 1 AND u.is_banned = 0""",
        (slug,),
    )
    if store is None:
        abort(404)
    uid = g.user["id"] if g.user else 0
    where = "l.status='active' AND l.user_id = ?"
    total = db.scalar("SELECT COUNT(*) FROM listings l WHERE " + where, (store["id"],)) or 0
    per_page = 12
    pages = max(1, (total + per_page - 1) // per_page)
    page = min(max(1, _to_int(request.args.get("page")) or 1), pages)
    items = catalog.card_query(where, (store["id"],), "l.is_featured DESC, COALESCE(l.bumped_at,l.created_at) DESC",
                               limit=per_page, offset=(page - 1) * per_page, user_id=uid)
    stats = db.query_one(
        "SELECT COUNT(*) AS total, COALESCE(SUM(views), 0) AS views FROM listings WHERE user_id=? AND status='active'",
        (store["id"],),
    )
    pagination = {"page": page, "pages": pages, "numbers": list(range(max(1, page - 2), min(pages, page + 2) + 1)),
                  "has_prev": page > 1, "has_next": page < pages, "total": total}
    return render_template("store_detail.html", store=store, items=items, stats=stats, pagination=pagination)


# ---------------------------------------------------------------------------
# API + yardım
# ---------------------------------------------------------------------------
@bp.route("/api/ilceler/<int:city_id>")
def api_districts(city_id):
    if not catalog.city_by_id(city_id):
        return jsonify({"ok": False, "districts": []}), 404
    return jsonify({"ok": True, "districts": [{"id": d["id"], "name": d["name"]}
                                              for d in catalog.districts_by_city().get(city_id, [])]})


@bp.route("/yardim")
def help_page():
    return render_template("help.html")
