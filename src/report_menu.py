from rich.console import Console
from rich.table import Table

from src.database import get_connection

console = Console()


def _tampilkan_laporan(judul, query, kolom):
    conn = get_connection()
    try:
        rows = conn.execute(query).fetchall()
    finally:
        conn.close()

    table = Table(title=judul)
    for nama in kolom:
        table.add_column(nama)
    for row in rows:
        values = [row[key] for key in row.keys()]
        table.add_row(*(str(value) for value in values))
    console.print(table)


def menu_laporan():
    while True:
        console.print("\n[bold cyan]=== Menu Laporan ===[/bold cyan]")
        console.print("1. Daftar game, platform, dan sesi")
        console.print("2. Leaderboard jam bermain per game")
        console.print("3. Statistik bermain per platform")
        console.print("0. Kembali ke menu utama")
        pilihan = input("Pilih laporan: ").strip()

        if pilihan == "1":
            _tampilkan_laporan(
                "Game dan Playtime per Platform",
                "SELECT g.judul, p.nama_platform, g.genre, "
                "COUNT(l.id_log) AS jumlah_sesi, "
                "COALESCE(SUM(l.durasi_menit), 0) AS total_menit "
                "FROM game AS g INNER JOIN platform AS p "
                "ON p.id_platform = g.id_platform "
                "LEFT JOIN log_bermain AS l ON l.id_game = g.id_game "
                "GROUP BY g.id_game, g.judul, p.nama_platform, g.genre "
                "ORDER BY g.judul",
                ("Judul", "Platform", "Genre", "Sesi", "Total Menit"),
            )
        elif pilihan == "2":
            _tampilkan_laporan(
                "Leaderboard Jam Bermain",
                "SELECT g.judul, COUNT(l.id_log) AS jumlah_sesi, "
                "ROUND(COALESCE(SUM(l.durasi_menit), 0) / 60.0, 2) AS total_jam, "
                "ROUND(COALESCE(AVG(l.durasi_menit), 0), 1) AS rata_rata_menit "
                "FROM game AS g LEFT JOIN log_bermain AS l "
                "ON l.id_game = g.id_game "
                "GROUP BY g.id_game, g.judul "
                "ORDER BY total_jam DESC, g.judul",
                ("Judul", "Sesi", "Total Jam", "Rata-rata Menit"),
            )
        elif pilihan == "3":
            _tampilkan_laporan(
                "Statistik per Platform",
                "SELECT p.nama_platform, COUNT(DISTINCT g.id_game) AS jumlah_game, "
                "COUNT(l.id_log) AS jumlah_sesi, "
                "ROUND(COALESCE(SUM(l.durasi_menit), 0) / 60.0, 2) AS total_jam, "
                "ROUND(COALESCE(AVG(l.durasi_menit), 0), 1) AS rata_rata_menit "
                "FROM platform AS p LEFT JOIN game AS g "
                "ON g.id_platform = p.id_platform "
                "LEFT JOIN log_bermain AS l ON l.id_game = g.id_game "
                "GROUP BY p.id_platform, p.nama_platform "
                "ORDER BY total_jam DESC, p.nama_platform",
                ("Platform", "Game", "Sesi", "Total Jam", "Rata-rata Menit"),
            )
        elif pilihan == "0":
            break
        else:
            console.print("[red]Pilihan tidak valid. Masukkan 0-3.[/red]")
