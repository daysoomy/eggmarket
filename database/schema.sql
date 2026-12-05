-- =========================================================
-- EggMarket - skema database SQLite
-- =========================================================

-- 1. USERS: akun login penjual
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL DEFAULT 'seller'
                          CHECK (role IN ('seller', 'admin')),
    created_at    TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 2. STORES: profil toko (1 user = 1 toko)
CREATE TABLE IF NOT EXISTS stores (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL UNIQUE,
    store_name  TEXT    NOT NULL,
    phone       TEXT,
    whatsapp    TEXT    NOT NULL
                CHECK (whatsapp GLOB '62*'
                       AND whatsapp NOT GLOB '*[^0-9]*'
                       AND length(whatsapp) BETWEEN 10 AND 15),
    address     TEXT    NOT NULL,
    city        TEXT    NOT NULL,
    description TEXT,
    created_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 3. PRODUCTS: produk telur milik sebuah toko
CREATE TABLE IF NOT EXISTS products (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    store_id     INTEGER NOT NULL,
    product_name TEXT    NOT NULL,
    category     TEXT    NOT NULL,
    description  TEXT,
    price        INTEGER NOT NULL CHECK (price > 0),
    unit         TEXT    NOT NULL
                 CHECK (unit IN ('butir', 'kg', 'rak', 'tray', 'peti')),
    stock        INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    image_path   TEXT,
    created_at   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   TEXT    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (store_id) REFERENCES stores(id) ON DELETE CASCADE
);

-- Index agar pencarian & filter tetap cepat saat data bertambah
CREATE INDEX IF NOT EXISTS idx_products_store_id ON products(store_id);
CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
CREATE INDEX IF NOT EXISTS idx_stores_city       ON stores(city);
