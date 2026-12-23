"""İlanPazar -- Flask uygulama fabrikası.

Marka adı ve diğer ayarlar için kök dizindeki `config.py` dosyasına bakın.
"""
import os
import secrets
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.exceptions import HTTPException

import config
from . import catalog, db
from .security import csrf_token, validate_csrf
from .utils import format_price, normalize_phone, thumb_name, time_ago, tr_date, tr_datetime


def create_app(test_config=None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config)
    if test_config:
        app.config.update(test_config)

    # --- Oturum imzalama anahtarı (yoksa üretilip instance/secret_key'e yazılır) ---
    if not app.config.get("SECRET_KEY"):
        key = os.environ.get("SECRET_KEY")
        if not key:
            key_file = Path(app.config["SECRET_KEY_FILE"])
            if key_file.exists():
                key = key_file.read_text(encoding="utf-8").strip()
            if not key:
                key = secrets.token_hex(32)
                key_file.parent.mkdir(parents=True, exist_ok=True)
                key_file.write_text(key, encoding="utf-8")
        app.config["SECRET_KEY"] = key

    app.config["UPLOAD_DIR"] = str(app.config["UPLOAD_DIR"])
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    # --- Otomatik demo kurulumu (ILANPAZAR_AUTO_SEED=1; ör. Render'da ilk açılış) ---
    if app.config.get("AUTO_SEED"):
        from .seed import ensure_demo_data

        bootstrap_zip = Path(app.config["BOOTSTRAP_DIR"]) / "seed_images.zip"
        ensure_demo_data(app.config["DATABASE"], app.config["UPLOAD_DIR"], brand=app.config["SITE_NAME"],
                         images_zip=bootstrap_zip)

    db.init_app(app)

    # --- Blueprint'ler ---
    from .admin import bp as admin_bp
    from .account import bp as account_bp
    from .auth import bp as auth_bp
    from .listings import bp as listings_bp
    from .main import bp as main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(listings_bp)
    app.register_blueprint(account_bp)
    app.register_blueprint(admin_bp)

    # --- Jinja filtreleri ---
    app.jinja_env.filters["tl"] = format_price
    app.jinja_env.filters["timeago"] = time_ago
    app.jinja_env.filters["trdate"] = tr_date
    app.jinja_env.filters["trdatetime"] = tr_datetime
    app.jinja_env.filters["thumb"] = thumb_name

    # --- İstek öncesi: kullanıcıyı yükle + CSRF doğrula ---
    @app.before_request
    def before_request():
        g.user = None
        if request.endpoint == "static":
            return
        uid = session.get("user_id")
        if uid:
            user = db.query_one("SELECT * FROM users WHERE id = ?", (uid,))
            if user is None or user["is_banned"]:
                session.pop("user_id", None)
                if user is not None:
                    flash("Hesabınız askıya alınmıştır. Detay için bizimle iletişime geçin.", "error")
            else:
                g.user = user
        if request.method == "POST":
            validate_csrf()

    # --- Şablon yardımcıları ---
    @app.context_processor
    def inject_globals():
        user = g.get("user")
        unread = 0
        open_reports = 0
        fav_count = 0
        if user:
            unread = db.scalar("SELECT COUNT(*) FROM messages WHERE receiver_id=? AND read_at IS NULL", (user["id"],)) or 0
            fav_count = db.scalar("SELECT COUNT(*) FROM favorites WHERE user_id=?", (user["id"],)) or 0
            if user["is_admin"]:
                open_reports = db.scalar("SELECT COUNT(*) FROM reports WHERE status='open'") or 0
        return {
            "site": {
                "name": app.config["SITE_NAME"],
                "tagline": app.config["SITE_TAGLINE"],
                "description": app.config["SITE_DESCRIPTION"],
                "email": app.config["SUPPORT_EMAIL"],
            },
            "current_user": user,
            "csrf_token": csrf_token,
            "nav_categories": catalog.top_categories() if request.endpoint != "static" else [],
            "unread_count": unread,
            "fav_count": fav_count,
            "open_reports": open_reports,
            "current_year": datetime.now().year,
            "pack_featured_price": app.config["PACKAGE_FEATURED_PRICE"],
            "pack_urgent_price": app.config["PACKAGE_URGENT_PRICE"],
            "max_images": app.config["MAX_LISTING_IMAGES"],
        }

    def url_with(**overrides):
        """Mevcut sorgu parametrelerini koruyarak yeni URL üretir (page sıfırlanır)."""
        args = request.args.to_dict(flat=True)
        if "page" not in overrides:
            args.pop("page", None)
        for key, value in overrides.items():
            if value in (None, ""):
                args.pop(key, None)
            else:
                args[key] = value
        pairs = [(k, v) for k, v in args.items() if v not in (None, "")]
        qs = urlencode(pairs)
        return request.path + (("?" + qs) if qs else "")

    def url_toggle(key, value):
        current = request.args.get(key)
        return url_with(**{key: None if current == value else value})

    def url_without(*keys):
        return url_with(**{key: None for key in keys})

    def num(value):
        """Form alanlarında sayıyı kısa biçimde gösterir: 12.0 -> 12, 3.14 -> 3.14."""
        if value is None or value == "":
            return ""
        try:
            f = float(value)
        except (TypeError, ValueError):
            return value
        if f == int(f):
            return str(int(f))
        return ("%.4f" % f).rstrip("0").rstrip(".")

    app.jinja_env.globals.update(url_with=url_with, url_toggle=url_toggle, url_without=url_without, num=num)
    app.add_template_filter(normalize_phone, "phone_fmt")

    # --- Hata sayfaları ---
    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(413)
    def handle_http_error(error: HTTPException):
        if request.path.startswith("/api/") or request.headers.get("X-Requested-With") == "fetch":
            return {"ok": False, "error": error.description}, error.code or 400
        messages = {
            400: ("Geçersiz istek", "İstek doğrulanamadı. Lütfen sayfayı yenileyip tekrar deneyin."),
            403: ("Erişim reddedildi", "Bu sayfayı görüntüleme yetkiniz yok."),
            404: ("Sayfa bulunamadı", "Aradığınız sayfa kaldırılmış ya da hiç var olmamış olabilir."),
            413: ("Dosya çok büyük", "Yüklemeye çalıştığınız dosyalar izin verilen boyutu aşıyor."),
        }
        title, text = messages.get(error.code, ("Bir hata oluştu", "Beklenmeyen bir hata oluştu."))
        return render_template("error.html", code=error.code or 500, title=title, text=text), error.code or 500

    @app.errorhandler(500)
    def handle_500(error):
        return render_template("error.html", code=500, title="Sunucu hatası",
                               text="Beklenmeyen bir hata oluştu. Lütfen biraz sonra tekrar deneyin."), 500

    # --- Flask CLI komutları ---
    @app.cli.command("init-db")
    def cli_init_db():
        """Veritabanını boş şemayla oluşturur."""
        db.init_db(app.config["DATABASE"])
        print("Veritabanı oluşturuldu:", app.config["DATABASE"])

    @app.cli.command("seed")
    def cli_seed():
        """Demo verileri ve görselleri üretir."""
        from .seed import seed_database

        seed_database(app.config["DATABASE"], app.config["UPLOAD_DIR"], brand=app.config["SITE_NAME"])

    return app


# Flask CLI'nin `flask --app wsgi ...` dışında da keşfedebilmesi için
def _load_app():
    return create_app()
