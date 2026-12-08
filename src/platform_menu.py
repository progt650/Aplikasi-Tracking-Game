import sqlite3
from rich.console import Console
from rich.table import Table
from src.database import get_connection

console = Console()

# Fungsi untuk menampilkan daftar platform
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

# Fungsi untuk menambahkan platform baru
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

# Fungsi untuk mengubah data platform
def ubah_platform():
    console.print("\n[bold cyan]=== Ubah Data Platform ===[/bold cyan]")
    tampilkan_platform()

    try:
        id_platform = int(input("Masukkan ID Platform yang ingin diubah: ").strip())
    except ValueError:
        console.print("[red]ID harus berupa angka![/red]")
        return

    conn = get_connection()
    try:
        data = conn.execute(
            "SELECT * FROM platform WHERE id_platform = ?",
            (id_platform,),  # isi dengan id_platform
        ).fetchone()

        if not data:
            console.print("[red]Platform dengan ID tersebut tidak ditemukan![/red]")
            return

        console.print("[dim](Tekan Enter kosong jika tidak ingin mengubah kolom)[/dim]")
        kode = input(f"Kode [{data['kode_platform']}]: ").strip().upper() or data["kode_platform"]
        nama = input(f"Nama [{data['nama_platform']}]: ").strip() or data["nama_platform"]        
        manufaktur = input(f"Manufaktur [{data['manufaktur']}]: ").strip() or data["manufaktur"]  

        conn.execute(
            "UPDATE platform SET kode_platform = ?, nama_platform = ?, manufaktur = ? "
            "WHERE id_platform = ?",
            (kode, nama, manufaktur, id_platform),
        )
        conn.commit()
        console.print("[green]Data platform berhasil diperbarui![/green]")
    except sqlite3.IntegrityError:
        console.print("[red]Gagal: Kode atau Nama Platform sudah dipakai platform lain![/red]")
    finally:
        conn.close()  

#Menghapus platform, dengan penanganan error jika platform masih digunakan oleh data game
def hapus_platform():
    console.print("\n[bold cyan]=== Hapus Platform ===[/bold cyan]")
    tampilkan_platform()

    try:
        id_platform = int(input("Masukkan ID Platform yang ingin dihapus: ").strip())
    except ValueError:
        console.print("[red]ID harus berupa angka![/red]")
        return

    conn = get_connection()
    try:
        data = conn.execute(
            "SELECT * FROM platform WHERE id_platform = ?",
            (id_platform,),  
        ).fetchone()

        if not data:
            console.print("[red]Platform dengan ID tersebut tidak ditemukan![/red]")
            return

        konfirmasi = input(
            f"Yakin ingin menghapus '{data['nama_platform']}'? (y/n): "
        ).strip().lower()
        if konfirmasi != "y":
            console.print("[yellow]Penghapusan dibatalkan.[/yellow]")
            return

        conn.execute(
            "DELETE FROM platform WHERE id_platform = ?",
            (id_platform,),  
        )
        conn.commit()
        console.print("[green]Platform berhasil dihapus![/green]")
    except sqlite3.IntegrityError:
        console.print(
            "[red]Gagal: Platform tidak bisa dihapus karena masih dipakai oleh data game![/red]"
        )
    finally:
        conn.close()  


def menu_platform():
    while True:
        console.print("\n[bold blue]=== Menu Kelola Platform ===[/bold blue]")
        console.print("1. Lihat Daftar Platform")
        console.print("2. Tambah Platform")
        console.print("3. Ubah Platform")
        console.print("4. Hapus Platform")
        console.print("0. Kembali")

        pilihan = input("Pilih menu (0-4): ").strip()

        if pilihan == "1":
            tampilkan_platform()
        elif pilihan == "2":
            tambah_platform()  
        elif pilihan == "3":
            ubah_platform()  
        elif pilihan == "4":
            hapus_platform()  
        elif pilihan == "0":
            break
        else:
            console.print("[red]Pilihan tidak valid![/red]")

if __name__ == "__main__":
    menu_platform()