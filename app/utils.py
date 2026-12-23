"""Yardımcı fonksiyonlar: metin, tarih, fiyat, telefon ve fotoğraf işleme."""
import io
import re
import secrets
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

TR_TZ = timezone(timedelta(hours=3))  # Türkiye saati (yıl boyu UTC+3)

# ---------------------------------------------------------------------------
# Metin
# ---------------------------------------------------------------------------
_TR_MAP = str.maketrans({
    "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g", "ı": "i", "İ": "i", "I": "i",
    "ö": "o", "Ö": "o", "ş": "s", "Ş": "s", "ü": "u", "Ü": "u",
    "â": "a", "Â": "a", "î": "i", "Î": "i", "û": "u", "Û": "u",
})

# Arama için katlama: büyük/küçük ve Türkçe karakter farkını ortadan kaldırır
_FOLD_MAP = str.maketrans({
    "ç": "c", "Ç": "c", "ğ": "g", "Ğ": "g", "ı": "i", "İ": "i", "I": "i",
    "ö": "o", "Ö": "o", "ş": "s", "Ş": "s", "ü": "u", "Ü": "u",
    "â": "a", "Â": "a", "î": "i", "Î": "i", "û": "u", "Û": "u",
})


def fold(text: str) -> str:
    """Arama metnini sadeleştirir: 'İSTANBUL Şişli' -> 'istanbul sisli'."""
    return (text or "").translate(_FOLD_MAP).lower()


def slugify(text: str) -> str:
    text = (text or "").translate(_TR_MAP).lower()
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text or "kategori"


def clean_text(text: str) -> str:
    """Formdan gelen metni kırpar, fazla boşlukları ve kontrol karakterlerini temizler."""
    text = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = "".join(ch for ch in text if ch == "\n" or ch == "\t" or ord(ch) >= 32)
    return text.strip()


# ---------------------------------------------------------------------------
# Tarih / saat
# ---------------------------------------------------------------------------
def utc_now_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def utc_str(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def parse_utc(value: str) -> datetime:
    try:
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return datetime.now(timezone.utc)


def to_tr(value: str) -> datetime:
    return parse_utc(value).astimezone(TR_TZ)


def tr_date(value: str) -> str:
    return to_tr(value).strftime("%d.%m.%Y")


def tr_datetime(value: str) -> str:
    return to_tr(value).strftime("%d.%m.%Y %H:%M")


def time_ago(value: str) -> str:
    delta = (datetime.now(timezone.utc) - parse_utc(value)).total_seconds()
    if delta < 60:
        return "az önce"
    if delta < 3600:
        return f"{int(delta // 60)} dakika önce"
    if delta < 86400:
        return f"{int(delta // 3600)} saat önce"
    if delta < 7 * 86400:
        return f"{int(delta // 86400)} gün önce"
    return tr_date(value)


def tr_datetime_input(value: str) -> str:
    """datetime-local input değeri (Türkiye saati) döndürür."""
    return to_tr(value).strftime("%Y-%m-%dT%H:%M")


# ---------------------------------------------------------------------------
# Fiyat
# ---------------------------------------------------------------------------
def parse_price(raw) -> float:
    s = (raw or "").strip().replace(" ", "").replace("₺", "").replace("TL", "").replace("tl", "")
    if not s:
        raise ValueError("Fiyat gerekli")
    if "," in s:
        # 1.250.000,50 -> 1250000.50 (noktalar binlik, virgül ondalık)
        s = s.replace(".", "").replace(",", ".")
    elif "." in s:
        parts = s.split(".")
        if len(parts) > 2:
            # 1.250.000 -> 1250000 (tüm gruplar üç haneli binlik ayırıcıysa)
            if parts[0].isdigit() and all(p.isdigit() and len(p) == 3 for p in parts[1:]):
                s = "".join(parts)
        elif len(parts[1]) == 3 and parts[0].isdigit():
            # 1.250 -> 1250 (binlik ayırıcı); 1250.5 gibi ondalıklar korunur
            s = parts[0] + parts[1]
    try:
        value = float(s)
    except ValueError:
        raise ValueError("Fiyat sayı olmalı")
    if value != value or value < 0 or value > 10 ** 12:
        raise ValueError("Fiyat geçersiz")
    return round(value, 2)


def format_price(value) -> str:
    if value is None or value == "":
        return ""
    try:
        value = float(value)
    except (TypeError, ValueError):
        return str(value)
    if abs(value - round(value)) < 0.005:
        return f"{int(round(value)):,}".replace(",", ".") + " TL"
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " TL"


# ---------------------------------------------------------------------------
# Telefon / e-posta
# ---------------------------------------------------------------------------
def normalize_phone(raw):
    """'0532 418 27 63' -> '0532 418 27 63' ; geçersizse None."""
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("90") and len(digits) == 12:
        digits = "0" + digits[2:]
    if len(digits) == 10 and not digits.startswith("0"):
        digits = "0" + digits
    if len(digits) != 11 or not digits.startswith("0"):
        return None
    return f"{digits[0:4]} {digits[4:7]} {digits[7:9]} {digits[9:11]}"


def mask_phone(phone: str) -> str:
    return "••• ••• •• ••" if phone else ""


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email or "")) and len(email) <= 120


# ---------------------------------------------------------------------------
# Sayfalama
# ---------------------------------------------------------------------------
def paginate(total: int, page: int, per_page: int) -> dict:
    pages = max(1, (total + per_page - 1) // per_page)
    page = min(max(1, page), pages)
    return {
        "page": page,
        "pages": pages,
        "per_page": per_page,
        "total": total,
        "offset": (page - 1) * per_page,
        "has_prev": page > 1,
        "has_next": page < pages,
        "prev": page - 1,
        "next": page + 1,
        "numbers": list(range(max(1, page - 2), min(pages, page + 2) + 1)),
    }


# ---------------------------------------------------------------------------
# Fotoğraf işleme
# ---------------------------------------------------------------------------
class ImageError(ValueError):
    pass


def _open_image(data: bytes) -> Image.Image:
    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except (UnidentifiedImageError, OSError, ValueError):
        raise ImageError("Dosya geçerli bir fotoğraf değil (JPG, PNG veya WEBP yükleyin).")
    if img.format not in ("JPEG", "PNG", "WEBP"):
        raise ImageError("Sadece JPG, PNG ve WEBP formatları desteklenir.")
    if img.width < 200 or img.height < 150:
        raise ImageError("Fotoğraf çok küçük (en az 200×150 piksel olmalı).")
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        bg = Image.new("RGB", img.size, (255, 255, 255))
        bg.paste(img, mask=img.split()[-1])
        img = bg
    elif img.mode != "RGB":
        img = img.convert("RGB")
    return img


def _to_jpeg_bytes(img: Image.Image, quality: int) -> bytes:
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return buf.getvalue()


def save_listing_photo(file_storage, upload_dir: Path, max_bytes: int) -> str:
    """Yüklenen fotoğrafı doğrular, 1280×960'a sığdırır, 480×360 küçük resim üretir.

    Dönen değer: kaydedilen büyük fotoğrafın dosya adı (l_xxxxxxxx.jpg).
    """
    data = file_storage.stream.read(max_bytes + 1)
    if not data:
        raise ImageError("Boş dosya yüklenemez.")
    if len(data) > max_bytes:
        raise ImageError(f"Fotoğraf çok büyük (en fazla {max_bytes // (1024 * 1024)} MB).")
    img = _open_image(data)

    upload_dir = Path(upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(8)
    full_name = f"l_{token}.jpg"
    thumb_name = f"t_{token}.jpg"

    full = img.copy()
    full.thumbnail((1280, 960), Image.LANCZOS)
    (upload_dir / full_name).write_bytes(_to_jpeg_bytes(full, 86))

    thumb = ImageOps.fit(img, (480, 360), Image.LANCZOS, centering=(0.5, 0.5))
    (upload_dir / thumb_name).write_bytes(_to_jpeg_bytes(thumb, 82))
    return full_name


def save_store_image(file_storage, upload_dir: Path, kind: str, max_bytes: int) -> str:
    """Mağaza logosu (kare 240×240) veya afişi (1200×320) kaydeder."""
    data = file_storage.stream.read(max_bytes + 1)
    if not data:
        raise ImageError("Boş dosya yüklenemez.")
    if len(data) > max_bytes:
        raise ImageError(f"Görsel çok büyük (en fazla {max_bytes // (1024 * 1024)} MB).")
    # Logo/afiş için minimum boyut şartı aranmaz; sadece geçerli format kontrol edilir.
    try:
        raw = Image.open(io.BytesIO(data))
        raw.load()
    except (UnidentifiedImageError, OSError, ValueError):
        raise ImageError("Dosya geçerli bir fotoğraf değil (JPG, PNG veya WEBP yükleyin).")
    if raw.format not in ("JPEG", "PNG", "WEBP"):
        raise ImageError("Sadece JPG, PNG ve WEBP formatları desteklenir.")
    raw = ImageOps.exif_transpose(raw)
    if raw.mode in ("RGBA", "LA", "P"):
        raw = raw.convert("RGBA")
        bg = Image.new("RGB", raw.size, (255, 255, 255))
        bg.paste(raw, mask=raw.split()[-1])
        raw = bg
    elif raw.mode != "RGB":
        raw = raw.convert("RGB")

    upload_dir = Path(upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(8)
    if kind == "logo":
        name = f"logo_{token}.jpg"
        out = ImageOps.fit(raw, (240, 240), Image.LANCZOS)
        (upload_dir / name).write_bytes(_to_jpeg_bytes(out, 88))
    else:
        name = f"banner_{token}.jpg"
        out = ImageOps.fit(raw, (1200, 320), Image.LANCZOS)
        (upload_dir / name).write_bytes(_to_jpeg_bytes(out, 84))
    return name


def thumb_name(filename: str) -> str:
    return "t_" + filename[2:] if filename.startswith("l_") else filename


def delete_upload_files(upload_dir: Path, filenames) -> None:
    upload_dir = Path(upload_dir)
    for name in filenames:
        for candidate in {name, thumb_name(name)}:
            try:
                (upload_dir / candidate).unlink(missing_ok=True)
            except OSError:
                pass
