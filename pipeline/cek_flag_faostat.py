
from pathlib import Path
import zipfile
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

ZIP_FILE = (
    ROOT / "data" / "raw" / "faostat"
    / "Production_Crops_Livestock_E_All_Data_(Normalized).zip"
)

OUTPUT_FILE = (
    ROOT / "data" / "referensi"
    / "referensi_flag_faostat.csv"
)

FLAG_FILE = "Production_Crops_Livestock_E_Flags.csv"

print("=" * 65)
print("PEMERIKSAAN REFERENSI FLAG FAOSTAT")
print("=" * 65)

with zipfile.ZipFile(ZIP_FILE, "r") as arsip:

    if FLAG_FILE not in arsip.namelist():
        raise FileNotFoundError(
            f"File referensi tidak ditemukan: {FLAG_FILE}"
        )

    with arsip.open(FLAG_FILE) as file:
        flags = pd.read_csv(file)

print("\nKolom referensi:")
print(flags.columns.tolist())

print("\nIsi referensi flag:")
print(flags.to_string(index=False))

flags.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print(f"\nFile disimpan: {OUTPUT_FILE}")
print("\nPEMERIKSAAN SELESAI")
