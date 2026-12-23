"""İlan işlemleri: ilan ver, düzenle, durum değiştir, sil, öne çıkar, mesaj gönder."""
from pathlib import Path

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for)

from . import catalog, db
from .security import login_required, safe_next_url
from .utils import (ImageError, clean_text, delete_upload_files, fold, format_price, parse_price,
                    save_listing_photo, utc_now_str)

bp = Blueprint("listings", __name__)


def _upload_dir() -> Path:
    return Path(current_app.config["UPLOAD_DIR"])


def _num_text(value) -> str:
    """1234.0 -> '1234', 7.5 -> '7.5' (bilimsel gösterim olmadan)."""
    try:
        num = float(value)
    except (TypeError, ValueError):
        return ""
    if num == int(num):
        return str(int(num))
    return ("%.4f" % num).rstrip("0").rstrip(".")


def _owned_listing(listing_id):
    listing = db.query_one("SELECT * FROM listings WHERE id = ?", (listing_id,))
    if listing is None:
        abort(404)
    if listing["user_id"] != g.user["id"]:
        abort(403)
    return listing


# ---------------------------------------------------------------------------
# Kategori seçimi
# ---------------------------------------------------------------------------
def _picker_tree():
    tree = []
    for root in catalog.top_categories():
        groups = []
        for ch in root["children"]:
            if ch["children"]:
                leaves = [c for c in ch["children"] if c["is_active"] and not c["children"]]
                if leaves:
                    groups.append({"label": ch["name"], "leaves": leaves})
            else:
                groups.append({"label": None, "leaves": [ch]})
        if groups:
            tree.append({"id": root["id"], "name": root["name"], "icon": root["icon"], "groups": groups})
    return tree


@bp.route("/ilan-ver", methods=["GET", "POST"])
@login_required
def create():
    cat_id = request.values.get("cat", type=int)
    cat = catalog.get_category(cat_id) if cat_id else None
    if cat is None or cat["children"] or not cat["is_active"] or not cat["parent"]:
        if request.method == "POST":
            abort(400)
        if cat_id:
            flash("İlan vermek için lütfen en alt kategorilerden birini seçin.", "info")
        return render_template("listing_category.html", tree=_picker_tree())

    cat = dict(cat)
    user = g.user
    values = {
        "title": "", "description": "", "price": "",
        "city_id": str(user["city_id"] or ""), "district_id": str(user["district_id"] or ""), "attrs": {},
    }
    errors = {}

    if request.method == "POST":
        data, errors, new_files = _validate(request.form, request.files.getlist("photos"), cat, 0)
        values = {
            "title": data["title"], "description": data["description"], "price": request.form.get("price", ""),
            "city_id": request.form.get("city_id", ""), "district_id": request.form.get("district_id", ""),
            "attrs": data["attrs"],
        }
        if not new_files and "photos" not in errors:
            errors["photos"] = "İlanınıza en az 1 fotoğraf eklemelisiniz."

        saved = []
        if not errors:
            errors, saved = _save_photos(new_files, errors)
        if not errors:
            now = utc_now_str()
            listing_id = db.execute(
                """INSERT INTO listings (user_id, category_id, title, description, price, city_id, district_id,
                                         status, search_text, created_at, updated_at, bumped_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 'active', ?, ?, ?, ?)""",
                (user["id"], cat["id"], data["title"], data["description"], data["price"], data["city_id"],
                 data["district_id"], fold(data["title"] + " " + data["description"]), now, now, now),
            )
            for order, filename in enumerate(saved):
                db.execute("INSERT INTO listing_images (listing_id, filename, sort_order) VALUES (?, ?, ?)",
                           (listing_id, filename, order))
            _save_attrs(listing_id, data["attrs"])
            flash("İlanınız yayınlandı! Öne çıkarmak isterseniz ilan detayındaki paketlere göz atabilirsiniz.", "success")
            return redirect(url_for("main.listing_detail", listing_id=listing_id))

        flash("İlan yayınlanamadı. Lütfen işaretli alanları düzeltin.", "error")

    return render_template(
        "listing_form.html", mode="create", cat=cat, path=cat["path"], attrs=catalog.attrs_for(cat["id"]),
        values=values, errors=errors, cities=catalog.cities(), districts_map=catalog.districts_by_city(),
        listing=None, images=[],
    )


# ---------------------------------------------------------------------------
# Düzenleme
# ---------------------------------------------------------------------------
@bp.route("/ilan-duzenle/<int:listing_id>", methods=["GET", "POST"])
@login_required
def edit(listing_id):
    listing = db.query_one("SELECT * FROM listings WHERE id = ?", (listing_id,))
    if listing is None:
        abort(404)
    if listing["user_id"] != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    listing = dict(listing)
    cat = dict(catalog.get_category(listing["category_id"]))
    images = db.query("SELECT * FROM listing_images WHERE listing_id = ? ORDER BY sort_order, id", (listing_id,))
    stored_attrs = {r["attr_key"]: r["value"] for r in
                    db.query("SELECT attr_key, value FROM listing_attrs WHERE listing_id = ?", (listing_id,))}
    values = {
        "title": listing["title"], "description": listing["description"], "price": _num_text(listing["price"]),
        "city_id": str(listing["city_id"] or ""), "district_id": str(listing["district_id"] or ""),
        "attrs": stored_attrs,
    }
    errors = {}

    if request.method == "POST":
        remove_ids = {int(x) for x in request.form.getlist("remove_photo") if str(x).isdigit()}
        remove_imgs = [im for im in images if im["id"] in remove_ids]
        keep_imgs = [im for im in images if im["id"] not in remove_ids]
        data, errors, new_files = _validate(request.form, request.files.getlist("photos"), cat, len(keep_imgs))
        values = {
            "title": data["title"], "description": data["description"], "price": request.form.get("price", ""),
            "city_id": request.form.get("city_id", ""), "district_id": request.form.get("district_id", ""),
            "attrs": data["attrs"],
        }
        if not keep_imgs and not new_files and "photos" not in errors:
            errors["photos"] = "İlanınızda en az 1 fotoğraf kalmalıdır."

        saved = []
        if not errors:
            errors, saved = _save_photos(new_files, errors)
        if not errors:
            db.execute(
                """UPDATE listings SET title=?, description=?, price=?, city_id=?, district_id=?, search_text=?,
                                        updated_at=? WHERE id=?""",
                (data["title"], data["description"], data["price"], data["city_id"], data["district_id"],
                 fold(data["title"] + " " + data["description"]), utc_now_str(), listing_id),
            )
            db.execute("DELETE FROM listing_attrs WHERE listing_id = ?", (listing_id,))
            _save_attrs(listing_id, data["attrs"])
            for im in remove_imgs:
                db.execute("DELETE FROM listing_images WHERE id = ?", (im["id"],))
            delete_upload_files(_upload_dir(), [im["filename"] for im in remove_imgs])
            next_order = max([im["sort_order"] for im in keep_imgs], default=-1) + 1
            for offset, filename in enumerate(saved):
                db.execute("INSERT INTO listing_images (listing_id, filename, sort_order) VALUES (?, ?, ?)",
                           (listing_id, filename, next_order + offset))
            flash("İlan bilgileri güncellendi.", "success")
            if listing["status"] == "active" or not g.user["is_admin"]:
                return redirect(url_for("main.listing_detail", listing_id=listing_id))
            return redirect(url_for("admin.listings"))

        flash("Değişiklikler kaydedilemedi. Lütfen işaretli alanları düzeltin.", "error")

    return render_template(
        "listing_form.html", mode="edit", cat=cat, path=cat["path"], attrs=catalog.attrs_for(cat["id"]),
        values=values, errors=errors, cities=catalog.cities(), districts_map=catalog.districts_by_city(),
        listing=listing, images=images,
    )


# ---------------------------------------------------------------------------
# Durum / silme / öne çıkarma
# ---------------------------------------------------------------------------
@bp.route("/ilan/<int:listing_id>/durum", methods=["POST"])
@login_required
def change_status(listing_id):
    listing = _owned_listing(listing_id)
    new_status = request.form.get("status")
    current = listing["status"]
    messages = {
        ("active", "sold"): ("İlanınız 'satıldı' olarak işaretlendi. Tebrikler!", "success"),
        ("active", "passive"): ("İlanınız yayından kaldırıldı. Dilediğiniz zaman yeniden yayınlayabilirsiniz.", "success"),
        ("passive", "active"): ("İlanınız yeniden yayında.", "success"),
        ("sold", "active"): ("İlanınız yeniden yayında.", "success"),
        ("rejected", "active"): ("İlanınız yeniden yayında.", "success"),
    }
    if (current, new_status) not in messages:
        flash("Bu işlem ilanın mevcut durumu için geçerli değil.", "error")
    else:
        now = utc_now_str()
        if new_status == "active":
            db.execute("UPDATE listings SET status=?, updated_at=?, bumped_at=? WHERE id=?", (new_status, now, now, listing_id))
        else:
            db.execute("UPDATE listings SET status=?, updated_at=? WHERE id=?", (new_status, now, listing_id))
        flash(*messages[(current, new_status)])
    return redirect(safe_next_url(request.form.get("next")) or url_for("account.listings"))


@bp.route("/ilan/<int:listing_id>/sil", methods=["POST"])
@login_required
def delete(listing_id):
    listing = db.query_one("SELECT * FROM listings WHERE id = ?", (listing_id,))
    if listing is None:
        abort(404)
    if listing["user_id"] != g.user["id"] and not g.user["is_admin"]:
        abort(403)
    images = db.query("SELECT filename FROM listing_images WHERE listing_id = ?", (listing_id,))
    db.execute("DELETE FROM listings WHERE id = ?", (listing_id,))
    delete_upload_files(_upload_dir(), [im["filename"] for im in images])
    flash("İlan kalıcı olarak silindi.", "success")
    return redirect(safe_next_url(request.form.get("next")) or
                    (url_for("admin.listings") if g.user["is_admin"] else url_for("account.listings")))


@bp.route("/ilan/<int:listing_id>/one-cikar", methods=["POST"])
@login_required
def promote(listing_id):
    listing = _owned_listing(listing_id)
    paket = request.form.get("paket")
    back = safe_next_url(request.form.get("next")) or (
        url_for("main.listing_detail", listing_id=listing_id) if listing["status"] == "active"
        else url_for("account.listings")
    )
    if listing["status"] != "active":
        flash("Yalnızca yayında olan ilanlar öne çıkarılabilir.", "error")
        return redirect(back)
    if paket == "vitrin":
        if listing["is_featured"]:
            flash("Bu ilan zaten vitrin ilanlar arasında.", "info")
        else:
            db.execute("UPDATE listings SET is_featured = 1 WHERE id = ?", (listing_id,))
            price = format_price(current_app.config["PACKAGE_FEATURED_PRICE"])
            flash(f"Vitrin paketi etkinleştirildi ({price}, 7 gün — demo ödeme alındı). "
                  "İlanınız artık öne çıkanlar arasında listeleniyor.", "success")
    elif paket == "acil":
        if listing["is_urgent"]:
            flash("Bu ilan zaten acil ilanlar arasında.", "info")
        else:
            db.execute("UPDATE listings SET is_urgent = 1 WHERE id = ?", (listing_id,))
            price = format_price(current_app.config["PACKAGE_URGENT_PRICE"])
            flash(f"Acil paketi etkinleştirildi ({price}, 7 gün — demo ödeme alındı). "
                  "İlanınız 'Acil' rozetiyle öne çıkıyor.", "success")
    else:
        abort(400)
    return redirect(back)


# ---------------------------------------------------------------------------
# İlan hakkında mesaj gönderme (detay sayfasındaki form)
# ---------------------------------------------------------------------------
@bp.route("/ilan/<int:listing_id>/mesaj", methods=["POST"])
@login_required
def send_message(listing_id):
    listing = db.query_one("SELECT id, user_id, status FROM listings WHERE id = ?", (listing_id,))
    if listing is None:
        abort(404)
    if listing["user_id"] == g.user["id"]:
        flash("Kendi ilanınıza mesaj gönderemezsiniz.", "error")
        return redirect(url_for("main.listing_detail", listing_id=listing_id))
    if listing["status"] != "active":
        flash("Bu ilan artık yayında olmadığı için mesaj gönderilemez.", "error")
        return redirect(url_for("main.listing_detail", listing_id=listing_id))
    body = clean_text(request.form.get("body"))[:1500]
    if len(body) < 5:
        flash("Mesajınız en az 5 karakter olmalı.", "error")
        return redirect(url_for("main.listing_detail", listing_id=listing_id) + "#mesaj")
    db.execute(
        "INSERT INTO messages (listing_id, sender_id, receiver_id, body, created_at) VALUES (?, ?, ?, ?, ?)",
        (listing_id, g.user["id"], listing["user_id"], body, utc_now_str()),
    )
    flash("Mesajınız gönderildi. Yanıtları Hesabım > Mesajlarım bölümünden takip edebilirsiniz.", "success")
    return redirect(url_for("account.conversation", listing_id=listing_id, other_id=listing["user_id"]))


# ---------------------------------------------------------------------------
# Doğrulama ve kayıt yardımcıları
# ---------------------------------------------------------------------------
def _validate(form, files, cat, existing_count):
    errors = {}
    data = {
        "title": " ".join(clean_text(form.get("title")).split()),
        "description": clean_text(form.get("description")),
        "price": None, "city_id": None, "district_id": None, "attrs": {},
    }
    if len(data["title"]) < 5:
        errors["title"] = "Başlık en az 5 karakter olmalı."
    elif len(data["title"]) > 90:
        errors["title"] = "Başlık en fazla 90 karakter olabilir."
    if len(data["description"]) < 20:
        errors["description"] = "Açıklama en az 20 karakter olmalı."
    elif len(data["description"]) > 4000:
        errors["description"] = "Açıklama en fazla 4000 karakter olabilir."

    try:
        price = parse_price(form.get("price"))
        if price < 1:
            errors["price"] = "Fiyat 0'dan büyük olmalı. Ücretsiz ilanlar için 1 yazabilirsiniz."
        else:
            data["price"] = price
    except ValueError:
        errors["price"] = "Geçerli bir fiyat girin (ör. 150000 veya 150.000)."

    city = None
    if form.get("city_id"):
        try:
            city = catalog.city_by_id(int(form.get("city_id")))
        except (TypeError, ValueError):
            city = None
    if city is None:
        errors["city_id"] = "Şehir seçmelisiniz."
    else:
        data["city_id"] = city["id"]
        if form.get("district_id"):
            try:
                district_id = int(form.get("district_id"))
            except (TypeError, ValueError):
                district_id = None
            valid = {d["id"] for d in catalog.districts_by_city().get(city["id"], [])}
            if district_id in valid:
                data["district_id"] = district_id
            else:
                errors["district_id"] = "Seçilen ilçe bu şehre ait değil."

    for attr in catalog.attrs_for(cat["id"]):
        field = f"attr_{attr['key']}"
        if attr["type"] == "select":
            value = (form.get(field) or "").strip()
            if value and value not in attr["options"]:
                errors[field] = f"{attr['label']} için geçerli bir seçenek seçin."
            elif not value and attr["required"]:
                errors[field] = f"{attr['label']} seçimi zorunlu."
            else:
                data["attrs"][attr["key"]] = value or None
        elif attr["type"] == "number":
            raw = (form.get(field) or "").strip().replace(",", ".")
            if raw == "":
                data["attrs"][attr["key"]] = None
                if attr["required"]:
                    errors[field] = f"{attr['label']} alanı zorunlu."
            else:
                try:
                    number = float(raw)
                    if number != number or number < 0 or number > 10 ** 9:
                        raise ValueError
                    data["attrs"][attr["key"]] = _num_text(number)
                except ValueError:
                    errors[field] = f"{attr['label']} için geçerli bir sayı girin."
        else:
            value = " ".join((form.get(field) or "").split())[:120]
            if attr["required"] and not value:
                errors[field] = f"{attr['label']} alanı zorunlu."
            data["attrs"][attr["key"]] = value or None

    new_files = [f for f in files if f and f.filename]
    max_images = current_app.config["MAX_LISTING_IMAGES"]
    if existing_count + len(new_files) > max_images:
        errors["photos"] = (f"En fazla {max_images} fotoğraf olabilir "
                            f"(mevcut {existing_count}, yeni {len(new_files)}).")
    return data, errors, new_files


def _save_photos(new_files, errors):
    """Yeni fotoğrafları kaydeder; hata olursa o ana kadar kaydedilenleri siler."""
    saved = []
    upload_dir = _upload_dir()
    max_bytes = current_app.config["MAX_IMAGE_BYTES"]
    for file_storage in new_files:
        try:
            saved.append(save_listing_photo(file_storage, upload_dir, max_bytes))
        except ImageError as exc:
            name = (file_storage.filename or "dosya")[:60]
            errors["photos"] = f"{name}: {exc}"
            delete_upload_files(upload_dir, saved)
            return errors, []
    return errors, saved


def _save_attrs(listing_id, attrs):
    for key, value in attrs.items():
        if value is not None and value != "":
            db.execute("INSERT INTO listing_attrs (listing_id, attr_key, value) VALUES (?, ?, ?)",
                       (listing_id, key, value))
