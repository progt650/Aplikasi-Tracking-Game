-- 1. Daftar game beserta platform dan total waktu bermain.
SELECT
    g.judul,
    p.nama_platform,
    g.genre,
    COUNT(l.id_log) AS jumlah_sesi,
    COALESCE(SUM(l.durasi_menit), 0) AS total_menit
FROM game AS g
INNER JOIN platform AS p ON p.id_platform = g.id_platform
LEFT JOIN log_bermain AS l ON l.id_game = g.id_game
GROUP BY g.id_game, g.judul, p.nama_platform, g.genre
ORDER BY g.judul;

-- 2. Leaderboard total jam dan rata-rata durasi sesi per game.
SELECT
    g.judul,
    COUNT(l.id_log) AS jumlah_sesi,
    ROUND(COALESCE(SUM(l.durasi_menit), 0) / 60.0, 2) AS total_jam,
    ROUND(COALESCE(AVG(l.durasi_menit), 0), 1) AS rata_rata_menit_per_sesi
FROM game AS g
LEFT JOIN log_bermain AS l ON l.id_game = g.id_game
GROUP BY g.id_game, g.judul
ORDER BY total_jam DESC, g.judul;

-- 3. Statistik jumlah game dan waktu bermain per platform.
SELECT
    p.nama_platform,
    COUNT(DISTINCT g.id_game) AS jumlah_game,
    COUNT(l.id_log) AS jumlah_sesi,
    ROUND(COALESCE(SUM(l.durasi_menit), 0) / 60.0, 2) AS total_jam,
    ROUND(COALESCE(AVG(l.durasi_menit), 0), 1) AS rata_rata_menit_per_sesi
FROM platform AS p
LEFT JOIN game AS g ON g.id_platform = p.id_platform
LEFT JOIN log_bermain AS l ON l.id_game = g.id_game
GROUP BY p.id_platform, p.nama_platform
ORDER BY total_jam DESC, p.nama_platform;
