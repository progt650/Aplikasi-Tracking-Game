PRAGMA foreign_keys = ON;

-- 1. Tabel Master Platform Game
CREATE TABLE IF NOT EXISTS platform (
    id_platform   INTEGER PRIMARY KEY AUTOINCREMENT,
    kode_platform TEXT    NOT NULL UNIQUE,
    nama_platform TEXT    NOT NULL UNIQUE,
    manufaktur    TEXT    NOT NULL
);

-- 2. Tabel Koleksi Game (berelasi Many-to-One dengan platform)
CREATE TABLE IF NOT EXISTS game (
    id_game     INTEGER PRIMARY KEY AUTOINCREMENT,
    judul       TEXT    NOT NULL UNIQUE,
    id_platform INTEGER NOT NULL,
    genre       TEXT    NOT NULL,
    tahun_rilis INTEGER NOT NULL CHECK (tahun_rilis >= 1970 AND tahun_rilis <= 2100),
    status      TEXT    NOT NULL CHECK (status IN ('Backlog', 'Playing', 'Completed', 'Dropped')),
    rating      REAL    CHECK (rating IS NULL OR (rating >= 1.0 AND rating <= 10.0)),
    FOREIGN KEY (id_platform) REFERENCES platform(id_platform)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- 3. Tabel Log Sesi Bermain / Playtime (berelasi Many-to-One dengan game)
CREATE TABLE IF NOT EXISTS log_bermain (
    id_log       INTEGER PRIMARY KEY AUTOINCREMENT,
    id_game      INTEGER NOT NULL,
    tanggal      TEXT    NOT NULL, -- Format YYYY-MM-DD
    durasi_menit INTEGER NOT NULL CHECK (durasi_menit > 0),
    catatan      TEXT,
    FOREIGN KEY (id_game) REFERENCES game(id_game)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);
