"""Hesabım: panel, ilanlarım, favorilerim, mesajlar, kayıtlı aramalar, profil, mağaza."""
from pathlib import Path
from urllib.parse import unquote_plus

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from . import catalog, db
from .main import parse_search
from .security import login_required, safe_next_url
from .utils import (ImageError, clean_text, delete_upload_files, normalize_phone, save_store_image, slugify,
                    utc_now_str)

bp = Blueprint("account", __name__, url_prefix="/hesabim")


def _upload_dir() -> Path:
    return Path(current_app.config["UPLOAD_DIR"])


# ---------------------------------------------------------------------------
# Panel
# ---------------------------------------------------------------------------
@bp.route("/")
@login_required
def dashboard():
    me = g.user["id"]
    status_rows = db.query("SELECT status, COUNT(*) AS n FROM listings WHERE user_id = ? GROUP BY status", (me,))
    status_counts = {r["status"]: r["n"] for r in status_rows}
    totals = db.query_one(
        "SELECT COUNT(*) AS n, COALESCE(SUM(views), 0) AS views FROM listings WHERE user_id = ?", (me,)
    )
    fav_count = db.scalar("SELECT COUNT(*) FROM favorites WHERE user_id = ?", (me,)) or 0
    unread = db.scalar("SELECT COUNT(*) FROM messages WHERE receiver_id = ? AND read_at IS NULL", (me,)) or 0
    recent_listings = db.query(
        """SELECT l.*, (SELECT filename FROM listing_images li WHERE li.listing_id = l.id ORDER BY sort_order, id LIMIT 1) AS cover
           FROM listings l WHERE l.user_id = ? ORDER BY l.created_at DESC LIMIT 3""",
        (me,),
    )
    threads = _threads(me)[:3]
    return render_template(
        "account/dashboard.html", status_counts=status_counts, totals=totals, fav_count=fav_count,
        unread=unread, recent_listings=recent_listings, threads=threads,
    )


# ---------------------------------------------------------------------------
# İlanlarım
# ---------------------------------------------------------------------------
@bp.route("/ilanlar")
@login_required
def listings():
    me = g.user["id"]
    durum = request.args.get("durum", "all")
    if durum not in ("all", "active", "passive", "sold", "rejected"):
        durum = "all"
    where = "l.user_id = ?"
    params = [me]
    if durum != "all":
        where += " AND l.status = ?"
        params.append(durum)
    rows = db.query(
        f"""SELECT l.*, c.name AS category_name, ci.name AS city_name, d.name AS district_name,
                   (SELECT COUNT(*) FROM favorites f WHERE f.listing_id = l.id) AS fav_count
            FROM listings l
            JOIN categories c ON c.id = l.category_id
            JOIN cities ci ON ci.id = l.city_id
            LEFT JOIN districts d ON d.id = l.district_id
            WHERE {where} ORDER BY l.created_at DESC, l.id DESC""",
        params,
    )
    items = catalog.attach_covers(rows)
    counts = {"all": 0, "active": 0, "passive": 0, "sold": 0, "rejected": 0}
    for r in db.query("SELECT status, COUNT(*) AS n FROM listings WHERE user_id = ? GROUP BY status", (me,)):
        counts[r["status"]] = r["n"]
        counts["all"] += r["n"]
    return render_template("account/listings.html", items=items, durum=durum, counts=counts)


# ---------------------------------------------------------------------------
# Favorilerim
# ---------------------------------------------------------------------------
@bp.route("/favoriler")
@login_required
def favorites():
    me = g.user["id"]
    rows = db.query(
        """SELECT l.*, c.name AS category_name, ci.name AS city_name, d.name AS district_name,
                  u.is_store, u.store_name, u.store_slug, 1 AS is_fav,
                  (SELECT COUNT(*) FROM listing_images li WHERE li.listing_id = l.id) AS photo_count,
                  f.created_at AS favorited_at
           FROM favorites f
           JOIN listings l ON l.id = f.listing_id
           JOIN categories c ON c.id = l.category_id
           JOIN cities ci ON ci.id = l.city_id
           LEFT JOIN districts d ON d.id = l.district_id
           JOIN users u ON u.id = l.user_id
           WHERE f.user_id = ? ORDER BY f.created_at DESC, l.id DESC""",
        (me,),
    )
    items = catalog.attach_covers(rows)
    return render_template("account/favorites.html", items=items)


# ---------------------------------------------------------------------------
# Mesajlar
# ---------------------------------------------------------------------------
def _threads(me):
    rows = db.query(
        """SELECT t.listing_id, t.other_id, MAX(t.id) AS last_id,
                  SUM(CASE WHEN t.receiver_id = :me AND t.read_at IS NULL THEN 1 ELSE 0 END) AS unread
           FROM (SELECT m.*, CASE WHEN m.sender_id = :me THEN m.receiver_id ELSE m.sender_id END AS other_id
                 FROM messages m WHERE m.sender_id = :me OR m.receiver_id = :me) t
           GROUP BY t.listing_id, t.other_id
           ORDER BY last_id DESC""",
        {"me": me},
    )
    if not rows:
        return []
    last_ids = [r["last_id"] for r in rows]
    listing_ids = [r["listing_id"] for r in rows]
    other_ids = [r["other_id"] for r in rows]
    q_marks = lambda seq: ",".join("?" for _ in seq)
    last_msgs = {m["id"]: m for m in db.query(
        f"SELECT * FROM messages WHERE id IN ({q_marks(last_ids)})", last_ids)}
    listings_map = {l["id"]: l for l in db.query(
        f"""SELECT l.id, l.title, l.price, l.status, l.user_id, c.name AS category_name,
                   (SELECT filename FROM listing_images li WHERE li.listing_id = l.id ORDER BY sort_order, id LIMIT 1) AS cover
            FROM listings l JOIN categories c ON c.id = l.category_id WHERE l.id IN ({q_marks(listing_ids)})""",
        listing_ids)}
    users_map = {u["id"]: u for u in db.query(
        f"SELECT id, name, is_store, store_name, store_slug, store_logo FROM users WHERE id IN ({q_marks(other_ids)})",
        other_ids)}
    threads = []
    for r in rows:
        msg = last_msgs.get(r["last_id"])
        listing = listings_map.get(r["listing_id"])
        other = users_map.get(r["other_id"])
        if not msg or not listing or not other:
            continue
        threads.append({
            "listing_id": r["listing_id"], "other_id": r["other_id"], "unread": r["unread"],
            "last_body": msg["body"], "last_at": msg["created_at"], "last_from_me": msg["sender_id"] == me,
            "listing_title": listing["title"], "listing_price": listing["price"], "listing_status": listing["status"],
            "listing_cover": listing["cover"], "other_name": other["store_name"] if other["is_store"] and other["store_name"] else other["name"],
            "other_is_store": other["is_store"], "other_logo": other["store_logo"],
        })
    return threads


@bp.route("/mesajlar")
@login_required
def messages():
    return render_template("account/messages.html", threads=_threads(g.user["id"]))


@bp.route("/mesajlar/<int:listing_id>/<int:other_id>", methods=["GET", "POST"])
@login_required
def conversation(listing_id, other_id):
    me = g.user["id"]
    if other_id == me:
        abort(404)
    listing = db.query_one(
        """SELECT l.id, l.title, l.price, l.status, l.user_id, c.name AS category_name,
                  (SELECT filename FROM listing_images li WHERE li.listing_id = l.id ORDER BY sort_order, id LIMIT 1) AS cover
           FROM listings l JOIN categories c ON c.id = l.category_id WHERE l.id = ?""",
        (listing_id,),
    )
    other = db.query_one("SELECT id, name, is_store, store_name, store_slug, store_logo, is_banned FROM users WHERE id = ?",
                         (other_id,))
    if listing is None or other is None or other["is_banned"]:
        abort(404)

    if request.method == "POST":
        body = clean_text(request.form.get("body"))[:1500]
        if not body:
            flash("Mesaj içeriği boş olamaz.", "error")
        else:
            db.execute(
                "INSERT INTO messages (listing_id, sender_id, receiver_id, body, created_at) VALUES (?, ?, ?, ?, ?)",
                (listing_id, me, other_id, body, utc_now_str()),
            )
            return redirect(url_for("account.conversation", listing_id=listing_id, other_id=other_id))

    now = utc_now_str()
    db.execute(
        """UPDATE messages SET read_at = ? WHERE listing_id = ? AND sender_id = ? AND receiver_id = ?
           AND read_at IS NULL""",
        (now, listing_id, other_id, me),
    )
    msgs = db.query(
        """SELECT * FROM messages
           WHERE listing_id = ? AND ((sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?))
           ORDER BY id""",
        (listing_id, me, other_id, other_id, me),
    )
    other_name = other["store_name"] if other["is_store"] and other["store_name"] else other["name"]
    return render_template("account/conversation.html", listing=listing, other=other, messages=msgs,
                           other_name=other_name)


# ---------------------------------------------------------------------------
# Kayıtlı aramalar
# ---------------------------------------------------------------------------
@bp.route("/aramalar")
@login_required
def saved_searches():
    rows = db.query("SELECT * FROM saved_searches WHERE user_id = ? ORDER BY created_at DESC, id DESC", (g.user["id"],))
    items = []
    for r in rows:
        query = r["query"] or ""
        args = {}
        for pair in query.split("&"):
            if "=" in pair:
                key, value = pair.split("=", 1)
                args[unquote_plus(key)] = unquote_plus(value)
        try:
            filters = parse_search(args)
            count = db.scalar("SELECT COUNT(*) FROM listings l JOIN users u ON u.id = l.user_id WHERE " +
                              filters["where_sql"], filters["params"]) or 0
        except Exception:
            count = 0
        items.append({"id": r["id"], "name": r["name"], "url": url_for("main.search") + (("?" + query) if query else ""),
                      "count": count, "created_at": r["created_at"]})
    return render_template("account/saved_searches.html", items=items)


@bp.route("/aramalar/kaydet", methods=["POST"])
@login_required
def save_search():
    name = " ".join(clean_text(request.form.get("name")).split())[:80]
    query = clean_text(request.form.get("query"))[:500].lstrip("?")
    back = safe_next_url(request.form.get("next")) or url_for("main.search")
    if not query:
        flash("Kaydedilecek bir arama filtresi bulunamadı.", "info")
        return redirect(back)
    count = db.scalar("SELECT COUNT(*) FROM saved_searches WHERE user_id = ?", (g.user["id"],)) or 0
    if count >= 30:
        flash("En fazla 30 kayıtlı arama saklayabilirsiniz. Önce bazılarını silin.", "error")
        return redirect(url_for("account.saved_searches"))
    if db.query_one("SELECT 1 FROM saved_searches WHERE user_id = ? AND query = ?", (g.user["id"], query)):
        flash("Bu arama zaten kayıtlı.", "info")
        return redirect(back)
    if not name:
        name = "Aramam"
    db.execute("INSERT INTO saved_searches (user_id, name, query, created_at) VALUES (?, ?, ?, ?)",
               (g.user["id"], name, query, utc_now_str()))
    flash(f"“{name}” araması kaydedildi. Hesabım > Kayıtlı Aramalar bölümünden ulaşabilirsiniz.", "success")
    return redirect(url_for("account.saved_searches"))


@bp.route("/aramalar/<int:search_id>/sil", methods=["POST"])
@login_required
def delete_search(search_id):
    row = db.query_one("SELECT id FROM saved_searches WHERE id = ? AND user_id = ?", (search_id, g.user["id"]))
    if row is None:
        abort(404)
    db.execute("DELETE FROM saved_searches WHERE id = ?", (search_id,))
    flash("Kayıtlı arama silindi.", "success")
    return redirect(url_for("account.saved_searches"))


# ---------------------------------------------------------------------------
# Profil
# ---------------------------------------------------------------------------
@bp.route("/profil", methods=["GET", "POST"])
@login_required
def profile():
    user = dict(g.user)
    errors = {}
    if request.method == "POST":
        action = request.form.get("action")
        if action == "password":
            current = request.form.get("current_password") or ""
            new = request.form.get("new_password") or ""
            new2 = request.form.get("new_password2") or ""
            if not check_password_hash(user["password_hash"], current):
                errors["current_password"] = "Mevcut şifreniz hatalı."
            if len(new) < 6:
                errors["new_password"] = "Yeni şifre en az 6 karakter olmalı."
            elif new != new2:
                errors["new_password2"] = "Yeni şifreler eşleşmiyor."
            if not errors:
                db.execute("UPDATE users SET password_hash = ? WHERE id = ?",
                           (generate_password_hash(new), user["id"]))
                flash("Şifreniz güncellendi.", "success")
                return redirect(url_for("account.profile"))
            flash("Şifre değiştirilemedi. Lütfen hataları düzeltin.", "error")
        else:
            name = " ".join(clean_text(request.form.get("name")).split())[:80]
            phone_raw = clean_text(request.form.get("phone"))[:30]
            city_id = request.form.get("city_id", type=int)
            district_id = request.form.get("district_id", type=int)
            if len(name) < 3:
                errors["name"] = "Ad soyad en az 3 karakter olmalı."
            phone = None
            if phone_raw:
                phone = normalize_phone(phone_raw)
                if not phone:
                    errors["phone"] = "Telefon numarası 05XX XXX XX XX formatında olmalı."
            city = catalog.city_by_id(city_id) if city_id else None
            if city_id and not city:
                errors["city_id"] = "Geçersiz şehir seçimi."
            if district_id and city and district_id not in {d["id"] for d in catalog.districts_by_city().get(city["id"], [])}:
                errors["district_id"] = "Seçilen ilçe bu şehre ait değil."
                district_id = None
            user.update({"name": name, "phone": phone or "", "city_id": city_id or None, "district_id": district_id or None})
            if not errors:
                db.execute("UPDATE users SET name=?, phone=?, city_id=?, district_id=? WHERE id=?",
                           (name, phone, city["id"] if city else None, district_id, user["id"]))
                flash("Profil bilgileriniz güncellendi.", "success")
                return redirect(url_for("account.profile"))
            flash("Profil güncellenemedi. Lütfen hataları düzeltin.", "error")

    return render_template("account/profile.html", user=user, errors=errors, cities=catalog.cities(),
                           districts_map=catalog.districts_by_city())


# ---------------------------------------------------------------------------
# Mağaza vitrini
# ---------------------------------------------------------------------------
def _unique_store_slug(name, exclude_user_id=None):
    base = slugify(name)[:50] or "magaza"
    slug, n = base, 2
    while True:
        row = db.query_one("SELECT id FROM users WHERE store_slug = ?", (slug,))
        if row is None or row["id"] == exclude_user_id:
            return slug
        slug = f"{base}-{n}"
        n += 1


@bp.route("/magaza", methods=["GET", "POST"])
@login_required
def store():
    user = dict(g.user)
    errors = {}
    if request.method == "POST":
        store_name = " ".join(clean_text(request.form.get("store_name")).split())[:70]
        store_about = clean_text(request.form.get("store_about"))[:800]
        store_phone = normalize_phone(request.form.get("store_phone"))
        if len(store_name) < 3:
            errors["store_name"] = "Mağaza adı en az 3 karakter olmalı."
        elif db.query_one("SELECT 1 FROM users WHERE store_slug IS NOT NULL AND store_slug = ? AND id != ?",
                          (slugify(store_name), user["id"])):
            errors["store_name"] = "Bu mağaza adı kullanılıyor. Lütfen farklı bir ad seçin."
        if len(store_about) < 20:
            errors["store_about"] = "Mağaza açıklaması en az 20 karakter olmalı."
        if not store_phone:
            errors["store_phone"] = "Geçerli bir mağaza telefonu girin."
        terms = request.form.get("store_terms")
        if not user["is_store"] and not terms:
            errors["store_terms"] = "Mağaza sözleşmesini onaylamalısınız."

        upload_dir = _upload_dir()
        max_bytes = current_app.config["MAX_STORE_IMAGE_BYTES"]
        new_logo = new_banner = None
        logo_file = request.files.get("logo")
        banner_file = request.files.get("banner")
        if not errors:
            try:
                if logo_file and logo_file.filename:
                    new_logo = save_store_image(logo_file, upload_dir, "logo", max_bytes)
                if banner_file and banner_file.filename:
                    new_banner = save_store_image(banner_file, upload_dir, "banner", max_bytes)
            except ImageError as exc:
                errors["images"] = str(exc)

        if not errors:
            slug = _unique_store_slug(store_name, exclude_user_id=user["id"])
            logo = user["store_logo"]
            banner = user["store_banner"]
            old_files = []
            if request.form.get("remove_logo") and logo:
                old_files.append(logo)
                logo = None
            if request.form.get("remove_banner") and banner:
                old_files.append(banner)
                banner = None
            if new_logo:
                if logo:
                    old_files.append(logo)
                logo = new_logo
            if new_banner:
                if banner:
                    old_files.append(banner)
                banner = new_banner
            db.execute(
                """UPDATE users SET is_store = 1, store_name = ?, store_slug = ?, store_about = ?, store_phone = ?,
                                    store_logo = ?, store_banner = ? WHERE id = ?""",
                (store_name, slug, store_about, store_phone, logo, banner, user["id"]),
            )
            delete_upload_files(upload_dir, old_files)
            if not user["is_store"]:
                flash("Mağaza vitrininiz açıldı! Artık ilanlarınız mağaza sayfanızda listeleniyor.", "success")
            else:
                flash("Mağaza bilgileriniz güncellendi.", "success")
            return redirect(url_for("main.store_detail", slug=slug))

        flash("Mağaza bilgileri kaydedilemedi. Lütfen hataları düzeltin.", "error")
        user.update({"store_name": store_name, "store_about": store_about, "store_phone": request.form.get("store_phone", "")})

    return render_template("account/store.html", user=user, errors=errors)
