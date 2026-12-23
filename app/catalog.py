"""Kategori ağacı, konum ve ilan listeleme sorguları (istek başına önbellekli)."""
import json
from collections import defaultdict

from flask import g

from .db import query


# ---------------------------------------------------------------------------
# Katalog yükleme
# ---------------------------------------------------------------------------
def _catalog():
    if "catalog" not in g:
        cats = [dict(r) for r in query("SELECT * FROM categories ORDER BY sort_order, id")]
        by_id = {c["id"]: c for c in cats}
        kids = defaultdict(list)
        for c in cats:
            kids[c["parent_id"]].append(c)
        # Önce tüm ebeveyn bağlarını kur (kayıt sırası ebeveynden önce gelebilir),
        # sonra kökten yaprağa yolu hesapla.
        for c in cats:
            c["children"] = kids.get(c["id"], [])
            c["parent"] = by_id.get(c["parent_id"])
        for c in cats:
            path, node, seen = [], c, set()
            while node is not None and node["id"] not in seen:
                seen.add(node["id"])
                path.append(node)
                node = node.get("parent")
            c["path"] = list(reversed(path))
            c["depth"] = len(path) - 1

        attrs = defaultdict(list)
        for r in query("SELECT * FROM category_attrs ORDER BY sort_order, id"):
            a = dict(r)
            a["options"] = json.loads(a["options"]) if a["options"] else []
            attrs[a["category_id"]].append(a)

        # Şehir / ilçe
        cities = [dict(r) for r in query("SELECT * FROM cities ORDER BY name")]
        districts = defaultdict(list)
        for r in query("SELECT * FROM districts ORDER BY name"):
            districts[r["city_id"]].append(dict(r))
        g.catalog = {"cats": cats, "by_id": by_id, "attrs": attrs, "cities": cities, "districts": districts}
    return g.catalog


def _prune(cat):
    return {**cat, "children": [_prune(ch) for ch in cat["children"] if ch["is_active"]]}


def top_categories(active_only=True):
    """Menüdeki ana kategoriler (çocuklarıyla birlikte, pasifler ayıklanmış)."""
    cats = [c for c in _catalog()["cats"] if c["parent_id"] is None]
    if active_only:
        cats = [_prune(c) for c in cats if c["is_active"]]
    return cats


def get_category(cat_id):
    if not cat_id:
        return None
    return _catalog()["by_id"].get(int(cat_id))


def category_path(cat_id):
    cat = get_category(cat_id)
    return cat["path"] if cat else []


def descendant_ids(cat_id):
    cat = get_category(cat_id)
    if not cat:
        return set()

    def walk(node):
        ids = {node["id"]}
        for ch in node["children"]:
            ids |= walk(ch)
        return ids

    return walk(cat)


def is_leaf(cat_id):
    cat = get_category(cat_id)
    return bool(cat) and not cat["children"]


def attrs_for(cat_id):
    """Kökten yaprağa doğru kategori zincirindeki tüm özellikler."""
    result = []
    for node in category_path(cat_id):
        result.extend(_catalog()["attrs"].get(node["id"], []))
    return result


def filterable_attrs(cat_id):
    return [a for a in attrs_for(cat_id) if a["filterable"] and a["type"] in ("select", "number")]


def leaf_categories():
    """İlan verilebilecek yaprak kategoriler (kök → alt kategori bilgisiyle)."""
    leaves = []
    for cat in _catalog()["cats"]:
        if not cat["children"] and cat["is_active"]:
            parent = cat["parent"]
            if parent is not None and parent["is_active"]:
                leaves.append(cat)
    return leaves


def cities():
    return _catalog()["cities"]


def districts_by_city():
    return _catalog()["districts"]


def city_by_id(city_id):
    for c in _catalog()["cities"]:
        if c["id"] == int(city_id or 0):
            return c
    return None


def count_listings_by_category():
    rows = query("SELECT category_id, COUNT(*) AS n FROM listings WHERE status='active' GROUP BY category_id")
    direct = {r["category_id"]: r["n"] for r in rows}
    result = {}
    for cat in _catalog()["cats"]:
        total, stack = 0, [cat["id"]]
        while stack:
            cid = stack.pop()
            total += direct.get(cid, 0)
            stack.extend(ch["id"] for ch in _catalog()["by_id"][cid]["children"])
        result[cat["id"]] = total
    return result


# ---------------------------------------------------------------------------
# İlan kartı sorgusu (kapak fotoğrafı, favori durumu ve kategori/konum adlarıyla)
# ---------------------------------------------------------------------------
CARD_SELECT = """
SELECT l.*, c.name AS category_name, ci.name AS city_name, d.name AS district_name,
       u.is_store, u.store_name, u.store_slug,
       EXISTS(SELECT 1 FROM favorites f WHERE f.listing_id = l.id AND f.user_id = ?) AS is_fav,
       (SELECT COUNT(*) FROM listing_images li WHERE li.listing_id = l.id) AS photo_count
FROM listings l
JOIN categories c ON c.id = l.category_id
JOIN cities ci ON ci.id = l.city_id
LEFT JOIN districts d ON d.id = l.district_id
JOIN users u ON u.id = l.user_id
"""


def card_query(where_sql="1=1", params=(), order_sql="COALESCE(l.bumped_at, l.created_at) DESC, l.id DESC",
               limit=12, offset=0, user_id=0):
    rows = query(
        f"{CARD_SELECT} WHERE {where_sql} ORDER BY {order_sql} LIMIT ? OFFSET ?",
        [user_id or 0, *params, limit, offset],
    )
    return attach_covers(rows)


# ---------------------------------------------------------------------------
# İlan kartları için kapak fotoğrafı ekleme
# ---------------------------------------------------------------------------
def attach_covers(rows):
    items = [dict(r) for r in rows]
    if not items:
        return items
    ids = [it["id"] for it in items]
    marks = ",".join("?" for _ in ids)
    covers = {}
    for img in query(
        f"SELECT listing_id, filename FROM listing_images WHERE listing_id IN ({marks}) ORDER BY sort_order, id",
        ids,
    ):
        covers.setdefault(img["listing_id"], img["filename"])
    for it in items:
        it["cover"] = covers.get(it["id"])
    return items
