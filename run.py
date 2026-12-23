"""İlanPazar başlatıcı.

    python run.py            -> sunucuyu başlatır (gerekirse ilk kurulumda demo verileri üretir)
    python run.py seed       -> veritabanını sıfırlar ve demo verileri/görselleri yeniden üretir
    python run.py host 0.0.0.0 -> tüm ağ arayüzlerine açık başlatır (ortam değişkeni: ILANPAZAR_HOST)
"""
import os
import sys
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))


def main():
    args = sys.argv[1:]
    from app import create_app

    if args and args[0] == "host":
        os.environ["ILANPAZAR_HOST"] = "0.0.0.0"

    app = create_app()
    db_path = app.config["DATABASE"]

    if args and args[0] == "seed":
        from app.seed import seed_database

        result = seed_database(db_path, app.config["UPLOAD_DIR"], brand=app.config["SITE_NAME"])
        print("Demo verileri yeniden üretildi.")
        return 0 if not result["warnings"] else 1

    from app.seed import needs_seed, seed_database

    if needs_seed(db_path):
        print("İlk kurulum: demo verileri ve görseller üretiliyor...")
        seed_database(db_path, app.config["UPLOAD_DIR"], brand=app.config["SITE_NAME"])

    host = app.config["HOST"]
    port = app.config["PORT"]
    url = f"http://{'127.0.0.1' if host == '0.0.0.0' else host}:{port}/"
    print("\n" + "=" * 62)
    print(f"  {app.config['SITE_NAME']} çalışıyor  ->  {url}")
    print("  Demo hesaplar:  demo@ilanpazar.demo / demo1234")
    print("                  admin@ilanpazar.demo / admin1234")
    print("                  bogaz@ilanpazar.demo / store1234  (mağaza)")
    print("=" * 62 + "\n")
    if "--no-browser" not in args and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        try:
            webbrowser.open(url)
        except Exception:
            pass
    app.run(host=host, port=port, debug="--debug" in args)
    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
