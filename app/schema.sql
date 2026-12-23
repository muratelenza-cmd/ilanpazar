-- İlanPazar veritabanı şeması (SQLite)
-- init_db() bu dosyayı çalıştırır; tablolar önce silinip yeniden oluşturulur.

PRAGMA foreign_keys = OFF;

DROP TABLE IF EXISTS saved_searches;
DROP TABLE IF EXISTS reports;
DROP TABLE IF EXISTS messages;
DROP TABLE IF EXISTS favorites;
DROP TABLE IF EXISTS listing_attrs;
DROP TABLE IF EXISTS listing_images;
DROP TABLE IF EXISTS listings;
DROP TABLE IF EXISTS category_attrs;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS districts;
DROP TABLE IF EXISTS cities;

PRAGMA foreign_keys = ON;

-- ---------------------------------------------------------------------------
-- Konum
-- ---------------------------------------------------------------------------
CREATE TABLE cities (
    id      INTEGER PRIMARY KEY,
    name    TEXT NOT NULL,
    slug    TEXT NOT NULL UNIQUE
);

CREATE TABLE districts (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id INTEGER NOT NULL REFERENCES cities(id) ON DELETE CASCADE,
    name    TEXT NOT NULL,
    slug    TEXT NOT NULL
);
CREATE INDEX idx_districts_city ON districts(city_id);

-- ---------------------------------------------------------------------------
-- Kullanıcılar (bireysel + mağaza + yönetici aynı tabloda)
-- ---------------------------------------------------------------------------
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    phone         TEXT,
    city_id       INTEGER REFERENCES cities(id),
    district_id   INTEGER REFERENCES districts(id),
    is_admin      INTEGER NOT NULL DEFAULT 0,
    is_store      INTEGER NOT NULL DEFAULT 0,
    is_banned     INTEGER NOT NULL DEFAULT 0,
    -- Mağaza vitrini alanları (is_store=1 iken anlamlı)
    store_name    TEXT,
    store_slug    TEXT UNIQUE,
    store_about   TEXT,
    store_phone   TEXT,
    store_logo    TEXT,
    store_banner  TEXT,
    created_at    TEXT NOT NULL
);

-- ---------------------------------------------------------------------------
-- Kategoriler (ağaç yapısı) ve kategori özellikleri
-- ---------------------------------------------------------------------------
CREATE TABLE categories (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_id  INTEGER REFERENCES categories(id) ON DELETE CASCADE,
    name       TEXT NOT NULL,
    slug       TEXT NOT NULL,
    icon       TEXT,
    sort_order INTEGER NOT NULL DEFAULT 0,
    is_active  INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX idx_categories_parent ON categories(parent_id);

CREATE TABLE category_attrs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    key         TEXT NOT NULL,
    label       TEXT NOT NULL,
    type        TEXT NOT NULL CHECK (type IN ('select', 'number', 'text')),
    options     TEXT,               -- select için JSON dizi
    unit        TEXT,               -- sayısal alanlar için birim (km, m² ...)
    required    INTEGER NOT NULL DEFAULT 0,
    filterable  INTEGER NOT NULL DEFAULT 1,
    sort_order  INTEGER NOT NULL DEFAULT 0,
    UNIQUE (category_id, key)
);

-- ---------------------------------------------------------------------------
-- İlanlar
-- ---------------------------------------------------------------------------
CREATE TABLE listings (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    category_id  INTEGER NOT NULL REFERENCES categories(id),
    title        TEXT NOT NULL,
    description  TEXT NOT NULL,
    price        REAL NOT NULL CHECK (price >= 0),
    city_id      INTEGER NOT NULL REFERENCES cities(id),
    district_id  INTEGER REFERENCES districts(id),
    status       TEXT NOT NULL DEFAULT 'active'
                 CHECK (status IN ('active', 'passive', 'sold', 'rejected')),
    is_featured  INTEGER NOT NULL DEFAULT 0,
    is_urgent    INTEGER NOT NULL DEFAULT 0,
    views        INTEGER NOT NULL DEFAULT 0,
    search_text  TEXT NOT NULL DEFAULT '',   -- tr_fold(title + description)
    created_at   TEXT NOT NULL,
    updated_at   TEXT NOT NULL,
    bumped_at    TEXT
);
CREATE INDEX idx_listings_cat    ON listings(category_id, status);
CREATE INDEX idx_listings_city   ON listings(city_id, status);
CREATE INDEX idx_listings_price  ON listings(price);
CREATE INDEX idx_listings_user   ON listings(user_id);
CREATE INDEX idx_listings_status ON listings(status, is_featured);

CREATE TABLE listing_images (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id INTEGER NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
    filename   TEXT NOT NULL,          -- l_xxx.jpg ; küçük resim t_xxx.jpg
    sort_order INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX idx_listing_images_listing ON listing_images(listing_id);

CREATE TABLE listing_attrs (
    listing_id INTEGER NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
    attr_key   TEXT NOT NULL,
    value      TEXT NOT NULL,
    PRIMARY KEY (listing_id, attr_key)
);

-- ---------------------------------------------------------------------------
-- Favoriler, mesajlar, şikayetler, kayıtlı aramalar
-- ---------------------------------------------------------------------------
CREATE TABLE favorites (
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    listing_id INTEGER NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    PRIMARY KEY (user_id, listing_id)
);

CREATE TABLE messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id  INTEGER NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
    sender_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    receiver_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    body        TEXT NOT NULL,
    created_at  TEXT NOT NULL,
    read_at     TEXT
);
CREATE INDEX idx_messages_listing ON messages(listing_id, sender_id, receiver_id);
CREATE INDEX idx_messages_receiver ON messages(receiver_id, read_at);

CREATE TABLE reports (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id INTEGER NOT NULL REFERENCES listings(id) ON DELETE CASCADE,
    user_id    INTEGER REFERENCES users(id) ON DELETE SET NULL,
    reason     TEXT NOT NULL,
    note       TEXT,
    status     TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'resolved')),
    created_at TEXT NOT NULL
);

CREATE TABLE saved_searches (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name       TEXT NOT NULL,
    query      TEXT NOT NULL,          -- "cat=11&city=34&price_max=1500000"
    created_at TEXT NOT NULL
);
CREATE INDEX idx_saved_searches_user ON saved_searches(user_id);
