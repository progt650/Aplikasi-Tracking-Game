from rich.console import Console

from src.database import init_db
from src.game_menu import cari_game_judul, menu_game
from src.log_menu import menu_log
from src.platform_menu import menu_platform
from src.report_menu import menu_laporan

console = Console()


def main():
    init_db()
    while True:
        console.print("\n[bold cyan]=== Aplikasi Tracking Game ===[/bold cyan]")
        console.print("1. Menu platform")
        console.print("2. Menu game")
        console.print("3. Cari game berdasarkan judul")
        console.print("4. Menu log bermain")
        console.print("5. Menu laporan")
        console.print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "1":
            menu_platform()
        elif pilihan == "2":
            menu_game()
        elif pilihan == "3":
            cari_game_judul()
        elif pilihan == "4":
            menu_log()
        elif pilihan == "5":
            menu_laporan()
        elif pilihan == "0":
            console.print("[green]Sampai jumpa![/green]")
            break
        else:
            console.print("[red]Pilihan tidak valid. Masukkan 0-5.[/red]")


if __name__ == "__main__":
    main()
