import os
import sqlite3
import sys

# Agar file bisa dijalankan langsung lewat terminal (python src/game_menu.py)
if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.database import get_connection
from src.platform_menu import tampilkan_platform
from src.utils import (
    fetch_all_dict,
    fetch_one_dict,
    format_status,
    input_angka_valid,
    input_rating_valid,
    input_teks_wajib,
)

console = Console()

PILIHAN_STATUS = {
    "1": "Backlog",
    "2": "Playing",
    "3": "Completed",
    "4": "Dropped",
}


def _pilih_status(default_status: str | None = None) -> str:
    """Memilih status game sesuai CHECK constraint di 01_schema.sql."""
    console.print("\n[bold cyan]Pilih Status Game:[/bold cyan]")
    for kode, label in PILIHAN_STATUS.items():
        console.print(f"  {kode}. {label}")

    while True:
        prompt = "Pilih nomor status"
        if default_status:
            prompt += f" (Enter untuk tetap '{default_status}')"
        pilihan = input(f"{prompt}: ").strip()

        if pilihan == "" and default_status is not None:
            return default_status
        elif pilihan in PILIHAN_STATUS:
            return PILIHAN_STATUS[pilihan]
        else:
            console.print("[bold red]Pilihan tidak valid! Masukkan angka 1-4.[/bold red]")


def _pilih_platform_id(default_id: int | None = None) -> int:
    """Menampilkan daftar platform dari platform_menu.py lalu memvalidasi ID-nya."""
    console.print("\n[bold cyan]Daftar Platform Tersedia:[/bold cyan]")
    tampilkan_platform()

    conn = get_connection()
    cursor = conn.cursor()

    try:
        while True:
            prompt = "Masukkan ID Platform"
            if default_id is not None:
                prompt += f" (Enter untuk tetap ID {default_id})"
            teks = input(f"{prompt}: ").strip()

            if teks == "" and default_id is not None:
                return default_id
            elif not teks.isdigit():
                console.print("[bold red]ID Platform harus berupa angka![/bold red]")
                continue

            id_platform = int(teks)
            cursor.execute(
                "SELECT id_platform FROM platform WHERE id_platform = ?",
                (id_platform,),
            )
            if cursor.fetchone() is not None:
                return id_platform
            else:
                console.print(
                    f"[bold red]Platform dengan ID {id_platform} tidak ditemukan![/bold red]"
                )
    finally:
        conn.close()


def _cetak_tabel_game(daftar_game: list[dict], judul_tabel: str = "Daftar Koleksi Game") -> None:
    """Menampilkan data game ke dalam tabel Rich."""
    if not daftar_game:
        console.print("[yellow]Belum ada data game yang ditemukan.[/yellow]")
        return

    table = Table(title=judul_tabel, show_header=True, header_style="bold magenta")
    table.add_column("ID", style="cyan", justify="center", width=5)
    table.add_column("Judul Game", style="bold white", min_width=20)
    table.add_column("Genre", style="green")
    table.add_column("Platform", style="blue")
    table.add_column("Tahun", justify="center", width=7)
    table.add_column("Status", justify="center")
    table.add_column("Rating", justify="center", width=7)

    for game in daftar_game:
        tahun = str(game.get("tahun_rilis") or "-")
        platform = game.get("nama_platform") or f"ID #{game.get('id_platform')}"
        rating = f"{game['rating']:.1f}" if game.get("rating") is not None else "-"
        table.add_row(
            str(game["id_game"]),
            game["judul"],
            game.get("genre") or "-",
            platform,
            tahun,
            format_status(game.get("status") or "Backlog"),
            rating,
        )

    console.print(table)


def tampilkan_game() -> None:
    """Menampilkan semua game beserta nama platform-nya."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT g.id_game, g.judul, g.genre, g.id_platform, g.tahun_rilis,
                   g.status, g.rating, p.nama_platform
            FROM game g
            LEFT JOIN platform p ON g.id_platform = p.id_platform
            ORDER BY g.id_game ASC
            """
        )
        daftar_game = fetch_all_dict(cursor)
        _cetak_tabel_game(daftar_game)
    finally:
        conn.close()


def cari_game_judul() -> None:
    """Mencari game berdasarkan judul dengan LIKE ?."""
    console.print(Panel.fit("[bold cyan]Cari Game Berdasarkan Judul[/bold cyan]"))
    kata_kunci = input_teks_wajib("Masukkan judul / kata kunci game: ")

    conn = get_connection()
    cursor = conn.cursor()
    try:
        pattern = f"%{kata_kunci}%"
        cursor.execute(
            """
            SELECT g.id_game, g.judul, g.genre, g.id_platform, g.tahun_rilis,
                   g.status, g.rating, p.nama_platform
            FROM game g
            LEFT JOIN platform p ON g.id_platform = p.id_platform
            WHERE g.judul LIKE ?
            ORDER BY g.judul ASC
            """,
            (pattern,),
        )
        hasil = fetch_all_dict(cursor)
        _cetak_tabel_game(hasil, judul_tabel=f"Hasil Pencarian: '{kata_kunci}'")
    finally:
        conn.close()


def tambah_game() -> None:
    """Menambahkan game baru ke database."""
    console.print(Panel.fit("[bold green]Tambah Game Baru[/bold green]"))
    judul = input_teks_wajib("Judul Game: ")
    genre = input_teks_wajib("Genre (misal: RPG, Action, FPS): ")
    id_platform = _pilih_platform_id()
    tahun_rilis = input_angka_valid(
        "Tahun Rilis (1970-2100): ",
        min_val=1970,
        max_val=2100,
        opsional=False,
    )
    status = _pilih_status()
    rating = input_rating_valid("Rating (1.0-10.0, Enter untuk lewati): ", opsional=True)

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO game (judul, id_platform, genre, tahun_rilis, status, rating)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (judul, id_platform, genre, tahun_rilis, status, rating),
        )
        conn.commit()
        console.print(f"[bold green]Berhasil menambahkan game '{judul}'![/bold green]")
    except sqlite3.IntegrityError:
        console.print(
            "[bold red]Gagal: Judul game sudah ada atau data tidak sesuai aturan database.[/bold red]"
        )
    finally:
        conn.close()


def edit_game() -> None:
    """Mengubah data game yang sudah ada berdasarkan ID."""
    console.print(Panel.fit("[bold yellow]Edit Data Game[/bold yellow]"))
    tampilkan_game()

    id_game = input_angka_valid("\nMasukkan ID Game yang ingin diubah: ", min_val=1)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM game WHERE id_game = ?", (id_game,))
        game_lama = fetch_one_dict(cursor)

        if game_lama is None:
            console.print(f"[bold red]Game dengan ID {id_game} tidak ditemukan.[/bold red]")
            return

        console.print("[dim]Tekan Enter jika tidak ingin mengubah kolom tertentu.[/dim]")
        judul_baru = input(f"Judul Game [{game_lama['judul']}]: ").strip() or game_lama["judul"]
        genre_baru = input(f"Genre [{game_lama['genre']}]: ").strip() or game_lama["genre"]
        platform_baru = _pilih_platform_id(default_id=game_lama["id_platform"])

        tahun_lama = game_lama["tahun_rilis"]
        tahun_input = input_angka_valid(
            f"Tahun Rilis [{tahun_lama}] (Enter untuk tetap): ",
            min_val=1970,
            max_val=2100,
            opsional=True,
        )
        tahun_baru = tahun_input if tahun_input is not None else tahun_lama
        status_baru = _pilih_status(default_status=game_lama["status"])

        rating_lama = game_lama.get("rating")
        rating_input = input_rating_valid(
            f"Rating [{rating_lama if rating_lama is not None else '-'}] (Enter untuk tetap): ",
            opsional=True,
        )
        rating_baru = rating_input if rating_input is not None else rating_lama

        cursor.execute(
            """
            UPDATE game
            SET judul = ?, id_platform = ?, genre = ?, tahun_rilis = ?, status = ?, rating = ?
            WHERE id_game = ?
            """,
            (judul_baru, platform_baru, genre_baru, tahun_baru, status_baru, rating_baru, id_game),
        )
        conn.commit()
        console.print(f"[bold green]Data game ID {id_game} berhasil diperbarui![/bold green]")
    except sqlite3.IntegrityError:
        console.print("[bold red]Gagal: Judul game sudah dipakai atau data tidak valid.[/bold red]")
    finally:
        conn.close()


def hapus_game() -> None:
    """Menghapus data game berdasarkan ID dengan konfirmasi."""
    console.print(Panel.fit("[bold red]Hapus Game[/bold red]"))
    tampilkan_game()

    id_game = input_angka_valid("\nMasukkan ID Game yang ingin dihapus: ", min_val=1)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id_game, judul FROM game WHERE id_game = ?", (id_game,))
        game = fetch_one_dict(cursor)

        if game is None:
            console.print(f"[bold red]Game dengan ID {id_game} tidak ditemukan.[/bold red]")
            return

        konfirmasi = input(f"Yakin ingin menghapus '{game['judul']}'? (y/n): ").strip().lower()

        if konfirmasi == "y":
            cursor.execute("DELETE FROM game WHERE id_game = ?", (id_game,))
            conn.commit()
            console.print(f"[bold green]Game '{game['judul']}' berhasil dihapus.[/bold green]")
        elif konfirmasi == "n":
            console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
        else:
            console.print("[red]Input tidak dikenali, penghapusan dibatalkan.[/red]")
    finally:
        conn.close()


def menu_game() -> None:
    """Menu utama pengelolaan data game."""
    while True:
        console.print(
            Panel(
                "[1] Tampilkan Semua Game\n"
                "[2] Tambah Game Baru\n"
                "[3] Cari Game Berdasarkan Judul\n"
                "[4] Edit Data Game\n"
                "[5] Hapus Game\n"
                "[0] Kembali ke Menu Utama",
                title="[bold cyan]Menu Kelola Game[/bold cyan]",
                expand=False,
            )
        )
        pilihan = input("Pilih menu (0-5): ").strip()

        if pilihan == "1":
            tampilkan_game()
        elif pilihan == "2":
            tambah_game()
        elif pilihan == "3":
            cari_game_judul()
        elif pilihan == "4":
            edit_game()
        elif pilihan == "5":
            hapus_game()
        elif pilihan == "0":
            break
        else:
            console.print("[bold red]Pilihan tidak valid! Silakan pilih angka 0-5.[/bold red]")


if __name__ == "__main__":
    menu_game()                                                                                 