"""SQLite bağlantı ve sorgu yardımcıları."""
import sqlite3
from pathlib import Path

from flask import current_app, g

from .utils import fold

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def init_db(db_path: str) -> None:
    """Şemayı sıfırdan oluşturur (mevcut tabloları siler)."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        path = current_app.config["DATABASE"]
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        # Türkçe karakter/büyük-küçük harf duyarsız arama için SQL fonksiyonu:
        # FOLD(u.name) LIKE ?  (parametre de fold() ile katlanmalı)
        conn.create_function("FOLD", 1, fold, deterministic=True)
        g.db = conn
    return g.db


def close_db(exc=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql: str, params=()) -> list[sqlite3.Row]:
    return get_db().execute(sql, params).fetchall()


def query_one(sql: str, params=()):
    return get_db().execute(sql, params).fetchone()


def scalar(sql: str, params=()):
    row = get_db().execute(sql, params).fetchone()
    return row[0] if row else None


def execute(sql: str, params=()) -> int:
    """INSERT/UPDATE/DELETE çalıştırır, commit eder; lastrowid döndürür."""
    db = get_db()
    with db:
        cur = db.execute(sql, params)
    return cur.lastrowid


def execute_many(sql: str, seq) -> None:
    db = get_db()
    with db:
        db.executemany(sql, seq)


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
