"""Oturum, CSRF ve yetki yardımcıları."""
import hmac
import secrets
from functools import wraps
from urllib.parse import urlparse

from flask import abort, flash, g, redirect, request, session, url_for


def csrf_token() -> str:
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def validate_csrf() -> None:
    token = request.form.get("_csrf") or request.headers.get("X-CSRF-Token") or ""
    expected = session.get("_csrf", "")
    if not expected or not token or not hmac.compare_digest(str(token), str(expected)):
        abort(400, description="Oturum doğrulaması başarısız oldu (CSRF). Sayfayı yenileyip tekrar deneyin.")


def safe_next_url(target):
    """Sadece site içi göreli adreslere yönlendirmeye izin verir (open redirect koruması)."""
    if not target:
        return None
    target = target.strip()
    if target.startswith("/") and not target.startswith("//") and "\\" not in target:
        return target
    parsed = urlparse(target)
    if parsed.scheme in ("http", "https") and parsed.netloc == request.host:
        return parsed.path + (("?" + parsed.query) if parsed.query else "")
    return None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            if request.method == "GET":
                flash("Bu sayfayı görmek için giriş yapmalısınız.", "info")
                return redirect(url_for("auth.login", next=request.full_path.rstrip("?")))
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.get("user") is None:
            flash("Yönetim paneli için giriş yapmalısınız.", "info")
            return redirect(url_for("auth.login", next=request.path))
        if not g.user["is_admin"]:
            abort(403)
        return view(*args, **kwargs)

    return wrapped
