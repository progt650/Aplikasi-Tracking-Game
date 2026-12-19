# Aplikasi Tracking Game (PlayLog TUI)

Proyek Capstone gabungan mata kuliah **Dasar-Dasar Pemrograman** dan **Konsep Basis Data** — aplikasi **Text-based User Interface (TUI)** menggunakan **Python**, library **Rich**, dan **SQLite**.

---

## (a) Deskripsi Aplikasi & Studi Kasus

Banyak gamer memiliki koleksi game yang tersebar di berbagai platform (PC Steam, PlayStation 5, Nintendo Switch, Android, dan lainnya), sehingga sering kesulitan melacak game mana yang masih berstatus akan dimainkan (*Backlog*), sedang dimainkan (*Playing*), sudah tamat (*Completed*), berhenti dimainkan (*Dropped*) maupun mencatat total durasi bermain (*playtime*).

**Aplikasi Tracking Game (PlayLog TUI)** hadir sebagai solusi manajemen koleksi game dan pencatatan sesi bermain berbasis terminal. Pengguna dapat:
- Mengelola daftar platform/konsol game.
- Mengelola koleksi game beserta genre, tahun rilis, status, dan rating.
- Mencari game secara cepat berdasarkan potongan judul.
- Mencatat riwayat sesi bermain (*play log*) lengkap dengan tanggal, durasi (menit), dan catatan progres.
- Melihat laporan analitik berbasis query `JOIN`, agregasi (`COUNT`, `SUM`, `AVG`), dan `GROUP BY`.

---

## (b) Struktur Basis Data

Basis data menggunakan **SQLite** (`data/playlog.db`) yang otomatis dibuat dari `sql/01_schema.sql` dan diisi data sampel awal dari `sql/02_seed.sql` (10 platform, 12 game, 14 log bermain) dengan `PRAGMA foreign_keys = ON`.

### Diagram Relasi (ERD)

```mermaid
erDiagram
    platform ||--o{ game : "memiliki (ON DELETE RESTRICT)"
    game ||--o{ log_bermain : "memiliki (ON DELETE CASCADE)"

    platform {
        INTEGER id_platform PK
        TEXT kode_platform UK "NOT NULL"
        TEXT nama_platform UK "NOT NULL"
        TEXT manufaktur "NOT NULL"
    }

    game {
        INTEGER id_game PK
        TEXT judul UK "NOT NULL"
        INTEGER id_platform FK "NOT NULL"
        TEXT genre "NOT NULL"
        INTEGER tahun_rilis "NOT NULL, CHECK 1970..2100"
        TEXT status "NOT NULL, Backlog/Playing/Completed/Dropped"
        REAL rating "NULLABLE, CHECK 1.0..10.0"
    }

    log_bermain {
        INTEGER id_log PK
        INTEGER id_game FK "NOT NULL"
        TEXT tanggal "NOT NULL (YYYY-MM-DD)"
        INTEGER durasi_menit "NOT NULL, CHECK > 0"
        TEXT catatan "NULLABLE"
    }
```

### Penjelasan Relasi & Aturan Integritas
1. **`platform` → `game` (One-to-Many, `ON UPDATE CASCADE`, `ON DELETE RESTRICT`):**
   Satu platform dapat memiliki banyak game. Platform yang masih digunakan oleh data game **tidak dapat dihapus** untuk mencegah data game kehilangan relasinya.
2. **`game` → `log_bermain` (One-to-Many, `ON UPDATE CASCADE`, `ON DELETE CASCADE`):**
   Satu game dapat memiliki banyak catatan sesi bermain. Jika sebuah game dihapus, seluruh log bermain milik game tersebut ikut terhapus secara otomatis.

### Daftar Script SQL (`sql/`)
- `sql/01_schema.sql` — DDL (`CREATE TABLE`) 3 tabel lengkap dengan `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, `UNIQUE`, dan `CHECK`.
- `sql/02_seed.sql` — DML (`INSERT`) data sampel awal (10 baris `platform`, 12 baris `game`, 14 baris `log_bermain`).
- `sql/03_queries.sql` — 3 query laporan bermakna (`INNER JOIN`, `LEFT JOIN`, `COUNT`, `SUM`, `AVG`, dan `GROUP BY`).

---

## (c) Daftar Fitur & Tangkapan Layar

1. **Menu Utama (`main.py`)** — Navigasi berulang (`while True`) untuk mengakses seluruh modul dan opsi keluar (`0`).


   ![Menu Utama](screenshots/01_menu_utama.png)

2. **Kelola Platform Game (`src/platform_menu.py`)** — CRUD lengkap tabel `platform` dengan validasi input, penanganan `UNIQUE`, dan proteksi `ON DELETE RESTRICT`.


   ![Menu Platform](screenshots/02_menu_platform.png)

3. **Kelola Koleksi Game & Cari Judul (`src/game_menu.py`)** — CRUD lengkap tabel `game` serta pencarian cepat berdasarkan potongan judul (`LIKE ?`).


   ![Menu Game & Pencarian](screenshots/03_menu_game.png)

4. **Kelola Log Bermain (`src/log_menu.py`)** — CRUD lengkap tabel `log_bermain` dengan validasi format tanggal (`YYYY-MM-DD`) dan durasi (`> 0` menit).


    ![Menu Log Bermain](screenshots/04_menu_log.png)

5. **Laporan & Statistik (`src/report_menu.py`)** — Menampilkan 3 laporan analitik dalam tabel `rich`:
   - Daftar Game, Platform, dan Total Waktu Bermain (`INNER JOIN` + `LEFT JOIN` + `GROUP BY`)
   - Leaderboard Jam Bermain & Rata-rata Durasi per Game (`SUM`, `AVG`, `COUNT`)
   - Statistik Jumlah Game & Waktu Bermain per Platform (`COUNT(DISTINCT ...)`, `SUM`, `AVG`)


    ![Menu Laporan](screenshots/05_menu_laporan.png)

---

## (d) Pembagian Tugas Kelompok

| No | Nama Anggota | NIM | Branch Git | Tanggung Jawab & File |
|---|---|---|---|---|
| 1 | **Davin** *Kurniawan* | `2601010035` | `feat/database-platform` | Perancangan SQL (`sql/01_schema.sql`, `sql/02_seed.sql`), koneksi & auto-init DB (`src/database.py`), dan CRUD tabel `platform` (`src/platform_menu.py`) |
| 2 | **Putu Dimas Kusuma** *Praditya Wijaya* | `2601030004` | `feat/game-crud` | CRUD tabel `game` & fitur pencarian judul (`src/game_menu.py`) |
| 3 | **I Gusti Bagus** *Revananda Abhiyudha* | `2601010042` | `feat/playtime-report` | Query laporan (`sql/03_queries.sql`), CRUD `log_bermain` (`src/log_menu.py`), menu laporan (`src/report_menu.py`), dan Menu Utama (`main.py`) |

---

## (e) Cara Instalasi & Menjalankan Aplikasi

### Prasyarat
- **Python 3.10+** (SQLite sudah tersedia secara bawaan di Python).

### Langkah Instalasi
1. Clone repository ini:
   ```bash
   git clone https://github.com/progt650/Aplikasi-Tracking-Game.git
   cd Aplikasi-Tracking-Game
   ```
2. Install library `rich`:
   ```bash
   pip install -r requirements.txt
   ```
   *(Di Windows, jika `pip` tidak dikenali, gunakan `python -m pip install -r requirements.txt`.)*

### Cara Menjalankan
Jalankan aplikasi dari folder root proyek:
```bash
python main.py
```
Saat pertama kali dijalankan, file database `data/playlog.db` akan otomatis dibuat dan diisi data sampel awal dari `sql/01_schema.sql` dan `sql/02_seed.sql`.

*(Tips: Untuk mengembalikan database ke data sampel awal yang bersih, hapus file `data/playlog.db` lalu jalankan `python main.py` kembali.)*
