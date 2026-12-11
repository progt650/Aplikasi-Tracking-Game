from rich.console import Console

console = Console()

# Dictionary untuk mengatur warna teks status pada tabel Rich
WARNA_STATUS = {
    "Belum Dimainkan": "dim white",
    "Sedang Dimainkan": "bold yellow",
    "Selesai": "bold green",
    "Wishlist": "bold cyan",
    "Dropped": "bold red",
}


def format_status(status: str) -> str:
    """Memberikan warna Rich sesuai status game."""
    warna = WARNA_STATUS.get(status, "white")
    return f"[{warna}]{status}[/{warna}]"


def input_teks_wajib(pesan: str) -> str:
    """Memvalidasi agar input teks tidak boleh kosong."""
    while True:
        nilai = input(pesan).strip()
        if not nilai:
            console.print("[bold red]Input tidak boleh kosong! Silakan coba lagi.[/bold red]")
        else:
            return nilai


def input_angka_valid(
    pesan: str,
    min_val: int | None = None,
    max_val: int | None = None,
    opsional: bool = False,
) -> int | None:
    """Memvalidasi input angka bulat dengan batas minimal/maksimal."""
    while True:
        teks = input(pesan).strip()
        if opsional and teks == "":
            return None

        if not teks.isdigit():
            console.print("[bold red]Input harus berupa angka valid![/bold red]")
            continue

        angka = int(teks)
        if min_val is not None and angka < min_val:
            console.print(f"[bold red]Angka minimal adalah {min_val}.[/bold red]")
        elif max_val is not None and angka > max_val:
            console.print(f"[bold red]Angka maksimal adalah {max_val}.[/bold red]")
        else:
            return angka


def fetch_all_dict(cursor) -> list[dict]:
    """Mengubah semua baris hasil query SQLite menjadi list of dict."""
    kolom = [desc[0] for desc in cursor.description]
    return [dict(zip(kolom, row)) for row in cursor.fetchall()]


def fetch_one_dict(cursor) -> dict | None:
    """Mengubah satu baris hasil query SQLite menjadi dict."""
    row = cursor.fetchone()
    if row is None:
        return None
    kolom = [desc[0] for desc in cursor.description]
    return dict(zip(kolom, row))
