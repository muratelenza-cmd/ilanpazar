"""Üyelik: kayıt, giriş, çıkış."""
import secrets

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from . import catalog, db
from .security import safe_next_url
from .utils import clean_text, normalize_phone, valid_email

bp = Blueprint("auth", __name__)


@bp.route("/kayit-ol", methods=["GET", "POST"])
def register():
    if g.user:
        return redirect(url_for("main.home"))
    form = {"name": "", "email": "", "phone": "", "city_id": "", "district_id": ""}
    errors = {}
    next_url = safe_next_url(request.values.get("next"))

    if request.method == "POST":
        form["name"] = " ".join(clean_text(request.form.get("name")).split())[:80]
        form["email"] = clean_text(request.form.get("email")).lower()[:120]
        form["phone"] = clean_text(request.form.get("phone"))[:30]
        form["city_id"] = request.form.get("city_id", "")
        form["district_id"] = request.form.get("district_id", "")
        password = request.form.get("password") or ""
        password2 = request.form.get("password2") or ""

        if len(form["name"]) < 3:
            errors["name"] = "Ad soyad en az 3 karakter olmalı."
        if not valid_email(form["email"]):
            errors["email"] = "Geçerli bir e-posta adresi girin."
        elif db.query_one("SELECT 1 FROM users WHERE email = ?", (form["email"],)):
            errors["email"] = "Bu e-posta adresiyle daha önce kayıt olunmuş."
        phone = None
        if form["phone"]:
            phone = normalize_phone(form["phone"])
            if not phone:
                errors["phone"] = "Telefon numarası 05XX XXX XX XX formatında olmalı."
        if len(password) < 6:
            errors["password"] = "Şifre en az 6 karakter olmalı."
        elif password != password2:
            errors["password2"] = "Şifreler birbiriyle eşleşmiyor."
        if not request.form.get("terms"):
            errors["terms"] = "Üyelik sözleşmesini kabul etmelisiniz."

        city_id = _valid_city(form["city_id"])
        district_id = _valid_district(city_id, form["district_id"])
        if form["city_id"] and not city_id:
            errors["city_id"] = "Geçersiz şehir seçimi."

        if not errors:
            uid = db.execute(
                """INSERT INTO users (name, email, password_hash, phone, city_id, district_id, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, datetime('now'))""",
                (form["name"], form["email"], generate_password_hash(password), phone, city_id, district_id),
            )
            session.clear()
            session["user_id"] = uid
            session["_csrf"] = secrets.token_urlsafe(32)
            flash(f"Hoş geldiniz {form['name']}! Üyeliğiniz oluşturuldu.", "success")
            return redirect(next_url or url_for("main.home"))

    return render_template("auth/register.html", form=form, errors=errors, cities=catalog.cities(),
                           districts_map=catalog.districts_by_city(), next_url=next_url)


@bp.route("/giris", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(url_for("main.home"))
    errors = {}
    email = ""
    next_url = safe_next_url(request.values.get("next"))

    if request.method == "POST":
        email = clean_text(request.form.get("email")).lower()[:120]
        password = request.form.get("password") or ""
        user = db.query_one("SELECT * FROM users WHERE email = ?", (email,))
        if not email or not password:
            errors["form"] = "E-posta ve şifrenizi girin."
        elif user is None or not check_password_hash(user["password_hash"], password):
            errors["form"] = "E-posta veya şifre hatalı."
        elif user["is_banned"]:
            errors["form"] = "Bu hesap askıya alınmıştır. Detay için destek ekibiyle iletişime geçin."
        else:
            session.clear()
            session["user_id"] = user["id"]
            session["_csrf"] = secrets.token_urlsafe(32)
            flash(f"Tekrar hoş geldiniz, {user['name']}!", "success")
            return redirect(next_url or url_for("main.home"))

    return render_template("auth/login.html", errors=errors, email=email, next_url=next_url)


@bp.route("/cikis", methods=["POST"])
def logout():
    session.clear()
    flash("Çıkış yaptınız. Görüşmek üzere!", "success")
    return redirect(url_for("main.home"))


def _valid_city(raw):
    try:
        city_id = int(raw)
    except (TypeError, ValueError):
        return None
    return city_id if catalog.city_by_id(city_id) else None


def _valid_district(city_id, raw):
    if not city_id:
        return None
    try:
        district_id = int(raw)
    except (TypeError, ValueError):
        return None
    valid = {d["id"] for d in catalog.districts_by_city().get(city_id, [])}
    return district_id if district_id in valid else None
