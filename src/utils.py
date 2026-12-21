from rich.console import Console

console = Console()

# Dictionary warna status sesuai CHECK constraint di sql/01_schema.sql
WARNA_STATUS = {
    "Backlog": "dim white",
    "Playing": "bold yellow",
    "Completed": "bold green",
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


def input_rating_valid(pesan: str, opsional: bool = True) -> float | None:
    """Memvalidasi input rating desimal 1.0 - 10.0."""
    while True:
        teks = input(pesan).strip()
        if opsional and teks == "":
            return None
        try:
            nilai = float(teks)
        except ValueError:
            console.print("[bold red]Rating harus berupa angka (contoh: 8.5)![/bold red]")
            continue

        if nilai < 1.0 or nilai > 10.0:
            console.print("[bold red]Rating harus antara 1.0 sampai 10.0.[/bold red]")
        else:
            return nilai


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