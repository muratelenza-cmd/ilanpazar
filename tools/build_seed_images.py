"""Demo görsellerini önceden üretip bootstrap/seed_images.zip paketine koyar.

Ücretsiz sunucuda (Render) ilk açılışta görseller bu paketten saniyeler içinde çıkarılır;
veritabanı ise taze tarihlerle yeniden kurulur. Demo ilan/mağaza verileri değişince:

    .\\.venv\\Scripts\\python.exe tools\\build_seed_images.py

komutunu çalıştırıp oluşan bootstrap/seed_images.zip dosyasını commit etmen yeterli.
"""
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.seed import seed_database  # noqa: E402
from config import SITE_NAME  # noqa: E402

OUT_PATH = ROOT / "bootstrap" / "seed_images.zip"


def main() -> int:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ilanpazar_seed_") as tmp:
        tmp_path = Path(tmp)
        seed_database(tmp_path / "seed.sqlite3", tmp_path / "uploads", brand=SITE_NAME, verbose=False)
        images = sorted((tmp_path / "uploads").glob("*.jpg"))
        with zipfile.ZipFile(OUT_PATH, "w", compression=zipfile.ZIP_STORED) as zf:
            for image in images:
                zf.write(image, image.name)
    print(f"{OUT_PATH.relative_to(ROOT)} hazır: {len(images)} görsel, {OUT_PATH.stat().st_size / 1e6:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
