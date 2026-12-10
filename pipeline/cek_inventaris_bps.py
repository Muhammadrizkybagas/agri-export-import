
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

FOLDERS = [
    ROOT / "data" / "raw" / "bps",
    ROOT / "data" / "referensi"
]

print("=" * 75)
print("INVENTARISASI FILE BPS DAN REFERENSI")
print("=" * 75)

for folder in FOLDERS:
    print(f"\nFOLDER: {folder.relative_to(ROOT)}")

    if not folder.exists():
        print("[TIDAK DITEMUKAN]")
        continue

    files = sorted(
        file for file in folder.iterdir()
        if file.is_file()
    )

    if not files:
        print("Folder kosong.")
        continue

    for file in files:
        size_kb = round(file.stat().st_size / 1024, 2)
        suffix = file.suffix.lower()

        row_info = ""

        if suffix == ".csv":
            try:
                data = pd.read_csv(file)
                row_info = f" | Baris: {len(data)}"
            except Exception as e:
                row_info = f" | Gagal membaca CSV: {e}"

        print(
            f"- {file.name}"
            f" | Format: {suffix}"
            f" | Ukuran: {size_kb} KB"
            f"{row_info}"
        )

print("\n" + "=" * 75)
print("INVENTARISASI SELESAI")
print("=" * 75)
