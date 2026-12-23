"""Uygulama yapılandırması.

Marka adını / sloganı değiştirmek için sadece bu dosyayı düzenlemen yeterli.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# MARKA (yer tutucu isim -- değiştirmek için burayı düzenle)
# ---------------------------------------------------------------------------
SITE_NAME = os.environ.get("ILANPAZAR_SITE_NAME", "İlanPazar")
SITE_TAGLINE = "Türkiye'nin yeni ilan platformu"
SITE_DESCRIPTION = (
    "Vasıta, emlak, ikinci el alışveriş ve daha fazlası. "
    "Ücretsiz ilan ver, mağaza aç, milyonlarca alıcıya ulaş."
)
SUPPORT_EMAIL = "destek@ilanpazar.demo"

# ---------------------------------------------------------------------------
# Yollar
# ---------------------------------------------------------------------------
DATABASE = os.environ.get("ILANPAZAR_DB", str(BASE_DIR / "instance" / "ilanpazar.sqlite3"))
UPLOAD_DIR = BASE_DIR / "app" / "static" / "uploads"
SECRET_KEY_FILE = BASE_DIR / "instance" / "secret_key"

# ---------------------------------------------------------------------------
# Yükleme sınırları
# ---------------------------------------------------------------------------
MAX_LISTING_IMAGES = 8
MAX_IMAGE_BYTES = 6 * 1024 * 1024          # tek fotoğraf için üst sınır
MAX_CONTENT_LENGTH = 42 * 1024 * 1024      # istek gövdesi için üst sınır (8 fotoğraf)
MAX_STORE_IMAGE_BYTES = 3 * 1024 * 1024

# ---------------------------------------------------------------------------
# Demo paket fiyatları (TL) -- ödeme akışı temsilidir, gerçek tahsilat yapılmaz
# ---------------------------------------------------------------------------
PACKAGE_FEATURED_PRICE = 79.90   # Vitrin ilan (7 gün)
PACKAGE_URGENT_PRICE = 39.90     # Acil ilan (7 gün)
LISTINGS_PER_PAGE = 12

# ---------------------------------------------------------------------------
# Çalışma zamanı
# ---------------------------------------------------------------------------
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
HOST = os.environ.get("ILANPAZAR_HOST", "127.0.0.1")
PORT = int(os.environ.get("ILANPAZAR_PORT", "5000"))

# ---------------------------------------------------------------------------
# Ücretsiz sunucu dağıtımı (Render vb.)
# ILANPAZAR_AUTO_SEED=1 ise uygulama açılırken veritabanı / demo görselleri
# eksikse otomatik hazırlanır (ücretsiz planda disk her sıfırlandığında).
# ---------------------------------------------------------------------------
AUTO_SEED = os.environ.get("ILANPAZAR_AUTO_SEED", "").strip().lower() in ("1", "true", "yes", "on")
BOOTSTRAP_DIR = BASE_DIR / "bootstrap"                 # hazır demo görselleri (seed_images.zip)
