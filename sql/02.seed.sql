PRAGMA foreign_keys = ON;

-- 1. Data Sampel Tabel platform (10 baris)
INSERT OR IGNORE INTO platform (id_platform, kode_platform, nama_platform, manufaktur) VALUES
(1,  'STEAM', 'PC (Steam)',         'Valve'),
(2,  'PS5',    'PlayStation 5',      'Sony'),
(3,  'PS4',    'PlayStation 4',      'Sony'),
(4,  'NSW',    'Nintendo Switch',    'Nintendo'),
(5,  'XBSX',   'Xbox Series X',      'Microsoft'),
(6,  'STMD',   'Steam Deck',         'Valve'),
(7,  'AND',    'Android',            'Google'),
(8,  'IOS',    'iOS',                'Apple'),
(9,  'EGS', 'PC (Epic Games)',    'Epic Games'),
(10, 'N3DS',   'Nintendo 3DS',       'Nintendo');

-- 2. Data Sampel Tabel game (12 baris)
INSERT OR IGNORE INTO game (id_game, judul, id_platform, genre, tahun_rilis, status, rating) VALUES
(1,  'Elden Ring',                        1, 'Action RPG', 2022, 'Completed', 9.5),
(2,  'Baldur''s Gate 3',                  1, 'RPG',        2023, 'Playing',   9.8),
(3,  'God of War Ragnarok',               2, 'Action',     2022, 'Completed', 9.2),
(4,  'The Legend of Zelda: Tears of the Kingdom', 4, 'Adventure', 2023, 'Playing', 9.6),
(5,  'Hades',                             6, 'Roguelike',  2020, 'Completed', 9.0),
(6,  'Hollow Knight',                     1, 'Indie',      2017, 'Backlog', NULL),
(7,  'Cyberpunk 2077',                    1, 'Action RPG', 2020, 'Playing',   8.8),
(8,  'GTA 6',                             2, 'Open World Action', 2026, 'Playing',   9.9),
(9,  'Valorant',                          9, 'FPS',        2020, 'Playing',   8.0),
(10, 'Persona 5 Royal',                   3, 'RPG',        2019, 'Completed', 9.3),
(11, 'Mobile Legends',                    7, 'Moba', 2016, 'Playing',   7.5),
(12, 'Red Dead Redemption 2',             5, 'Adventure',  2018, 'Dropped',   8.5);

-- 3. Data Sampel Tabel log_bermain (14 baris)
INSERT OR IGNORE INTO log_bermain (id_log, id_game, tanggal, durasi_menit, catatan) VALUES
(1,  1,  '2026-11-10', 180, 'Eksplorasi Limgrave dan kalahkan Margit'),
(2,  1,  '2026-11-12', 240, 'Lanjut Stormveil Castle sampai Godrick'),
(3,  2,  '2026-11-14', 150, 'Buat karakter baru dan selesaikan Act 1 awal'),
(4,  2,  '2026-11-16', 210, 'Quest Goblin Camp di Act 1'),
(5,  3,  '2026-11-18', 120, 'Lawan boss Thor pertama kali'),
(6,  4,  '2026-11-19', 165, 'Buka 4 Shrine di Hyrule'),
(7,  5,  '2026-11-21', 75,  'Berhasil kabur dari Underworld pakai pedang'),
(8,  7,  '2026-11-23', 135, 'Side quest di Night City'),
(9,  8,  '2026-11-25', 190, 'Misi pembuka di Vice City'),
(10, 8,  '2026-11-27', 220, 'Keliling map dan coba misi heist pertama'),
(11, 9,  '2026-11-28', 90,  'Push rank 3 match bareng teman'),
(12, 10, '2026-11-30', 140, 'Selesaikan Palace pertama'),
(13, 11, '2026-12-01', 65,  'Push Mythic 2 match win streak'),
(14, 12, '2026-12-02', 95,  'Chapter 2 di Horseshoe Overlook sebelum di-drop');