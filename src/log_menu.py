import sqlite3
from datetime import date

from rich.console import Console
from rich.table import Table

from src.database import get_connection

console = Console()


def tampilkan_log():
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT l.id_log, g.judul, l.tanggal, l.durasi_menit, l.catatan "
            "FROM log_bermain AS l INNER JOIN game AS g ON l.id_game = g.id_game "
            "ORDER BY l.tanggal DESC, l.id_log DESC"
        ).fetchall()
    finally:
        conn.close()

    logs = [dict(row) for row in rows]
    table = Table(title="Log Bermain")
    for column in ("ID", "Game", "Tanggal", "Durasi (menit)", "Catatan"):
        table.add_column(column)
    for log in logs:
        table.add_row(
            str(log["id_log"]),
            log["judul"],
            log["tanggal"],
            str(log["durasi_menit"]),
            log["catatan"] or "-",
        )
    console.print(table)
    return logs


def _pilih_game():
    conn = get_connection()
    try:
        rows = conn.execute("SELECT id_game, judul FROM game ORDER BY judul").fetchall()
    finally:
        conn.close()

    games = [dict(row) for row in rows]
    if not games:
        console.print("[red]Belum ada game. Tambahkan game terlebih dahulu.[/red]")
        return None
    for game in games:
        console.print(f"{game['id_game']}. {game['judul']}")
    try:
        game_id = int(input("ID game: ").strip())
    except ValueError:
        console.print("[red]ID game harus berupa angka.[/red]")
        return None
    if game_id not in [game["id_game"] for game in games]:
        console.print("[red]Game tidak ditemukan.[/red]")
        return None
    return game_id


def _input_log():
    game_id = _pilih_game()
    if game_id is None:
        return None
    tanggal = input(f"Tanggal (YYYY-MM-DD, default {date.today().isoformat()}): ").strip()
    if not tanggal:
        tanggal = date.today().isoformat()
    try:
        parsed_date = date.fromisoformat(tanggal)
        if parsed_date.isoformat() != tanggal:
            raise ValueError
        tanggal = parsed_date.isoformat()
    except ValueError:
        console.print("[red]Format tanggal tidak valid. Gunakan YYYY-MM-DD.[/red]")
        return None

    try:
        durasi = int(input("Durasi bermain (menit): ").strip())
        if durasi <= 0:
            raise ValueError
    except ValueError:
        console.print("[red]Durasi harus berupa angka lebih dari 0.[/red]")
        return None
    catatan = input("Catatan (opsional): ").strip()
    return game_id, tanggal, durasi, catatan or None


def tambah_log():
    console.print("\n[bold cyan]=== Tambah Log Bermain ===[/bold cyan]")
    data = _input_log()
    if data is None:
        return
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO log_bermain (id_game, tanggal, durasi_menit, catatan) "
            "VALUES (?, ?, ?, ?)",
            data,
        )
        conn.commit()
        console.print("[green]Log bermain berhasil ditambahkan.[/green]")
    finally:
        conn.close()


def ubah_log():
    tampilkan_log()
    try:
        log_id = int(input("ID log yang akan diubah: ").strip())
    except ValueError:
        console.print("[red]ID log harus berupa angka.[/red]")
        return

    conn = get_connection()
    try:
        existing = conn.execute(
            "SELECT id_log FROM log_bermain WHERE id_log = ?", (log_id,)
        ).fetchone()
    finally:
        conn.close()
    if existing is None:
        console.print("[yellow]Log tidak ditemukan.[/yellow]")
        return

    data = _input_log()
    if data is None:
        return
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE log_bermain SET id_game = ?, tanggal = ?, durasi_menit = ?, "
            "catatan = ? WHERE id_log = ?",
            (*data, log_id),
        )
        conn.commit()
        console.print("[green]Log bermain berhasil diubah.[/green]")
    finally:
        conn.close()


def hapus_log():
    tampilkan_log()
    try:
        log_id = int(input("ID log yang akan dihapus: ").strip())
    except ValueError:
        console.print("[red]ID log harus berupa angka.[/red]")
        return
    conn = get_connection()
    try:
        result = conn.execute("DELETE FROM log_bermain WHERE id_log = ?", (log_id,))
        if result.rowcount:
            conn.commit()
            console.print("[green]Log berhasil dihapus.[/green]")
        else:
            console.print("[yellow]Log tidak ditemukan.[/yellow]")
    finally:
        conn.close()


def menu_log():
    while True:
        console.print("\n[bold cyan]=== Menu Log Bermain ===[/bold cyan]")
        console.print("1. Tampilkan log")
        console.print("2. Tambah log")
        console.print("3. Ubah log")
        console.print("4. Hapus log")
        console.print("0. Kembali ke menu utama")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "1":
            tampilkan_log()
        elif pilihan == "2":
            tambah_log()
        elif pilihan == "3":
            ubah_log()
        elif pilihan == "4":
            hapus_log()
        elif pilihan == "0":
            break
        else:
            console.print("[red]Pilihan tidak valid. Masukkan 0-4.[/red]")
