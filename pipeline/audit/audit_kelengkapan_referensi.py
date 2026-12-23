
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "data"

FOLDERS = [
    ROOT / "raw" / "comtrade",
    ROOT / "raw" / "referensi",
    ROOT / "raw" / "bps",
    ROOT / "raw" / "pink_sheet",
    ROOT / "raw" / "kurs",
    ROOT / "referensi",
]

EXPECTED_FILES = [
    "data/raw/comtrade/comtrade_2024_X.parquet",
    "data/raw/comtrade/comtrade_2024_M.parquet",
    "data/raw/pink_sheet/world_bank_pink_sheet_monthly.xlsx",
    "data/referensi/harga_dunia.csv",
    "data/raw/referensi/jisdor_historis.xlsx",
    "data/raw/kurs/kurs_usd_idr.csv",
    "data/referensi/wilayah_komoditas_10_komoditas.csv",
    "data/referensi/kalender_panen.csv",
]

print("=" * 70)
print("AUDIT KELENGKAPAN FILE REFERENSI DEVELOPER 1")
print("=" * 70)

print("\n1. PEMERIKSAAN FILE UTAMA")

for file_name in EXPECTED_FILES:
    path = Path(file_name)

    if path.exists():
        size_kb = path.stat().st_size / 1024
        print(f"[TERSEDIA] {file_name} ({size_kb:.2f} KB)")
    else:
        print(f"[BELUM ADA] {file_name}")

print("\n2. INVENTARISASI FOLDER")

for folder in FOLDERS:
    print(f"\nFolder: {folder}")

    if not folder.exists():
        print("Folder belum tersedia.")
        continue

    files = sorted(
        path for path in folder.rglob("*")
        if path.is_file()
    )

    if not files:
        print("Belum ada file.")
        continue

    for path in files:
        size_kb = path.stat().st_size / 1024
        print(f"- {path} ({size_kb:.2f} KB)")

print("\n3. PENCARIAN FILE FAOSTAT")

faostat_files = []

for folder in [ROOT / "raw", ROOT / "referensi"]:
    if folder.exists():
        for path in folder.rglob("*"):
            if path.is_file() and "faostat" in path.name.lower():
                faostat_files.append(path)

if faostat_files:
    for path in faostat_files:
        print("[DITEMUKAN]", path)
else:
    print("[BELUM DITEMUKAN] File dengan nama FAOSTAT.")

print("\n" + "=" * 70)
print("AUDIT INVENTARISASI SELESAI")
print("=" * 70)
