import sqlite3
from rich.console import Console
from rich.table import Table
from src.database import get_connection

console = Console()


def tampilkan_platform():
    conn = get_connection()
    rows = conn.execute(
        "SELECT id_platform, kode_platform, nama_platform, manufaktur "
        "FROM platform ORDER BY id_platform ASC"
    ).fetchall()
    conn.close()

    platforms = [dict(row) for row in rows]

    table = Table(title="Daftar Platform Game")
    table.add_column("ID", justify="right", style="cyan")
    table.add_column("Kode", style="yellow")
    table.add_column("Nama Platform", style="white")   
    table.add_column("Manufaktur", style="green")  

    for p in platforms:
        table.add_row(
            str(p["id_platform"]),
            p["kode_platform"],
            p["nama_platform"],            
            p["manufaktur"],           
        )

    console.print(table)     
    return platforms


def tambah_platform():
    console.print("\n[bold cyan]=== Tambah Platform Baru ===[/bold cyan]")
    kode = input("Kode Platform (misal PS3): ").strip().upper()
    nama = input("Nama Platform: ").strip()
    manufaktur = input("Manufaktur: ").strip()

    if not kode or not nama or not manufaktur:
        console.print("[red]Semua field wajib diisi![/red]")
        return

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO platform (kode_platform, nama_platform, manufaktur) "
            "VALUES (?, ?, ?)",
            (kode, nama, manufaktur),  
        )
        conn.commit()
        console.print(f"[green]Platform '{nama}' berhasil ditambahkan![/green]")
    except sqlite3.IntegrityError:
        console.print("[red]Gagal: Kode atau Nama Platform sudah ada![/red]")
    finally:
        conn.close()

if __name__ == "__main__":
    tampilkan_platform()
    tambah_platform()