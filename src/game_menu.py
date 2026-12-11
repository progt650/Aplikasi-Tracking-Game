import os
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
    input_teks_wajib,
)

console = Console()

PILIHAN_STATUS = {
    "1": "Belum Dimainkan",
    "2": "Sedang Dimainkan",
    "3": "Selesai",
    "4": "Wishlist",
    "5": "Dropped",
}


def _pilih_status(default_status: str | None = None) -> str:
    """Memilih status game menggunakan validasi if/elif/else."""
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
            console.print("[bold red]Pilihan tidak valid! Masukkan angka 1-5.[/bold red]")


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

            platform_id = int(teks)
            # Parameterized query (?) untuk memastikan ID platform ada di database
            cursor.execute("SELECT id FROM platform WHERE id = ?", (platform_id,))
            if cursor.fetchone() is not None:
                return platform_id
            else:
                console.print(
                    f"[bold red]Platform dengan ID {platform_id} tidak ditemukan![/bold red]"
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

    for game in daftar_game:
        tahun = str(game.get("tahun_rilis") or "-")
        platform = game.get("nama_platform") or f"ID #{game.get('platform_id')}"
        table.add_row(
            str(game["id"]),
            game["judul"],
            game.get("genre") or "-",
            platform,
            tahun,
            format_status(game.get("status") or "Belum Dimainkan"),
        )

    console.print(table)


def tampilkan_game() -> None:
    """[Fungsi Wajib 1] Menampilkan semua game beserta nama platform-nya."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT g.id, g.judul, g.genre, g.platform_id, g.tahun_rilis, g.status,
                   p.nama AS nama_platform
            FROM game g
            LEFT JOIN platform p ON g.platform_id = p.id
            ORDER BY g.id ASC
            """
        )
        daftar_game = fetch_all_dict(cursor)
        _cetak_tabel_game(daftar_game)
    finally:
        conn.close()


def cari_game_judul() -> None:
    """[Fungsi Wajib 2] Mencari game berdasarkan judul dengan LIKE ?."""
    console.print(Panel.fit("[bold cyan]Cari Game Berdasarkan Judul[/bold cyan]"))
    kata_kunci = input_teks_wajib("Masukkan judul / kata kunci game: ")

    conn = get_connection()
    cursor = conn.cursor()
    try:
        pattern = f"%{kata_kunci}%"
        cursor.execute(
            """
            SELECT g.id, g.judul, g.genre, g.platform_id, g.tahun_rilis, g.status,
                   p.nama AS nama_platform
            FROM game g
            LEFT JOIN platform p ON g.platform_id = p.id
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
    platform_id = _pilih_platform_id()
    tahun_rilis = input_angka_valid(
        "Tahun Rilis (contoh: 2024, Enter untuk lewati): ",
        min_val=1970,
        max_val=2030,
        opsional=True,
    )
    status = _pilih_status()

    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO game (judul, genre, platform_id, tahun_rilis, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (judul, genre, platform_id, tahun_rilis, status),
        )
        conn.commit()
        console.print(f"[bold green]Berhasil menambahkan game '{judul}'![/bold green]")
    finally:
        conn.close()


def edit_game() -> None:
    """Mengubah data game yang sudah ada berdasarkan ID."""
    console.print(Panel.fit("[bold yellow]Edit Data Game[/bold yellow]"))
    tampilkan_game()

    game_id = input_angka_valid("\nMasukkan ID Game yang ingin diubah: ", min_val=1)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT * FROM game WHERE id = ?", (game_id,))
        game_lama = fetch_one_dict(cursor)

        if game_lama is None:
            console.print(f"[bold red]Game dengan ID {game_id} tidak ditemukan.[/bold red]")
            return

        console.print("[dim]Tekan Enter jika tidak ingin mengubah kolom tertentu.[/dim]")
        judul_baru = input(f"Judul Game [{game_lama['judul']}]: ").strip() or game_lama["judul"]
        genre_baru = input(f"Genre [{game_lama['genre']}]: ").strip() or game_lama["genre"]
        platform_baru = _pilih_platform_id(default_id=game_lama["platform_id"])

        tahun_lama = game_lama.get("tahun_rilis")
        tahun_input = input_angka_valid(
            f"Tahun Rilis [{tahun_lama or '-'}] (Enter untuk tetap): ",
            min_val=1970,
            max_val=2030,
            opsional=True,
        )
        tahun_baru = tahun_input if tahun_input is not None else tahun_lama
        status_baru = _pilih_status(default_status=game_lama["status"])

        cursor.execute(
            """
            UPDATE game
            SET judul = ?, genre = ?, platform_id = ?, tahun_rilis = ?, status = ?
            WHERE id = ?
            """,
            (judul_baru, genre_baru, platform_baru, tahun_baru, status_baru, game_id),
        )
        conn.commit()
        console.print(f"[bold green]Data game ID {game_id} berhasil diperbarui![/bold green]")
    finally:
        conn.close()


def hapus_game() -> None:
    """Menghapus data game berdasarkan ID dengan konfirmasi."""
    console.print(Panel.fit("[bold red]Hapus Game[/bold red]"))
    tampilkan_game()

    game_id = input_angka_valid("\nMasukkan ID Game yang ingin dihapus: ", min_val=1)
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT id, judul FROM game WHERE id = ?", (game_id,))
        game = fetch_one_dict(cursor)

        if game is None:
            console.print(f"[bold red]Game dengan ID {game_id} tidak ditemukan.[/bold red]")
            return

        konfirmasi = input(f"Yakin ingin menghapus '{game['judul']}'? (y/n): ").strip().lower()

        if konfirmasi == "y":
            cursor.execute("DELETE FROM game WHERE id = ?", (game_id,))
            conn.commit()
            console.print(f"[bold green]Game '{game['judul']}' berhasil dihapus.[/bold green]")
        elif konfirmasi == "n":
            console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
        else:
            console.print("[red]Input tidak dikenali, penghapusan dibatalkan.[/red]")
    finally:
        conn.close()


def menu_game() -> None:
    """[Fungsi Wajib 3] Menu utama pengelolaan data game."""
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
