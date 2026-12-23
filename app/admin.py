"""Yönetim paneli: istatistikler, ilan/kullanıcı/şikayet/kategori yönetimi."""
from pathlib import Path

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for

from . import catalog, db
from .security import safe_next_url
from .utils import clean_text, delete_upload_files, fold, slugify, utc_now_str

bp = Blueprint("admin", __name__, url_prefix="/admin")

LISTING_FILTERS = {
    "all": ("Tümü", "1=1"),
    "active": ("Yayında", "l.status = 'active'"),
    "passive": ("Yayından Kaldırılan", "l.status = 'passive'"),
    "sold": ("Satılan", "l.status = 'sold'"),
    "rejected": ("Reddedilen", "l.status = 'rejected'"),
    "featured": ("Vitrin", "l.is_featured = 1"),
    "urgent": ("Acil", "l.is_urgent = 1"),
}
USER_FILTERS = {
    "all": ("Tümü", "1=1"),
    "store": ("Mağazalar", "u.is_store = 1"),
    "individual": ("Bireysel", "u.is_store = 0 AND u.is_admin = 0"),
    "admin": ("Yöneticiler", "u.is_admin = 1"),
    "banned": ("Askıya Alınanlar", "u.is_banned = 1"),
}


@bp.before_request
def _guard():
    if g.get("user") is None:
        flash("Yönetim paneli için giriş yapmalısınız.", "info")
        return redirect(url_for("auth.login", next=request.path))
    if not g.user["is_admin"]:
        abort(403)


def _back(default_endpoint="admin.listings"):
    return safe_next_url(request.form.get("next")) or url_for(default_endpoint)


# ---------------------------------------------------------------------------
# Genel bakış
# ---------------------------------------------------------------------------
@bp.route("/")
def dashboard():
    stats = {
        "users": db.scalar("SELECT COUNT(*) FROM users") or 0,
        "stores": db.scalar("SELECT COUNT(*) FROM users WHERE is_store = 1") or 0,
        "banned": db.scalar("SELECT COUNT(*) FROM users WHERE is_banned = 1") or 0,
        "listings": db.scalar("SELECT COUNT(*) FROM listings") or 0,
        "active": db.scalar("SELECT COUNT(*) FROM listings WHERE status = 'active'") or 0,
        "featured": db.scalar("SELECT COUNT(*) FROM listings WHERE is_featured = 1 AND status = 'active'") or 0,
        "pending_reports": db.scalar("SELECT COUNT(*) FROM reports WHERE status = 'open'") or 0,
        "messages": db.scalar("SELECT COUNT(*) FROM messages") or 0,
        "views": db.scalar("SELECT COALESCE(SUM(views), 0) FROM listings") or 0,
        "new_week": db.scalar(
            "SELECT COUNT(*) FROM listings WHERE created_at >= datetime('now', '-7 days')") or 0,
    }
    latest_listings = db.query(
        """SELECT l.id, l.title, l.price, l.status, l.created_at, c.name AS category_name, u.name AS seller_name
           FROM listings l JOIN categories c ON c.id = l.category_id JOIN users u ON u.id = l.user_id
           ORDER BY l.created_at DESC, l.id DESC LIMIT 6"""
    )
    latest_users = db.query(
        "SELECT id, name, email, is_store, is_admin, is_banned, created_at FROM users ORDER BY created_at DESC, id DESC LIMIT 6"
    )
    top_categories = db.query(
        """SELECT c.name, COUNT(l.id) AS n FROM listings l JOIN categories c ON c.id = l.category_id
           WHERE l.status = 'active' GROUP BY c.id ORDER BY n DESC LIMIT 6"""
    )
    return render_template("admin/dashboard.html", stats=stats, latest_listings=latest_listings,
                           latest_users=latest_users, top_categories=top_categories)


# ---------------------------------------------------------------------------
# İlan yönetimi
# ---------------------------------------------------------------------------
@bp.route("/ilanlar")
def listings():
    durum = request.args.get("durum", "all")
    if durum not in LISTING_FILTERS:
        durum = "all"
    q = " ".join((request.args.get("q") or "").split())[:80]
    where = [LISTING_FILTERS[durum][1]]
    params = []
    if q:
        if q.isdigit():
            where.append("(l.id = ? OR FOLD(l.title) LIKE ?)")
            params.extend([int(q), f"%{fold(q)}%"])
        else:
            where.append("FOLD(l.title) LIKE ?")
            params.append(f"%{fold(q)}%")
    where_sql = " AND ".join(where)

    per_page = 20
    total = db.scalar(f"SELECT COUNT(*) FROM listings l WHERE {where_sql}", params) or 0
    pages = max(1, (total + per_page - 1) // per_page)
    page = min(max(1, request.args.get("page", type=int) or 1), pages)
    rows = db.query(
        f"""SELECT l.*, c.name AS category_name, u.name AS seller_name, u.is_store, u.store_name, ci.name AS city_name,
                   (SELECT COUNT(*) FROM favorites f WHERE f.listing_id = l.id) AS fav_count,
                   (SELECT filename FROM listing_images li WHERE li.listing_id = l.id ORDER BY sort_order, id LIMIT 1) AS cover
            FROM listings l
            JOIN categories c ON c.id = l.category_id
            JOIN users u ON u.id = l.user_id
            JOIN cities ci ON ci.id = l.city_id
            WHERE {where_sql} ORDER BY l.created_at DESC, l.id DESC LIMIT ? OFFSET ?""",
        [*params, per_page, (page - 1) * per_page],
    )
    # Filtre sekmeleri için sayılar
    counts = {key: db.scalar(f"SELECT COUNT(*) FROM listings l WHERE {flt[1]}") or 0
              for key, flt in LISTING_FILTERS.items()}
    pagination = {"page": page, "pages": pages, "total": total,
                  "numbers": list(range(max(1, page - 2), min(pages, page + 2) + 1)),
                  "has_prev": page > 1, "has_next": page < pages}
    return render_template("admin/listings.html", items=rows, durum=durum, q=q, filters=LISTING_FILTERS,
                           counts=counts, pagination=pagination)


@bp.route("/ilanlar/<int:listing_id>/islem", methods=["POST"])
def listing_action(listing_id):
    listing = db.query_one("SELECT * FROM listings WHERE id = ?", (listing_id,))
    if listing is None:
        abort(404)
    action = request.form.get("islem")
    now = utc_now_str()
    if action == "feature_on":
        db.execute("UPDATE listings SET is_featured = 1 WHERE id = ?", (listing_id,))
        flash(f"#{listing_id} numaralı ilan vitrine alındı.", "success")
    elif action == "feature_off":
        db.execute("UPDATE listings SET is_featured = 0 WHERE id = ?", (listing_id,))
        flash(f"#{listing_id} numaralı ilanın vitrin kaydı kaldırıldı.", "success")
    elif action == "urgent_on":
        db.execute("UPDATE listings SET is_urgent = 1 WHERE id = ?", (listing_id,))
        flash(f"#{listing_id} numaralı ilana 'Acil' rozeti eklendi.", "success")
    elif action == "urgent_off":
        db.execute("UPDATE listings SET is_urgent = 0 WHERE id = ?", (listing_id,))
        flash(f"#{listing_id} numaralı ilanın 'Acil' rozeti kaldırıldı.", "success")
    elif action == "passive":
        db.execute("UPDATE listings SET status = 'passive', updated_at = ? WHERE id = ?", (now, listing_id))
        flash(f"#{listing_id} numaralı ilan yayından kaldırıldı.", "success")
    elif action == "activate":
        db.execute("UPDATE listings SET status = 'active', updated_at = ? WHERE id = ?", (now, listing_id))
        flash(f"#{listing_id} numaralı ilan yayına alındı.", "success")
    elif action == "reject":
        db.execute("UPDATE listings SET status = 'rejected', updated_at = ? WHERE id = ?", (now, listing_id))
        flash(f"#{listing_id} numaralı ilan reddedildi (yayından kaldırıldı).", "success")
    elif action == "delete":
        images = db.query("SELECT filename FROM listing_images WHERE listing_id = ?", (listing_id,))
        db.execute("DELETE FROM listings WHERE id = ?", (listing_id,))
        delete_upload_files(Path(current_app.config["UPLOAD_DIR"]), [im["filename"] for im in images])
        flash(f"#{listing_id} numaralı ilan kalıcı olarak silindi.", "success")
    else:
        abort(400)
    return redirect(_back("admin.listings"))


# ---------------------------------------------------------------------------
# Kullanıcı yönetimi
# ---------------------------------------------------------------------------
@bp.route("/kullanicilar")
def users():
    rol = request.args.get("rol", "all")
    if rol not in USER_FILTERS:
        rol = "all"
    q = " ".join((request.args.get("q") or "").split())[:80]
    where = [USER_FILTERS[rol][1]]
    params = []
    if q:
        where.append("(FOLD(u.name) LIKE ? OR FOLD(u.email) LIKE ? OR FOLD(COALESCE(u.store_name, '')) LIKE ?)")
        like = f"%{fold(q)}%"
        params.extend([like, like, like])
    where_sql = " AND ".join(where)
    rows = db.query(
        f"""SELECT u.*, c.name AS city_name,
                   (SELECT COUNT(*) FROM listings l WHERE l.user_id = u.id) AS listing_count,
                   (SELECT COUNT(*) FROM favorites f JOIN listings l ON l.id = f.listing_id WHERE l.user_id = u.id) AS fav_count
            FROM users u LEFT JOIN cities c ON c.id = u.city_id
            WHERE {where_sql} ORDER BY u.created_at DESC, u.id DESC LIMIT 200""",
        params,
    )
    counts = {key: db.scalar(f"SELECT COUNT(*) FROM users u WHERE {flt[1]}") or 0 for key, flt in USER_FILTERS.items()}
    return render_template("admin/users.html", users=rows, rol=rol, q=q, filters=USER_FILTERS, counts=counts)


@bp.route("/kullanicilar/<int:user_id>/islem", methods=["POST"])
def user_action(user_id):
    target = db.query_one("SELECT * FROM users WHERE id = ?", (user_id,))
    if target is None:
        abort(404)
    action = request.form.get("islem")
    if user_id == g.user["id"] and action in ("ban", "unban", "make_admin", "remove_admin"):
        flash("Kendi hesabınız üzerinde bu işlemi yapamazsınız.", "error")
        return redirect(_back("admin.users"))
    name = target["store_name"] if target["is_store"] and target["store_name"] else target["name"]
    if action == "ban":
        db.execute("UPDATE users SET is_banned = 1 WHERE id = ?", (user_id,))
        db.execute("DELETE FROM favorites WHERE listing_id IN (SELECT id FROM listings WHERE user_id = ?)", (user_id,))
        flash(f"{name} askıya alındı; ilanları ve favorileri gizlendi.", "success")
    elif action == "unban":
        db.execute("UPDATE users SET is_banned = 0 WHERE id = ?", (user_id,))
        flash(f"{name} hesabının askıya alınması kaldırıldı.", "success")
    elif action == "make_admin":
        db.execute("UPDATE users SET is_admin = 1 WHERE id = ?", (user_id,))
        flash(f"{name} yönetici yapıldı.", "success")
    elif action == "remove_admin":
        db.execute("UPDATE users SET is_admin = 0 WHERE id = ?", (user_id,))
        flash(f"{name} için yönetici yetkisi kaldırıldı.", "success")
    elif action == "store_close":
        db.execute("UPDATE users SET is_store = 0 WHERE id = ?", (user_id,))
        flash(f"{name} mağaza vitrini kapatıldı.", "success")
    else:
        abort(400)
    return redirect(_back("admin.users"))


# ---------------------------------------------------------------------------
# Şikayetler
# ---------------------------------------------------------------------------
@bp.route("/sikayetler")
def reports():
    open_reports = db.query(
        """SELECT r.*, l.title AS listing_title, l.status AS listing_status, l.user_id AS seller_id,
                  ru.name AS reporter_name, su.name AS seller_name
           FROM reports r
           JOIN listings l ON l.id = r.listing_id
           LEFT JOIN users ru ON ru.id = r.user_id
           JOIN users su ON su.id = l.user_id
           WHERE r.status = 'open' ORDER BY r.created_at DESC, r.id DESC"""
    )
    closed_reports = db.query(
        """SELECT r.*, l.title AS listing_title, l.status AS listing_status, ru.name AS reporter_name
           FROM reports r JOIN listings l ON l.id = r.listing_id LEFT JOIN users ru ON ru.id = r.user_id
           WHERE r.status = 'resolved' ORDER BY r.id DESC LIMIT 20"""
    )
    return render_template("admin/reports.html", open_reports=open_reports, closed_reports=closed_reports)


@bp.route("/sikayetler/<int:report_id>/islem", methods=["POST"])
def report_action(report_id):
    report = db.query_one("SELECT * FROM reports WHERE id = ?", (report_id,))
    if report is None:
        abort(404)
    action = request.form.get("islem")
    if action == "resolve":
        db.execute("UPDATE reports SET status = 'resolved' WHERE id = ?", (report_id,))
        flash(f"#{report_id} numaralı şikayet 'uygun değil' olarak kapatıldı.", "success")
    elif action in ("remove_listing", "delete_listing"):
        db.execute("UPDATE reports SET status = 'resolved' WHERE id = ?", (report_id,))
        if action == "remove_listing":
            db.execute("UPDATE listings SET status = 'rejected', updated_at = ? WHERE id = ?",
                       (utc_now_str(), report["listing_id"]))
            flash(f"Şikayet haklı bulundu; ilan yayından kaldırıldı.", "success")
        else:
            images = db.query("SELECT filename FROM listing_images WHERE listing_id = ?", (report["listing_id"],))
            db.execute("DELETE FROM listings WHERE id = ?", (report["listing_id"],))
            delete_upload_files(Path(current_app.config["UPLOAD_DIR"]), [im["filename"] for im in images])
            flash("Şikayet haklı bulundu; ilan kalıcı olarak silindi.", "success")
    else:
        abort(400)
    return redirect(_back("admin.reports"))


# ---------------------------------------------------------------------------
# Kategoriler
# ---------------------------------------------------------------------------
@bp.route("/kategoriler", methods=["GET"])
def categories():
    counts = catalog.count_listings_by_category()
    direct = {r["category_id"]: r["n"] for r in
              db.query("SELECT category_id, COUNT(*) AS n FROM listings GROUP BY category_id")}
    attr_counts = {r["category_id"]: r["n"] for r in
                   db.query("SELECT category_id, COUNT(*) AS n FROM category_attrs GROUP BY category_id")}
    tree = [c for c in catalog.top_categories(active_only=False)]
    parents = []
    for root in tree:
        parents.append({"id": root["id"], "label": root["name"]})
        for ch in root["children"]:
            parents.append({"id": ch["id"], "label": f"{root['name']} → {ch['name']}"})
    return render_template("admin/categories.html", tree=tree, counts=counts, direct=direct,
                           attr_counts=attr_counts, parents=parents)


@bp.route("/kategoriler/ekle", methods=["POST"])
def category_add():
    name = " ".join(clean_text(request.form.get("name")).split())[:50]
    parent_id = request.form.get("parent_id", type=int)
    parent = catalog.get_category(parent_id) if parent_id else None
    if len(name) < 2:
        flash("Kategori adı en az 2 karakter olmalı.", "error")
        return redirect(url_for("admin.categories"))
    if parent is None:
        flash("Geçerli bir üst kategori seçin.", "error")
        return redirect(url_for("admin.categories"))
    base = slugify(name)
    slug, n = base, 2
    while db.query_one("SELECT 1 FROM categories WHERE slug = ?", (slug,)):
        slug = f"{base}-{n}"
        n += 1
    leaf_count = db.scalar("SELECT COUNT(*) FROM listings WHERE category_id = ?", (parent_id,)) or 0
    if parent["children"] or leaf_count == 0:
        # alt kategori eklemek ağacı bozmaz
        order = (db.scalar("SELECT MAX(sort_order) FROM categories WHERE parent_id = ?", (parent_id,)) or 0) + 10
        db.execute("INSERT INTO categories (parent_id, name, slug, sort_order) VALUES (?, ?, ?, ?)",
                   (parent_id, name, slug, order))
        flash(f"“{name}” kategorisi {parent['name']} altına eklendi. Not: Yeni kategorilere özellik tanımı eklenmez; "
              "ilan formunda yalnızca başlık, açıklama, fiyat ve konum sorulur.", "success")
    else:
        flash("Bu kategoriye ait ilanlar bulunduğu için altına yeni kategori eklenemez. Lütfen yaprak olmayan bir üst kategori seçin.", "error")
    return redirect(url_for("admin.categories"))


@bp.route("/kategoriler/<int:cat_id>/durum", methods=["POST"])
def category_toggle(cat_id):
    cat = catalog.get_category(cat_id)
    if cat is None:
        abort(404)
    new_value = 0 if cat["is_active"] else 1
    db.execute("UPDATE categories SET is_active = ? WHERE id = ?", (new_value, cat_id))
    flash(f"“{cat['name']}” kategorisi {'yayına alındı' if new_value else 'yayından kaldırıldı'}.", "success")
    return redirect(url_for("admin.categories"))
