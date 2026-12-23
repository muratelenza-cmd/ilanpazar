# -*- coding: utf-8 -*-
"""İlanPazar uçtan uca testleri (Flask test client + geçici SQLite + geçici yükleme klasörü)."""
import io
import json
import re
import sqlite3
import sys
import zipfile
from pathlib import Path

import pytest
from PIL import Image
from werkzeug.security import check_password_hash, generate_password_hash

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app, db  # noqa: E402
from app.utils import fold  # noqa: E402

CSRF_FORM_RE = re.compile(r'name="_csrf" value="([^"]+)"')
CSRF_META_RE = re.compile(r'name="csrf-token" content="([^"]+)"')

PASSWORDS = {
    "admin": "admin1234",
    "demo": "demo1234",
    "other": "demo1234",
    "store": "store1234",
    "banned": "demo1234",
}
EMAILS = {
    "admin": "admin@test.local",
    "demo": "demo@test.local",
    "other": "other@test.local",
    "store": "magaza@test.local",
    "banned": "banned@test.local",
}
USER_IDS = {"admin": 1, "demo": 2, "other": 3, "store": 4, "banned": 5}


# ---------------------------------------------------------------------------
# Yardımcılar
# ---------------------------------------------------------------------------
def make_image(width=640, height=480, color=(40, 90, 170), fmt="JPEG"):
    buf = io.BytesIO()
    Image.new("RGB", (width, height), color).save(buf, fmt)
    buf.seek(0)
    return buf


def make_upload_files(upload_dir: Path, name: str):
    """Seed ilanları için büyük + küçük resim dosyaları üretir."""
    upload_dir.mkdir(parents=True, exist_ok=True)
    (upload_dir / f"l_{name}.jpg").write_bytes(make_image(1280, 960).getvalue())
    (upload_dir / f"t_{name}.jpg").write_bytes(make_image(480, 360).getvalue())


def form_csrf(client, path="/giris"):
    html = client.get(path).get_data(as_text=True)
    m = CSRF_FORM_RE.search(html) or CSRF_META_RE.search(html)
    assert m, f"CSRF belirteci bulunamadı: {path}"
    return m.group(1)


def meta_csrf(client, path="/"):
    html = client.get(path).get_data(as_text=True)
    m = CSRF_META_RE.search(html)
    assert m, "meta csrf bulunamadı"
    return m.group(1)


def login(client, who, password=None, next_url=None):
    token = form_csrf(client, "/giris")
    data = {"email": EMAILS[who], "password": password or PASSWORDS[who], "_csrf": token}
    if next_url:
        data["next"] = next_url
    return client.post("/giris", data=data)


def seed_database(app):
    """Şemayı kurar ve testlere uygun küçük, deterministik veri kümesini yazar."""
    db_path = app.config["DATABASE"]
    upload_dir = Path(app.config["UPLOAD_DIR"])
    db.init_db(db_path)

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        conn.executemany("INSERT INTO cities (id, name, slug) VALUES (?, ?, ?)", [
            (34, "İstanbul", "istanbul"), (6, "Ankara", "ankara"),
        ])
        conn.executemany("INSERT INTO districts (id, city_id, name, slug) VALUES (?, ?, ?, ?)", [
            (1, 34, "Kadıköy", "kadikoy"), (2, 34, "Beşiktaş", "besiktas"), (3, 6, "Çankaya", "cankaya"),
        ])
        conn.executemany(
            "INSERT INTO categories (id, parent_id, name, slug, icon, sort_order, is_active) VALUES (?, ?, ?, ?, ?, ?, ?)",
            [
                (1, None, "Vasıta", "vasita", "car", 10, 1),
                (2, 1, "Otomobil", "otomobil", None, 10, 1),
                (3, 1, "Motosiklet", "motosiklet", None, 20, 1),
                (4, None, "Emlak", "emlak", "home", 20, 1),
                (5, 4, "Daire", "daire", None, 10, 1),
                (6, None, "Pasif Kategori", "pasif-kategori", "tag", 90, 0),
                (7, 6, "Pasif Alt", "pasif-alt", None, 10, 1),
            ],
        )
        conn.executemany(
            """INSERT INTO category_attrs (id, category_id, key, label, type, options, unit, required, filterable, sort_order)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (1, 1, "yil", "Model Yılı", "number", None, None, 0, 1, 1),
                (2, 2, "vites", "Vites", "select", json.dumps(["Manuel", "Otomatik"], ensure_ascii=False),
                 None, 1, 1, 1),
                (3, 2, "km", "Kilometre", "number", None, "km", 0, 1, 2),
                (4, 5, "oda_sayisi", "Oda Sayısı", "select", json.dumps(["1+1", "2+1", "3+1"]), None, 1, 1, 1),
            ],
        )

        def add_user(uid, key, name, phone=None, city=None, district=None, **extra):
            cols = ["id", "name", "email", "password_hash", "phone", "city_id", "district_id",
                    "is_admin", "is_store", "is_banned", "created_at"]
            vals = [uid, name, EMAILS[key], generate_password_hash(PASSWORDS[key], method="pbkdf2:sha256:10000"),
                    phone, city, district, extra.get("is_admin", 0), extra.get("is_store", 0),
                    extra.get("is_banned", 0), "2026-01-01 09:00:00"]
            for col in ("store_name", "store_slug", "store_about", "store_phone", "store_logo", "store_banner"):
                if col in extra:
                    cols.append(col)
                    vals.append(extra[col])
            conn.execute(f"INSERT INTO users ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})", vals)

        add_user(1, "admin", "Site Yöneticisi", "0555 000 00 01", 34, 1, is_admin=1)
        add_user(2, "demo", "Demo Kullanıcı", "0532 111 22 33", 34, 1)
        add_user(3, "other", "Diğer Satıcı", "0532 418 27 63", 34, 1)
        add_user(4, "store", "Mağaza Sahibi", "0212 555 00 00", 34, 2, is_store=1, store_name="Test Mağaza",
                 store_slug="test-magaza", store_about="Yıllardır güvenilir alışverişin adresi.",
                 store_phone="0212 555 00 00")
        add_user(5, "banned", "Askıdaki Üye", None, 34, None, is_banned=1)

        make_upload_files(upload_dir, "seed1")
        make_upload_files(upload_dir, "seed4")

        def add_listing(lid, uid, cat, title, desc, price, city, district, status="active",
                        featured=0, urgent=0, views=0, created="2026-01-02 10:00:00"):
            conn.execute(
                """INSERT INTO listings (id, user_id, category_id, title, description, price, city_id, district_id,
                                         status, is_featured, is_urgent, views, search_text, created_at, updated_at, bumped_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (lid, uid, cat, title, desc, price, city, district, status, featured, urgent, views,
                 fold(title + " " + desc), created, created, created),
            )

        add_listing(1, 3, 2, "2021 BMW 320i M Sport", "Hatasız, bakımlı otomobil. Dizel değil, benzinli.",
                    950000, 34, 1, views=5, created="2026-01-05 10:00:00")
        add_listing(2, 3, 2, "2018 Renault Clio Icon", "Az kullanılmış otomobil, tüm bakımları zamanında yapıldı.",
                    450000, 6, 3, created="2026-01-04 10:00:00")
        add_listing(3, 3, 3, "Honda CB500F Motosiklet", "Temiz motosiklet, kazasız, bakımlı.",
                    250000, 34, 2, created="2026-01-03 10:00:00")
        add_listing(4, 4, 5, "Kadıköy Satılık Daire", "Deniz manzaralı geniş daire, site içerisinde.",
                    4500000, 34, 2, featured=1, views=12, created="2026-01-06 10:00:00")
        add_listing(5, 3, 2, "Yayında Olmayan İlan", "Bu ilan pasif durumda ve herkese görünmemeli.",
                    100000, 34, None, status="passive")
        add_listing(6, 5, 2, "Banlı Satıcı İlanı", "Bu ilan askıya alınmış satıcıya aittir.",
                    300000, 34, None)

        conn.executemany("INSERT INTO listing_images (id, listing_id, filename, sort_order) VALUES (?, ?, ?, ?)", [
            (1, 1, "l_seed1.jpg", 0), (2, 4, "l_seed4.jpg", 0),
        ])
        conn.executemany("INSERT INTO listing_attrs (listing_id, attr_key, value) VALUES (?, ?, ?)", [
            (1, "vites", "Otomatik"), (1, "km", "45000"), (1, "yil", "2021"),
            (2, "vites", "Manuel"), (2, "km", "90000"), (2, "yil", "2018"),
            (4, "oda_sayisi", "3+1"),
        ])
        conn.commit()
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Fixture'lar
# ---------------------------------------------------------------------------
@pytest.fixture()
def app(tmp_path):
    application = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "test.sqlite3"),
        "UPLOAD_DIR": str(tmp_path / "uploads"),
        "SECRET_KEY": "test-secret-key",
        "SERVER_NAME": None,
    })
    seed_database(application)
    return application


@pytest.fixture()
def client(app):
    return app.test_client()


def q(app, sql, params=()):
    with app.app_context():
        return db.query(sql, params)


def q1(app, sql, params=()):
    with app.app_context():
        return db.query_one(sql, params)


def scalar(app, sql, params=()):
    with app.app_context():
        return db.scalar(sql, params)


# ---------------------------------------------------------------------------
# 1. Genel sayfalar
# ---------------------------------------------------------------------------
def test_public_pages_render(client):
    for url in ["/", "/ara", "/ara?cat=1", "/ara?city=34&sort=price_asc", "/ilan/1", "/magazalar",
                "/magaza/test-magaza", "/yardim", "/giris", "/kayit-ol", "/api/ilceler/34"]:
        resp = client.get(url)
        assert resp.status_code == 200, url
    home = client.get("/").get_data(as_text=True)
    assert "İlanPazar" in home
    assert "2021 BMW 320i M Sport" in home
    assert "Banlı Satıcı İlanı" not in home          # banlı satıcının ilanı listelenmez
    assert "Yayında Olmayan İlan" not in home        # pasif ilan listelenmez


def test_404_and_error_pages(client):
    resp = client.get("/olmayan-sayfa")
    assert resp.status_code == 404
    body = resp.get_data(as_text=True)
    assert "Sayfa bulunamadı" in body
    assert client.get("/ilan/99999").status_code == 404
    assert client.get("/magaza/olmayan-magaza").status_code == 404
    assert client.get("/api/ilceler/9999").status_code == 404


# ---------------------------------------------------------------------------
# 2. Arama, filtreler, sıralama
# ---------------------------------------------------------------------------
def results(resp):
    """Arama sayfasının yalnızca sonuç bölümünü döndürür (filtre menüsü/çipler hariç)."""
    html = resp.get_data(as_text=True) if hasattr(resp, "get_data") else resp
    m = re.search(r'<section class="results">(.*?)</section>', html, re.S)
    assert m, "sonuç bölümü bulunamadı"
    return m.group(1)


def test_search_text_and_turkish_folding(client):
    html = results(client.get("/ara?q=bmw"))
    assert "2021 BMW 320i M Sport" in html and "Renault Clio" not in html

    # Büyük harf / Türkçe karakter farkı: "hatasız" -> "Hatasız", "CLİO" -> "Clio"
    html = results(client.get("/ara?q=HATASIZ"))
    assert "2021 BMW 320i M Sport" in html and "Renault Clio" not in html
    html = results(client.get("/ara?q=CLİO"))
    assert "2018 Renault Clio Icon" in html and "BMW" not in html

    # Birden fazla kelime AND ile aranır (başlık + açıklama metni)
    html = results(client.get("/ara?q=bmw+benzinli"))
    assert "2021 BMW 320i M Sport" in html
    html = results(client.get("/ara?q=bmw+clio"))
    assert "2021 BMW 320i M Sport" not in html and "Renault Clio" not in html

    # Pasif ve banlı satıcı ilanları kelimeyle de bulunmaz
    assert "Yayında Olmayan İlan" not in results(client.get("/ara?q=pasif"))
    assert "Banlı Satıcı İlanı" not in results(client.get("/ara?q=banlı"))


def test_search_category_location_and_price_filters(client):
    # Kök kategori alt kategorileri kapsar
    html = results(client.get("/ara?cat=1"))
    assert "BMW" in html and "Clio" in html and "Honda" in html and "Kadıköy Satılık Daire" not in html
    # Alt kategori yalnızca kendisini kapsar
    html = results(client.get("/ara?cat=2"))
    assert "BMW" in html and "Clio" in html and "Honda" not in html

    # İl / ilçe
    html = results(client.get("/ara?city=6"))
    assert "Clio" in html and "BMW" not in html
    html = results(client.get("/ara?city=34&district=2"))
    assert "Honda" in html and "Kadıköy Satılık Daire" in html and "BMW" not in html
    # Başka ile ait ilçe yok sayılır
    html = results(client.get("/ara?city=6&district=1"))
    assert "Clio" in html

    # Fiyat aralığı
    html = results(client.get("/ara?price_min=300000&price_max=1000000"))
    assert "BMW" in html and "Clio" in html and "Honda" not in html and "Daire" not in html

    # Kategori filtresi çipi ve sonuç sayısı
    html = results(client.get("/ara?cat=2"))
    assert "2</strong> ilan listeleniyor" in html
    assert "Otomobil" in html


def test_search_attribute_filters_and_sort(client):
    html = results(client.get("/ara?cat=2&attr_vites=Otomatik"))
    assert "BMW" in html and "Clio" not in html
    html = results(client.get("/ara?cat=2&attr_vites=Manuel"))
    assert "Clio" in html and "BMW" not in html

    html = results(client.get("/ara?cat=2&attr_km_min=50000"))
    assert "Clio" in html and "BMW" not in html
    html = results(client.get("/ara?cat=2&attr_km_max=50000"))
    assert "BMW" in html and "Clio" not in html
    html = results(client.get("/ara?cat=2&attr_km_min=40000&attr_km_max=60000"))
    assert "BMW" in html and "Clio" not in html

    # Üst kategoriden miras alınan sayısal özellik (yil) ile filtre + aralık çipi
    html = results(client.get("/ara?cat=2&attr_yil_min=2020"))
    assert "BMW" in html and "Clio" not in html
    assert "Model Yılı" in html

    # Geçersiz seçenek yok sayılır, hata vermez
    resp = client.get("/ara?cat=2&attr_vites=Uçan+Halı")
    assert resp.status_code == 200
    assert "Clio" in results(resp)

    # Sıralama: fiyat artan / azalan
    html = results(client.get("/ara?cat=2&sort=price_asc"))
    assert html.index("Renault Clio") < html.index("BMW 320i")
    html = results(client.get("/ara?cat=2&sort=price_desc"))
    assert html.index("BMW 320i") < html.index("Renault Clio")

    # Varsayılan sıralamada vitrin ilanı üstte
    html = results(client.get("/ara"))
    assert html.index("Kadıköy Satılık Daire") < html.index("2021 BMW 320i M Sport")


def test_search_saved_query_roundtrip(app, client):
    login(client, "demo")
    token = meta_csrf(client, "/ara?cat=2")
    resp = client.post("/hesabim/aramalar/kaydet", data={
        "_csrf": token, "name": "Ucuz Otomobil", "query": "cat=2&price_max=500000", "next": "/ara?cat=2",
    })
    assert resp.status_code == 302
    row = q1(app, "SELECT * FROM saved_searches WHERE user_id=2")
    assert row and row["name"] == "Ucuz Otomobil" and row["query"] == "cat=2&price_max=500000"
    html = client.get("/hesabim/aramalar").get_data(as_text=True)
    assert "Ucuz Otomobil" in html and "<strong>1</strong> ilan" in html
    # Kayıtlı aramayı aç -> Clio listelenir
    html = results(client.get("/ara?cat=2&price_max=500000"))
    assert "Clio" in html and "BMW" not in html
    # Aynı arama tekrar kaydedilmez
    client.post("/hesabim/aramalar/kaydet", data={
        "_csrf": token, "name": "Kopya", "query": "cat=2&price_max=500000", "next": "/ara",
    })
    assert scalar(app, "SELECT COUNT(*) FROM saved_searches WHERE user_id=2") == 1
    # Silme
    sid = row["id"]
    resp = client.post(f"/hesabim/aramalar/{sid}/sil", data={"_csrf": token})
    assert resp.status_code == 302
    assert scalar(app, "SELECT COUNT(*) FROM saved_searches WHERE user_id=2") == 0


# ---------------------------------------------------------------------------
# 3. İlan detayı, telefon, favori, şikayet
# ---------------------------------------------------------------------------
def test_listing_detail_shows_content_and_counts_view(app, client):
    resp = client.get("/ilan/1")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "2021 BMW 320i M Sport" in html
    assert "Diğer Satıcı" in html
    assert "Otomatik" in html and "Kilometre" in html and "45000" in html
    assert "Model Yılı" in html and "2021" in html
    assert "Telefonu Görmek İçin Giriş Yap" in html
    assert "Benzer İlanlar" in html and "Renault Clio" in html
    assert scalar(app, "SELECT views FROM listings WHERE id=1") == 6
    # Aynı oturumda ikinci görüntüleme sayacı artırmaz
    client.get("/ilan/1")
    assert scalar(app, "SELECT views FROM listings WHERE id=1") == 6

    # Pasif ilan herkese 404
    assert client.get("/ilan/5").status_code == 404


def test_phone_endpoint_requires_login_and_returns_phone(app, client):
    token = meta_csrf(client, "/")
    resp = client.post("/ilan/1/telefon", headers={"X-CSRF-Token": token, "X-Requested-With": "fetch"})
    assert resp.status_code == 401
    assert resp.get_json()["login"] is True

    login(client, "demo")
    token = meta_csrf(client, "/ilan/1")
    resp = client.post("/ilan/1/telefon", headers={"X-CSRF-Token": token, "X-Requested-With": "fetch"})
    assert resp.status_code == 200
    assert resp.get_json() == {"ok": True, "phone": "0532 418 27 63"}
    # Mağaza ilanında mağaza telefonu döner
    resp = client.post("/ilan/4/telefon", headers={"X-CSRF-Token": token, "X-Requested-With": "fetch"})
    assert resp.get_json()["phone"] == "0212 555 00 00"
    # Olmayan ilan
    resp = client.post("/ilan/999/telefon", headers={"X-CSRF-Token": token, "X-Requested-With": "fetch"})
    assert resp.status_code == 404


def test_favorite_toggle_json_flow(app, client):
    token = meta_csrf(client, "/")
    # Giriş yapmadan -> 401 + login işareti
    resp = client.post("/ilan/1/favori", headers={"X-CSRF-Token": token, "X-Requested-With": "fetch"})
    assert resp.status_code == 401
    assert resp.get_json()["login"] is True

    login(client, "demo")
    token = meta_csrf(client, "/ilan/1")
    resp = client.post("/ilan/1/favori", headers={"X-CSRF-Token": token, "X-Requested-With": "fetch"})
    data = resp.get_json()
    assert resp.status_code == 200 and data["ok"] is True and data["favorited"] is True and data["count"] == 1
    assert scalar(app, "SELECT COUNT(*) FROM favorites WHERE user_id=2 AND listing_id=1") == 1

    html = client.get("/hesabim/favoriler").get_data(as_text=True)
    assert "2021 BMW 320i M Sport" in html
    html = client.get("/ilan/1").get_data(as_text=True)
    assert "Favorilerde" in html

    # Tekrar tıklama favoriden çıkarır
    resp = client.post("/ilan/1/favori", headers={"X-CSRF-Token": token, "X-Requested-With": "fetch"})
    data = resp.get_json()
    assert data["favorited"] is False and data["count"] == 0
    assert scalar(app, "SELECT COUNT(*) FROM favorites WHERE user_id=2 AND listing_id=1") == 0
    assert "2021 BMW 320i M Sport" not in client.get("/hesabim/favoriler").get_data(as_text=True)

    # CSRF başlığı olmadan reddedilir
    resp = client.post("/ilan/1/favori", headers={"X-Requested-With": "fetch"})
    assert resp.status_code == 400
    # Olmayan ilan
    resp = client.post("/ilan/999/favori", headers={"X-CSRF-Token": token, "X-Requested-With": "fetch"})
    assert resp.status_code == 404


def test_report_listing_creates_single_open_report(app, client):
    login(client, "demo")
    token = meta_csrf(client, "/ilan/1")
    payload = {"_csrf": token, "reason": "Yanıltıcı bilgi", "note": "Fiyat açıklamayla uyuşmuyor."}
    resp = client.post("/ilan/1/sikayet", data=payload)
    assert resp.status_code == 302
    report = q1(app, "SELECT * FROM reports WHERE listing_id=1")
    assert report and report["status"] == "open" and report["reason"] == "Yanıltıcı bilgi"
    assert report["user_id"] == 2 and "uyuşmuyor" in report["note"]
    # İkinci şikayet yeni kayıt açmaz
    client.post("/ilan/1/sikayet", data=payload)
    assert scalar(app, "SELECT COUNT(*) FROM reports WHERE listing_id=1") == 1
    # Geçersiz neden kayıt açmaz
    client.post("/ilan/1/sikayet", data={"_csrf": token, "reason": "Uydurma"})
    assert scalar(app, "SELECT COUNT(*) FROM reports WHERE listing_id=1") == 1


# ---------------------------------------------------------------------------
# 4. Üyelik: kayıt, giriş, çıkış, ban, CSRF, yönlendirme
# ---------------------------------------------------------------------------
def test_register_login_logout_flow(app, client):
    token = form_csrf(client, "/kayit-ol")
    # Eksik/hatalı form
    resp = client.post("/kayit-ol", data={"_csrf": token, "name": "A", "email": "bozuk", "password": "123",
                                           "password2": "456", "phone": "123"})
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Ad soyad en az 3 karakter" in html
    assert "Geçerli bir e-posta" in html
    assert "Şifre en az 6 karakter" in html
    assert "Üyelik sözleşmesini kabul" in html
    assert scalar(app, "SELECT COUNT(*) FROM users WHERE email='bozuk'") == 0

    # Geçerli kayıt
    resp = client.post("/kayit-ol", data={
        "_csrf": token, "name": "Yeni Üye", "email": "Yeni@Example.com", "phone": "0532 999 88 77",
        "city_id": "34", "district_id": "2", "password": "sifre123", "password2": "sifre123", "terms": "1",
    })
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/")
    user = q1(app, "SELECT * FROM users WHERE email='yeni@example.com'")
    assert user and user["name"] == "Yeni Üye" and user["phone"] == "0532 999 88 77"
    assert user["city_id"] == 34 and user["district_id"] == 2 and user["is_admin"] == 0
    assert not user["password_hash"].startswith("sifre123")
    # Kayıt sonrası oturum açılmış olur
    assert client.get("/hesabim/").status_code == 200
    assert "Yeni Üye" in client.get("/hesabim/").get_data(as_text=True)

    # Aynı e-posta ile tekrar kayıt engellenir
    client.post("/cikis", data={"_csrf": meta_csrf(client, "/")})
    token = form_csrf(client, "/kayit-ol")
    resp = client.post("/kayit-ol", data={
        "_csrf": token, "name": "Kopya", "email": "yeni@example.com", "password": "sifre123",
        "password2": "sifre123", "terms": "1",
    })
    assert resp.status_code == 200 and "daha önce kayıt olunmuş" in resp.get_data(as_text=True)

    # Çıkış sonrası hesap sayfası girişe yönlendirir
    assert client.get("/hesabim/").status_code == 302

    # Hatalı şifre
    bad = login(client, "demo", password="yanlis")
    assert bad.status_code == 200 and "E-posta veya şifre hatalı" in bad.get_data(as_text=True)
    # Doğru giriş
    ok = login(client, "demo", next_url="/hesabim/favoriler")
    assert ok.status_code == 302 and ok.headers["Location"].endswith("/hesabim/favoriler")
    assert "Demo Kullanıcı" in client.get("/hesabim/").get_data(as_text=True)

    # Çıkış
    token = meta_csrf(client, "/")
    resp = client.post("/cikis", data={"_csrf": token})
    assert resp.status_code == 302
    assert client.get("/hesabim/").status_code == 302


def test_login_redirects_and_blocks_banned_user(app, client):
    # Askıya alınan hesap giriş yapamaz
    resp = login(client, "banned")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "askıya alınmıştır" in html
    assert client.get("/hesabim/").status_code == 302

    # Giriş gerektiren sayfalar next parametresiyle girişe yönlendirir
    resp = client.get("/ilan-ver")
    assert resp.status_code == 302
    assert "/giris" in resp.headers["Location"] and "next=" in resp.headers["Location"]
    resp = client.get("/admin/")
    assert resp.status_code == 302 and "/giris" in resp.headers["Location"]

    # Açık yönlendirme koruması: dış adresler yok sayılır
    ok = login(client, "demo", next_url="//evil.example/steal")
    assert ok.status_code == 302 and ok.headers["Location"].rstrip("/") in ("http://localhost", "")
    client.post("/cikis", data={"_csrf": meta_csrf(client, "/")})
    ok = login(client, "demo", next_url="https://evil.example/steal")
    assert ok.status_code == 302 and "evil" not in ok.headers["Location"]
    client.post("/cikis", data={"_csrf": meta_csrf(client, "/")})
    ok = login(client, "demo", next_url="/hesabim/ilanlar")
    assert ok.headers["Location"].endswith("/hesabim/ilanlar")

    # Askıya alınmış kullanıcının oturumu admin tarafından banlanınca düşer
    token = meta_csrf(client, "/")
    with app.app_context():
        db.execute("UPDATE users SET is_banned=1 WHERE id=2")
    resp = client.get("/hesabim/", follow_redirects=True)
    assert resp.status_code == 200
    assert "askıya alınmıştır" in resp.get_data(as_text=True)


def test_csrf_protection(client):
    # Belirteçsiz giriş
    resp = client.post("/giris", data={"email": EMAILS["demo"], "password": PASSWORDS["demo"]})
    assert resp.status_code == 400
    # Yanlış belirteç
    resp = client.post("/giris", data={"email": EMAILS["demo"], "password": PASSWORDS["demo"], "_csrf": "yanlis"})
    assert resp.status_code == 400
    # Belirteçsiz kayıt
    resp = client.post("/kayit-ol", data={"name": "X Y Z", "email": "x@y.com"})
    assert resp.status_code == 400
    # Belirteçsiz çıkış (oturum açıkken bile)
    login(client, "demo")
    resp = client.post("/cikis")
    assert resp.status_code == 400
    # Hata yanıtı JSON uçlarında JSON döner
    resp = client.post("/ilan/1/favori", headers={"X-Requested-With": "fetch"})
    assert resp.status_code == 400
    assert resp.get_json()["ok"] is False


# ---------------------------------------------------------------------------
# 5. İlan verme, düzenleme, sahiplik, durum, silme
# ---------------------------------------------------------------------------
def _create_payload(token, **over):
    data = {
        "_csrf": token, "title": "Ford Focus 1.5 TDCi Titanium", "price": "1.250.000",
        "description": "Bakımlı, tek elden kullanılmış otomobil. Tramer kaydı yoktur, lastikler yeni.",
        "city_id": "34", "district_id": "2", "attr_vites": "Manuel", "attr_km": "120000", "attr_yil": "2022",
    }
    data.update(over)
    return data


def test_create_listing_validation_and_photo_upload(app, client):
    # Giriş yapmadan ilan verilemez
    assert client.get("/ilan-ver").status_code == 302
    login(client, "demo")

    # Kategori seçici
    html = client.get("/ilan-ver").get_data(as_text=True)
    assert "Otomobil" in html and "Motosiklet" in html and "Daire" in html
    assert "Pasif Kategori" not in html
    # Kök veya alt kategorisi olan kategoriyle form açılmaz, seçiciye dönülür
    html = client.get("/ilan-ver?cat=1").get_data(as_text=True)
    assert "Hangi kategoride ilan vermek istiyorsun" in html
    assert client.get("/ilan-ver?cat=6").status_code == 200   # pasif kategori -> seçici

    html = client.get("/ilan-ver?cat=2").get_data(as_text=True)
    assert "Ford" not in html and "Vites" in html and "Kilometre" in html and "Model Yılı" in html
    token = CSRF_FORM_RE.search(html).group(1)

    # Hatalı form: fotoğraf yok, başlık kısa, fiyat bozuk, zorunlu özellik boş
    resp = client.post("/ilan-ver?cat=2", data=_create_payload(token, title="Kısa", price="abc", attr_vites=""))
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Başlık en az 5 karakter" in html
    assert "Geçerli bir fiyat" in html
    assert "Vites seçimi zorunlu" in html
    assert "en az 1 fotoğraf" in html
    assert scalar(app, "SELECT COUNT(*) FROM listings WHERE user_id=2") == 0

    # Geçersiz (çok küçük) fotoğraf
    resp = client.post("/ilan-ver?cat=2", data={
        **_create_payload(token), "photos": (make_image(100, 80), "kucuk.jpg"),
    }, content_type="multipart/form-data")
    assert resp.status_code == 200
    assert "çok küçük" in resp.get_data(as_text=True)
    assert scalar(app, "SELECT COUNT(*) FROM listings WHERE user_id=2") == 0

    # Geçerli ilan + 2 fotoğraf
    photos = [(make_image(800, 600, (200, 30, 30)), "on.jpg"), (make_image(600, 800, (30, 200, 30)), "arka.jpg")]
    resp = client.post("/ilan-ver?cat=2", data={**_create_payload(token), "photos": photos},
                       content_type="multipart/form-data")
    assert resp.status_code == 302, resp.get_data(as_text=True)[:2000]
    listing = q1(app, "SELECT * FROM listings WHERE user_id=2")
    assert listing is not None
    assert resp.headers["Location"].endswith(f"/ilan/{listing['id']}")
    assert listing["status"] == "active" and listing["price"] == 1250000
    assert listing["city_id"] == 34 and listing["district_id"] == 2
    assert listing["search_text"] == fold(listing["title"] + " " + listing["description"])
    assert "ford" in listing["search_text"] and "tdci" in listing["search_text"]

    attrs = {r["attr_key"]: r["value"] for r in q(app, "SELECT * FROM listing_attrs WHERE listing_id=?", (listing["id"],))}
    assert attrs == {"vites": "Manuel", "km": "120000", "yil": "2022"}

    images = q(app, "SELECT * FROM listing_images WHERE listing_id=? ORDER BY sort_order", (listing["id"],))
    assert len(images) == 2 and all(im["filename"].startswith("l_") for im in images)
    upload_dir = Path(app.config["UPLOAD_DIR"])
    for im in images:
        big = upload_dir / im["filename"]
        small = upload_dir / im["filename"].replace("l_", "t_", 1)
        assert big.exists() and small.exists()
        with Image.open(big) as img:
            assert img.size == (800, 600) or max(img.size) <= 1280
        with Image.open(small) as thumb:
            assert thumb.size == (480, 360)

    # Detay sayfası ve arama sonucu
    html = client.get(f"/ilan/{listing['id']}").get_data(as_text=True)
    assert "Ford Focus 1.5 TDCi Titanium" in html and "1.250.000 TL" in html and "Manuel" in html
    html = client.get("/ara?q=focus").get_data(as_text=True)
    assert "Ford Focus 1.5 TDCi Titanium" in html

    # Olmayan kategoriyle POST
    assert client.post("/ilan-ver?cat=999", data=_create_payload(token)).status_code == 400
    assert client.post("/ilan-ver?cat=1", data=_create_payload(token)).status_code == 400


def test_edit_listing_photos_and_ownership(app, client):
    login(client, "demo")
    token = meta_csrf(client, "/")
    photos = [(make_image(800, 600, (10, 20, 30)), "bir.jpg"), (make_image(800, 600, (40, 50, 60)), "iki.jpg")]
    resp = client.post("/ilan-ver?cat=2", data={**_create_payload(token), "photos": photos},
                       content_type="multipart/form-data")
    assert resp.status_code == 302
    lid = scalar(app, "SELECT id FROM listings WHERE user_id=2")
    imgs = q(app, "SELECT * FROM listing_images WHERE listing_id=? ORDER BY sort_order, id", (lid,))
    first, second = imgs[0], imgs[1]
    upload_dir = Path(app.config["UPLOAD_DIR"])

    # Düzenleme formu mevcut değerlerle gelir
    html = client.get(f"/ilan-duzenle/{lid}").get_data(as_text=True)
    assert "Ford Focus 1.5 TDCi Titanium" in html and "120000" in html and "Mevcut fotoğraflar" in html
    token = CSRF_FORM_RE.search(html).group(1)

    # İlk fotoğrafı kaldır, başlık ve fiyatı güncelle, yeni fotoğraf ekle
    resp = client.post(f"/ilan-duzenle/{lid}", data={
        **_create_payload(token, title="Ford Focus Titanium — Güncel", price="1190000", attr_vites="Otomatik"),
        "remove_photo": str(first["id"]),
        "photos": (make_image(800, 600, (90, 90, 90)), "uc.jpg"),
    }, content_type="multipart/form-data")
    assert resp.status_code == 302
    row = q1(app, "SELECT * FROM listings WHERE id=?", (lid,))
    assert row["title"] == "Ford Focus Titanium — Güncel" and row["price"] == 1190000
    assert "guncel" in row["search_text"]
    assert q1(app, "SELECT value FROM listing_attrs WHERE listing_id=? AND attr_key='vites'", (lid,))["value"] == "Otomatik"
    remaining = q(app, "SELECT * FROM listing_images WHERE listing_id=? ORDER BY sort_order, id", (lid,))
    assert len(remaining) == 2 and remaining[0]["id"] == second["id"]
    assert not (upload_dir / first["filename"]).exists()
    assert (upload_dir / remaining[0]["filename"]).exists()
    assert (upload_dir / remaining[1]["filename"]).exists()

    # Tüm fotoğraflar kaldırılıp yeni eklenmezse hata
    resp = client.post(f"/ilan-duzenle/{lid}", data={
        **_create_payload(token), "remove_photo": [str(r["id"]) for r in remaining],
    }, content_type="multipart/form-data")
    assert resp.status_code == 200 and "en az 1 fotoğraf kalmalıdır" in resp.get_data(as_text=True)

    # Sahiplik: demo başkasının ilanını düzenleyemez / silemez / durumunu değiştiremez / öne çıkaramaz
    assert client.get("/ilan-duzenle/1").status_code == 403
    assert client.post("/ilan-duzenle/1", data=_create_payload(token)).status_code == 403
    assert client.post("/ilan/1/durum", data={"_csrf": token, "status": "sold"}).status_code == 403
    assert client.post("/ilan/1/sil", data={"_csrf": token}).status_code == 403
    assert client.post("/ilan/1/one-cikar", data={"_csrf": token, "paket": "vitrin"}).status_code == 403
    assert q1(app, "SELECT status FROM listings WHERE id=1")["status"] == "active"
    assert q1(app, "SELECT is_featured FROM listings WHERE id=1")["is_featured"] == 0
    # Düzenleme formu için girişsiz erişim girişe yönlendirir
    client.post("/cikis", data={"_csrf": token})
    assert client.get(f"/ilan-duzenle/{lid}").status_code == 302


def test_status_promote_and_delete_flow(app, client):
    login(client, "demo")
    token = meta_csrf(client, "/")
    photos = [(make_image(800, 600), "a.jpg")]
    client.post("/ilan-ver?cat=2", data={**_create_payload(token), "photos": photos}, content_type="multipart/form-data")
    lid = scalar(app, "SELECT id FROM listings WHERE user_id=2")

    # Vitrin paketi
    resp = client.post(f"/ilan/{lid}/one-cikar", data={"_csrf": token, "paket": "vitrin", "next": "/hesabim/ilanlar"})
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/hesabim/ilanlar")
    assert q1(app, "SELECT is_featured FROM listings WHERE id=?", (lid,))["is_featured"] == 1
    # Acil paketi
    client.post(f"/ilan/{lid}/one-cikar", data={"_csrf": token, "paket": "acil"})
    row = q1(app, "SELECT is_featured, is_urgent FROM listings WHERE id=?", (lid,))
    assert row["is_urgent"] == 1 and row["is_featured"] == 1
    # Geçersiz paket
    assert client.post(f"/ilan/{lid}/one-cikar", data={"_csrf": token, "paket": "baska"}).status_code == 400
    # Vitrin ilanı ana sayfa vitrin bölümünde görünür
    assert "Ford Focus 1.5 TDCi Titanium" in client.get("/").get_data(as_text=True)

    # Satıldı işaretle -> herkese 404, sahibine görünür, tekrar passive geçersiz
    resp = client.post(f"/ilan/{lid}/durum", data={"_csrf": token, "status": "sold", "next": f"/ilan/{lid}"})
    assert resp.status_code == 302 and resp.headers["Location"].endswith(f"/ilan/{lid}")
    assert q1(app, "SELECT status FROM listings WHERE id=?", (lid,))["status"] == "sold"
    html = client.get(f"/ilan/{lid}").get_data(as_text=True)
    assert "Satıldı" in html and "yayında değil" in html.lower()
    assert "Ford Focus" not in client.get("/ara?q=focus").get_data(as_text=True)
    # Yayındayken öne çıkarılamaz
    resp = client.post(f"/ilan/{lid}/one-cikar", data={"_csrf": token, "paket": "vitrin"}, follow_redirects=True)
    assert "Yalnızca yayında olan ilanlar" in resp.get_data(as_text=True)
    # Satıldı -> pasif geçersiz; satıldı -> aktif geçerli
    client.post(f"/ilan/{lid}/durum", data={"_csrf": token, "status": "passive"})
    assert q1(app, "SELECT status FROM listings WHERE id=?", (lid,))["status"] == "sold"
    client.post(f"/ilan/{lid}/durum", data={"_csrf": token, "status": "active"})
    assert q1(app, "SELECT status FROM listings WHERE id=?", (lid,))["status"] == "active"
    assert "Ford Focus" in client.get("/ara?q=focus").get_data(as_text=True)
    # Yayından kaldır
    client.post(f"/ilan/{lid}/durum", data={"_csrf": token, "status": "passive"})
    assert q1(app, "SELECT status FROM listings WHERE id=?", (lid,))["status"] == "passive"
    assert client.get(f"/ilan/{lid}").status_code == 200   # sahibi görebilir
    # İlanlarım sayfası ve durum sekmeleri
    html = client.get("/hesabim/ilanlar?durum=passive").get_data(as_text=True)
    assert "Ford Focus 1.5 TDCi Titanium" in html
    html = client.get("/hesabim/ilanlar?durum=active").get_data(as_text=True)
    assert "Ford Focus 1.5 TDCi Titanium" not in html

    # Admin olmayan kullanıcı başkasının ilanını silemez; sahibi silebilir
    upload_dir = Path(app.config["UPLOAD_DIR"])
    img = q1(app, "SELECT filename FROM listing_images WHERE listing_id=?", (lid,))
    assert (upload_dir / img["filename"]).exists()
    resp = client.post(f"/ilan/{lid}/sil", data={"_csrf": token, "next": "/hesabim/ilanlar"})
    assert resp.status_code == 302
    assert q1(app, "SELECT id FROM listings WHERE id=?", (lid,)) is None
    assert scalar(app, "SELECT COUNT(*) FROM listing_images WHERE listing_id=?", (lid,)) == 0
    assert not (upload_dir / img["filename"]).exists()
    assert not (upload_dir / img["filename"].replace("l_", "t_", 1)).exists()

    # Başkasının ilanını silmek 403; olmayan ilan 404
    assert client.post("/ilan/1/sil", data={"_csrf": token}).status_code == 403
    assert client.post("/ilan/999/sil", data={"_csrf": token}).status_code == 404


# ---------------------------------------------------------------------------
# 6. Mesajlaşma
# ---------------------------------------------------------------------------
def test_messaging_flow_between_buyer_and_seller(app, client):
    # Girişsiz mesaj gönderilemez
    assert client.post("/ilan/1/mesaj", data={"body": "Merhaba"}).status_code == 400  # CSRF yok

    login(client, "demo")
    token = meta_csrf(client, "/ilan/1")
    # Kısa mesaj reddedilir
    resp = client.post("/ilan/1/mesaj", data={"_csrf": token, "body": "hey"})
    assert resp.status_code == 302 and scalar(app, "SELECT COUNT(*) FROM messages") == 0
    # Geçerli mesaj -> sohbete yönlendirir
    resp = client.post("/ilan/1/mesaj", data={"_csrf": token, "body": "Merhaba, araç hâlâ satılık mı?"})
    assert resp.status_code == 302 and "/hesabim/mesajlar/1/3" in resp.headers["Location"]
    msg = q1(app, "SELECT * FROM messages WHERE listing_id=1")
    assert msg["sender_id"] == 2 and msg["receiver_id"] == 3 and msg["read_at"] is None
    html = client.get("/hesabim/mesajlar/1/3").get_data(as_text=True)
    assert "Merhaba, araç hâlâ satılık mı?" in html and "Diğer Satıcı" in html
    # Mesajlarım listesi
    html = client.get("/hesabim/mesajlar").get_data(as_text=True)
    assert "Diğer Satıcı" in html and "2021 BMW 320i M Sport" in html
    # Kendi ilanına mesaj gönderilemez
    with app.app_context():
        db.execute(
            "INSERT INTO listings (id, user_id, category_id, title, description, price, city_id, status, search_text, created_at, updated_at) "
            "VALUES (60, 2, 2, 'Demo Kullanıcının İlanı', 'Kendi ilanıma mesaj gönderememeliyim.', 100000, 34, 'active', 'demo kullanicinin ilani', "
            "'2026-01-07 10:00:00', '2026-01-07 10:00:00')"
        )
    resp = client.post("/ilan/60/mesaj", data={"_csrf": token, "body": "Kendi ilanıma yazıyorum"})
    assert resp.status_code == 302 and scalar(app, "SELECT COUNT(*) FROM messages") == 1

    # Satıcı giriş yapar: okunmamış sayısı 1, sohbeti açınca okundu işaretlenir
    client.post("/cikis", data={"_csrf": meta_csrf(client, "/")})
    login(client, "other")
    html = client.get("/hesabim/").get_data(as_text=True)
    assert "1" in html and "Merhaba, araç hâlâ satılık mı?" in html
    assert scalar(app, "SELECT COUNT(*) FROM messages WHERE receiver_id=3 AND read_at IS NULL") == 1
    html = client.get("/hesabim/mesajlar/1/2").get_data(as_text=True)
    assert "Merhaba, araç hâlâ satılık mı?" in html
    assert scalar(app, "SELECT COUNT(*) FROM messages WHERE receiver_id=3 AND read_at IS NULL") == 0
    # Satıcı yanıt yazar
    token = meta_csrf(client, "/hesabim/mesajlar/1/2")
    resp = client.post("/hesabim/mesajlar/1/2", data={"_csrf": token, "body": "Merhaba, evet satılık. Yarın görebilirsiniz."})
    assert resp.status_code == 302
    html = client.get("/hesabim/mesajlar/1/2").get_data(as_text=True)
    assert "evet satılık" in html
    msgs = q(app, "SELECT * FROM messages WHERE listing_id=1 ORDER BY id")
    assert len(msgs) == 2 and msgs[1]["sender_id"] == 3 and msgs[1]["receiver_id"] == 2

    # Alıcı tarafında yeni mesaj okunmamış görünür, sohbeti açınca okunur
    client.post("/cikis", data={"_csrf": meta_csrf(client, "/")})
    login(client, "demo")
    assert scalar(app, "SELECT COUNT(*) FROM messages WHERE receiver_id=2 AND read_at IS NULL") == 1
    client.get("/hesabim/mesajlar/1/3")
    assert scalar(app, "SELECT COUNT(*) FROM messages WHERE receiver_id=2 AND read_at IS NULL") == 0
    # Boş mesaj gönderilmez
    token = meta_csrf(client, "/hesabim/mesajlar/1/3")
    client.post("/hesabim/mesajlar/1/3", data={"_csrf": token, "body": "   "})
    assert scalar(app, "SELECT COUNT(*) FROM messages WHERE listing_id=1") == 2
    # Askıya alınmış kullanıcıyla sohbet 404
    assert client.get("/hesabim/mesajlar/1/5").status_code == 404
    assert client.get("/hesabim/mesajlar/1/2").status_code == 404


# ---------------------------------------------------------------------------
# 7. Profil ve mağaza vitrini
# ---------------------------------------------------------------------------
def test_profile_update_and_password_change(app, client):
    login(client, "demo")
    token = meta_csrf(client, "/hesabim/profil")
    # Hatalı telefon
    resp = client.post("/hesabim/profil", data={
        "_csrf": token, "action": "account", "name": "Demo Kullanıcı", "phone": "12345", "city_id": "34", "district_id": "2",
    })
    assert resp.status_code == 200 and "Telefon numarası" in resp.get_data(as_text=True)
    # Geçerli güncelleme
    resp = client.post("/hesabim/profil", data={
        "_csrf": token, "action": "account", "name": "Demo Yeni Ad", "phone": "0533 123 45 67",
        "city_id": "6", "district_id": "3",
    })
    assert resp.status_code == 302
    row = q1(app, "SELECT * FROM users WHERE id=2")
    assert row["name"] == "Demo Yeni Ad" and row["phone"] == "0533 123 45 67"
    assert row["city_id"] == 6 and row["district_id"] == 3
    # Şehre uymayan ilçe reddedilir
    resp = client.post("/hesabim/profil", data={
        "_csrf": token, "action": "account", "name": "Demo Yeni Ad", "phone": "", "city_id": "6", "district_id": "1",
    })
    assert resp.status_code == 200 and "ilçe bu şehre ait değil" in resp.get_data(as_text=True)

    # Şifre değiştirme: yanlış mevcut şifre
    resp = client.post("/hesabim/profil", data={
        "_csrf": token, "action": "password", "current_password": "yanlis", "new_password": "yenisifre",
        "new_password2": "yenisifre",
    })
    assert resp.status_code == 200 and "Mevcut şifreniz hatalı" in resp.get_data(as_text=True)
    # Eşleşmeyen yeni şifre
    resp = client.post("/hesabim/profil", data={
        "_csrf": token, "action": "password", "current_password": "demo1234", "new_password": "yenisifre",
        "new_password2": "baska",
    })
    assert resp.status_code == 200 and "Yeni şifreler eşleşmiyor" in resp.get_data(as_text=True)
    # Geçerli değişiklik
    resp = client.post("/hesabim/profil", data={
        "_csrf": token, "action": "password", "current_password": "demo1234", "new_password": "yenisifre",
        "new_password2": "yenisifre",
    })
    assert resp.status_code == 302
    assert check_password_hash(q1(app, "SELECT password_hash FROM users WHERE id=2")["password_hash"], "yenisifre")
    client.post("/cikis", data={"_csrf": meta_csrf(client, "/")})
    assert login(client, "demo", password="demo1234").status_code == 200   # eski şifre artık geçersiz
    assert login(client, "demo", password="yenisifre").status_code == 302


def test_open_and_update_store_storefront(app, client):
    login(client, "demo")
    token = meta_csrf(client, "/hesabim/magaza")
    base = {
        "_csrf": token, "store_name": "Demo Bilişim", "store_phone": "0212 444 55 66",
        "store_about": "Yeni ve ikinci el bilgisayar, telefon ve aksesuarları satıyoruz.",
    }
    # Sözleşme onayı olmadan açılmaz
    resp = client.post("/hesabim/magaza", data=base)
    assert resp.status_code == 200 and "Mağaza sözleşmesini onaylamalısınız" in resp.get_data(as_text=True)
    # Kısa açıklama
    resp = client.post("/hesabim/magaza", data={**base, "store_about": "kısa", "store_terms": "1"})
    assert resp.status_code == 200 and "en az 20 karakter" in resp.get_data(as_text=True)
    # Geçerli açılış + logo + afiş
    resp = client.post("/hesabim/magaza", data={
        **base, "store_terms": "1",
        "logo": (make_image(500, 500, (20, 40, 80)), "logo.png"),
        "banner": (make_image(1400, 500, (240, 180, 20)), "banner.jpg"),
    }, content_type="multipart/form-data")
    assert resp.status_code == 302 and "/magaza/demo-bilisim" in resp.headers["Location"]
    row = q1(app, "SELECT * FROM users WHERE id=2")
    assert row["is_store"] == 1 and row["store_slug"] == "demo-bilisim" and row["store_phone"] == "0212 444 55 66"
    assert row["store_logo"].startswith("logo_") and row["store_banner"].startswith("banner_")
    upload_dir = Path(app.config["UPLOAD_DIR"])
    assert (upload_dir / row["store_logo"]).exists() and (upload_dir / row["store_banner"]).exists()
    with Image.open(upload_dir / row["store_logo"]) as im:
        assert im.size == (240, 240)
    with Image.open(upload_dir / row["store_banner"]) as im:
        assert im.size == (1200, 320)

    # Vitrin sayfası herkese açık
    html = client.get("/magaza/demo-bilisim").get_data(as_text=True)
    assert "Demo Bilişim" in html and "Yeni ve ikinci el bilgisayar" in html and "0212 444 55 66" in html
    assert "Demo Bilişim" in client.get("/magazalar").get_data(as_text=True)

    # Mağaza adı değişince slug korunur / benzersizlik denetlenir
    token = meta_csrf(client, "/hesabim/magaza")
    resp = client.post("/hesabim/magaza", data={
        **base, "store_name": "Test Mağaza",
    })
    assert resp.status_code == 200 and "Bu mağaza adı kullanılıyor" in resp.get_data(as_text=True)
    # Logo kaldırma
    resp = client.post("/hesabim/magaza", data={**base, "remove_logo": "1"})
    assert resp.status_code == 302
    row = q1(app, "SELECT * FROM users WHERE id=2")
    assert row["store_logo"] is None and row["store_banner"].startswith("banner_")

    # Mevcut mağaza (test-magaza) vitrini ve sayfalama
    html = client.get("/magaza/test-magaza").get_data(as_text=True)
    assert "Kadıköy Satılık Daire" in html and "Test Mağaza" in html
    # Sayfa aralığı dışındaki değerler hata vermez (son geçerli sayfaya çekilir)
    resp = client.get("/magaza/test-magaza?page=2")
    assert resp.status_code == 200 and "Kadıköy Satılık Daire" in resp.get_data(as_text=True)
    assert client.get("/magaza/test-magaza?page=abc").status_code == 200


# ---------------------------------------------------------------------------
# 8. Yönetim paneli
# ---------------------------------------------------------------------------
def test_admin_access_control(app, client):
    # Girişsiz -> login
    resp = client.get("/admin/")
    assert resp.status_code == 302 and "/giris" in resp.headers["Location"]
    # Normal kullanıcı -> 403
    login(client, "demo")
    assert client.get("/admin/").status_code == 403
    assert client.get("/admin/ilanlar").status_code == 403
    token = meta_csrf(client, "/")
    assert client.post("/admin/ilanlar/1/islem", data={"_csrf": token, "islem": "delete"}).status_code == 403
    assert client.post("/admin/kullanicilar/3/islem", data={"_csrf": token, "islem": "ban"}).status_code == 403
    assert client.post("/admin/kategoriler/ekle", data={"_csrf": token, "name": "X", "parent_id": "1"}).status_code == 403
    assert q1(app, "SELECT id FROM listings WHERE id=1") is not None


def test_admin_dashboard_and_listing_actions(app, client):
    login(client, "admin")
    for url in ["/admin/", "/admin/ilanlar", "/admin/ilanlar?durum=active&q=bmw", "/admin/ilanlar?durum=featured",
                "/admin/kullanicilar", "/admin/kullanicilar?rol=store", "/admin/sikayetler", "/admin/kategoriler"]:
        assert client.get(url).status_code == 200, url
    html = client.get("/admin/").get_data(as_text=True)
    assert "Yönetim Paneli" in html and "Son Eklenen İlanlar" in html
    token = meta_csrf(client, "/admin/ilanlar")

    def act(lid, islem):
        return client.post(f"/admin/ilanlar/{lid}/islem", data={"_csrf": token, "islem": islem, "next": "/admin/ilanlar"})

    # Vitrin / acil aç-kapa
    assert act(1, "feature_on").status_code == 302
    assert q1(app, "SELECT is_featured FROM listings WHERE id=1")["is_featured"] == 1
    act(1, "feature_off")
    assert q1(app, "SELECT is_featured FROM listings WHERE id=1")["is_featured"] == 0
    act(1, "urgent_on")
    assert q1(app, "SELECT is_urgent FROM listings WHERE id=1")["is_urgent"] == 1
    act(1, "urgent_off")
    assert q1(app, "SELECT is_urgent FROM listings WHERE id=1")["is_urgent"] == 0

    # Yayından kaldır -> arama ve halka açık detayda görünmez, admin görür
    act(1, "passive")
    assert q1(app, "SELECT status FROM listings WHERE id=1")["status"] == "passive"
    anon = app.test_client()
    assert "2021 BMW 320i M Sport" not in anon.get("/ara?q=bmw").get_data(as_text=True)
    assert anon.get("/ilan/1").status_code == 404
    assert client.get("/ilan/1").status_code == 200
    # Reddet
    act(1, "reject")
    assert q1(app, "SELECT status FROM listings WHERE id=1")["status"] == "rejected"
    # Yeniden yayına al
    act(1, "activate")
    row = q1(app, "SELECT status, is_featured FROM listings WHERE id=1")
    assert row["status"] == "active"
    assert "2021 BMW 320i M Sport" in anon.get("/ara?q=bmw").get_data(as_text=True)

    # Silme (fotoğraflı ilan 4) -> kayıt ve dosyalar gider
    upload_dir = Path(app.config["UPLOAD_DIR"])
    assert (upload_dir / "l_seed4.jpg").exists()
    act(4, "delete")
    assert q1(app, "SELECT id FROM listings WHERE id=4") is None
    assert not (upload_dir / "l_seed4.jpg").exists() and not (upload_dir / "t_seed4.jpg").exists()
    # Bilinmeyen işlem / olmayan ilan
    assert act(1, "bilinmeyen").status_code == 400
    assert act(999, "activate").status_code == 404

    # Admin başka kullanıcının ilanını düzenleyebilir
    html = client.get("/ilan-duzenle/1").get_data(as_text=True)
    assert "2021 BMW 320i M Sport" in html

    # Filtre sekmeleri sayıları
    html = client.get("/admin/ilanlar?durum=passive").get_data(as_text=True)
    assert "Yayında Olmayan İlan" in html


def test_admin_user_actions(app, client):
    login(client, "admin")
    token = meta_csrf(client, "/admin/kullanicilar")

    def act(uid, islem):
        return client.post(f"/admin/kullanicilar/{uid}/islem", data={"_csrf": token, "islem": islem, "next": "/admin/kullanicilar"})

    # Demo kullanıcısının ilanına başkası favori eklemiş olsun
    with app.app_context():
        db.execute("INSERT INTO listings (id, user_id, category_id, title, description, price, city_id, status, search_text, created_at, updated_at) VALUES (50, 2, 2, 'Demo İlanı', 'Demo ilanı açıklaması yeterince uzun.', 5000, 34, 'active', 'demo ilani', '2026-01-07 10:00:00', '2026-01-07 10:00:00')")
        db.execute("INSERT INTO favorites (user_id, listing_id, created_at) VALUES (3, 50, '2026-01-07 10:00:00')")
    assert act(2, "ban").status_code == 302
    assert q1(app, "SELECT is_banned FROM users WHERE id=2")["is_banned"] == 1
    assert scalar(app, "SELECT COUNT(*) FROM favorites WHERE listing_id=50") == 0
    # Banlı kullanıcının ilanı aramada görünmez
    assert "Demo İlanı" not in client.get("/ara?q=demo").get_data(as_text=True)
    # Askıyı kaldır
    act(2, "unban")
    assert q1(app, "SELECT is_banned FROM users WHERE id=2")["is_banned"] == 0
    assert "Demo İlanı" in client.get("/ara?q=demo").get_data(as_text=True)

    # Yönetici yap / yetkiyi al
    act(2, "make_admin")
    assert q1(app, "SELECT is_admin FROM users WHERE id=2")["is_admin"] == 1
    act(2, "remove_admin")
    assert q1(app, "SELECT is_admin FROM users WHERE id=2")["is_admin"] == 0

    # Kullanıcı arama (Türkçe karakter katlamalı: "magaza" -> "Mağaza") ve rol sekmeleri
    client.get("/admin/kullanicilar")   # bekleyen flash mesajlarını tüket
    html = client.get("/admin/kullanicilar?q=magaza").get_data(as_text=True)
    assert "Test Mağaza" in html and "Mağaza Sahibi" in html
    assert "Demo Kullanıcı" not in html
    html = client.get("/admin/kullanicilar?rol=banned").get_data(as_text=True)
    assert "Askıdaki Üye" in html
    html = client.get("/admin/kullanicilar?rol=store").get_data(as_text=True)
    assert "Test Mağaza" in html and "Demo Kullanıcı" not in html
    html = client.get("/admin/kullanicilar?rol=admin").get_data(as_text=True)
    assert "Site Yöneticisi" in html and "Demo Kullanıcı" not in html

    # Mağaza vitrinini kapat
    act(4, "store_close")
    assert q1(app, "SELECT is_store FROM users WHERE id=4")["is_store"] == 0
    assert client.get("/magaza/test-magaza").status_code == 404

    # Yönetici kendini askıya alamaz / yetkisini alamaz
    resp = client.post("/admin/kullanicilar/1/islem", data={"_csrf": token, "islem": "ban"}, follow_redirects=True)
    assert "Kendi hesabınız" in resp.get_data(as_text=True)
    assert q1(app, "SELECT is_admin, is_banned FROM users WHERE id=1")["is_admin"] == 1

    # Bilinmeyen işlem / kullanıcı
    assert act(3, "olmayan").status_code == 400
    assert act(999, "ban").status_code == 404


def test_admin_reports_and_categories(app, client):
    login(client, "demo")
    token = meta_csrf(client, "/ilan/1")
    client.post("/ilan/1/sikayet", data={"_csrf": token, "reason": "Yanıltıcı bilgi", "note": "Kontrol edilmeli."})
    client.post("/ilan/2/sikayet", data={"_csrf": token, "reason": "Diğer"})
    client.post("/ilan/3/sikayet", data={"_csrf": token, "reason": "Tekrarlanan ilan"})
    client.post("/cikis", data={"_csrf": meta_csrf(client, "/")})

    login(client, "admin")
    html = client.get("/admin/sikayetler").get_data(as_text=True)
    assert "Kontrol edilmeli." in html and "2021 BMW 320i M Sport" in html
    token = meta_csrf(client, "/admin/sikayetler")
    rep1 = q1(app, "SELECT id FROM reports WHERE listing_id=1")["id"]
    rep2 = q1(app, "SELECT id FROM reports WHERE listing_id=2")["id"]
    rep3 = q1(app, "SELECT id FROM reports WHERE listing_id=3")["id"]

    # 1) Uygun değil -> kapat, ilan yayında kalır
    client.post(f"/admin/sikayetler/{rep1}/islem", data={"_csrf": token, "islem": "resolve"})
    assert q1(app, "SELECT status FROM reports WHERE id=?", (rep1,))["status"] == "resolved"
    assert q1(app, "SELECT status FROM listings WHERE id=1")["status"] == "active"
    # 2) İlanı yayından kaldır -> ilan rejected, şikayet resolved
    client.post(f"/admin/sikayetler/{rep2}/islem", data={"_csrf": token, "islem": "remove_listing"})
    assert q1(app, "SELECT status FROM reports WHERE id=?", (rep2,))["status"] == "resolved"
    assert q1(app, "SELECT status FROM listings WHERE id=2")["status"] == "rejected"
    assert "2018 Renault Clio Icon" not in client.get("/ara?q=clio").get_data(as_text=True)
    # 3) İlanı sil
    client.post(f"/admin/sikayetler/{rep3}/islem", data={"_csrf": token, "islem": "delete_listing"})
    assert q1(app, "SELECT id FROM listings WHERE id=3") is None
    # İlan silinince ona bağlı şikayet kaydı da (ON DELETE CASCADE) silinir
    assert q1(app, "SELECT id FROM reports WHERE id=?", (rep3,)) is None
    assert scalar(app, "SELECT COUNT(*) FROM reports WHERE listing_id=3") == 0
    # Bilinmeyen işlem
    assert client.post(f"/admin/sikayetler/{rep1}/islem", data={"_csrf": token, "islem": "x"}).status_code == 400

    # Kategoriler
    html = client.get("/admin/kategoriler").get_data(as_text=True)
    token = meta_csrf(client, "/admin/kategoriler")
    # Alt kategori ekle (kök Vasıta altına)
    resp = client.post("/admin/kategoriler/ekle", data={"_csrf": token, "parent_id": "1", "name": "Kamyonet"})
    assert resp.status_code == 302
    new_cat = q1(app, "SELECT * FROM categories WHERE name='Kamyonet'")
    assert new_cat and new_cat["parent_id"] == 1 and new_cat["is_active"] == 1
    # Yeni kategori ilan verme seçicide görünür
    assert "Kamyonet" in client.get("/ilan-ver").get_data(as_text=True)
    # İlanı olan yaprak kategoriye (Daire=5) alt kategori eklenemez
    resp = client.post("/admin/kategoriler/ekle", data={"_csrf": token, "parent_id": "5", "name": "Müstakil"}, follow_redirects=True)
    assert "altına yeni kategori eklenemez" in resp.get_data(as_text=True)
    assert q1(app, "SELECT id FROM categories WHERE name='Müstakil'") is None
    # Çok kısa ad / geçersiz üst kategori
    client.post("/admin/kategoriler/ekle", data={"_csrf": token, "parent_id": "1", "name": "A"})
    client.post("/admin/kategoriler/ekle", data={"_csrf": token, "parent_id": "999", "name": "Uzun Ad"})
    assert q1(app, "SELECT id FROM categories WHERE name IN ('A', 'Uzun Ad')") is None

    # Kategori yayından kaldırma / yayına alma (alt kategori Motosiklet=3)
    client.post("/admin/kategoriler/3/durum", data={"_csrf": token}, follow_redirects=True)  # flash tüketilir
    assert q1(app, "SELECT is_active FROM categories WHERE id=3")["is_active"] == 0
    # Pasif alt kategori ilan verme seçicide ve arama filtrelerinde görünmez
    html = client.get("/ilan-ver").get_data(as_text=True)
    assert "Motosiklet" not in html
    assert "Motosiklet" not in client.get("/ara?cat=1").get_data(as_text=True)
    client.post("/admin/kategoriler/3/durum", data={"_csrf": token}, follow_redirects=True)
    assert q1(app, "SELECT is_active FROM categories WHERE id=3")["is_active"] == 1
    assert "Motosiklet" in client.get("/ilan-ver").get_data(as_text=True)
    assert client.post("/admin/kategoriler/999/durum", data={"_csrf": token}).status_code == 404


# ---------------------------------------------------------------------------
# 9. Ücretsiz sunucu dağıtımı: otomatik demo kurulumu (Render)
# ---------------------------------------------------------------------------
def test_extract_seed_images_skips_unsafe_or_non_image_names(tmp_path):
    from app.seed import extract_seed_images

    zip_path = tmp_path / "imgs.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("l_ok.jpg", b"ok-data")
        zf.writestr("../evil.jpg", b"bad")
        zf.writestr("sub/evil2.jpg", b"bad")
        zf.writestr("notes.txt", b"nope")

    upload_dir = tmp_path / "uploads"
    assert extract_seed_images(zip_path, upload_dir) == 1
    assert (upload_dir / "l_ok.jpg").read_bytes() == b"ok-data"
    assert not (upload_dir / "evil.jpg").exists()
    assert not (tmp_path / "evil.jpg").exists()
    assert not (upload_dir / "notes.txt").exists()


def test_ensure_demo_data_restores_missing_images_without_touching_db(app, tmp_path):
    from app.seed import ensure_demo_data, needs_seed

    db_path = app.config["DATABASE"]
    upload_dir = Path(app.config["UPLOAD_DIR"])
    assert needs_seed(db_path) is False
    # Veritabanına özel bir işaret koyup görselleri siliyoruz
    with app.app_context():
        db.execute("UPDATE listings SET views = 777 WHERE id = 1")
    for f in upload_dir.glob("*.jpg"):
        f.unlink()

    zip_path = tmp_path / "restore.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("l_seed1.jpg", b"restored")
    assert ensure_demo_data(db_path, upload_dir, images_zip=zip_path, verbose=False) is True
    assert (upload_dir / "l_seed1.jpg").read_bytes() == b"restored"
    # Veritabanı sıfırlanmadı
    assert q1(app, "SELECT views FROM listings WHERE id=1")["views"] == 777
    # Artık eksik yok -> tekrar çağrıldığında bir şey yapmaz
    assert ensure_demo_data(db_path, upload_dir, images_zip=zip_path, verbose=False) is False


def test_auto_seed_bootstraps_demo_data_on_empty_server(tmp_path):
    """Render gibi boş bir sunucuda AUTO_SEED: görseller paketten çıkar, veritabanı kurulur."""
    bootstrap_dir = ROOT / "bootstrap"
    if not (bootstrap_dir / "seed_images.zip").is_file():
        pytest.skip("bootstrap/seed_images.zip henüz üretilmemiş")

    auto_config = {
        "TESTING": True,
        "DATABASE": str(tmp_path / "auto.sqlite3"),
        "UPLOAD_DIR": str(tmp_path / "auto_uploads"),
        "SECRET_KEY": "test-secret-key",
        "SERVER_NAME": None,
        "AUTO_SEED": True,
        "BOOTSTRAP_DIR": str(bootstrap_dir),
    }
    auto_app = create_app(auto_config)
    assert len(list((tmp_path / "auto_uploads").glob("*.jpg"))) == 546
    with auto_app.app_context():
        assert db.scalar("SELECT COUNT(*) FROM listings") == 94
        assert db.scalar("SELECT COUNT(*) FROM users") == 17
        assert db.scalar("SELECT COUNT(*) FROM listing_images") == 269

    resp = auto_app.test_client().get("/")
    html = resp.get_data(as_text=True)
    assert resp.status_code == 200 and "Aradığın her şey" in html

    # Veri zaten hazırken ikinci açılış hiçbir şeyi sıfırlamaz
    with auto_app.app_context():
        db.execute("UPDATE listings SET views = 999 WHERE id = 1")
    again = create_app(auto_config)
    with again.app_context():
        assert db.scalar("SELECT views FROM listings WHERE id = 1") == 999
