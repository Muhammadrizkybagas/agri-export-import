
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "data" / "referensi"
    / "faostat_10_komoditas_2024_lengkap.csv"
)

OUTPUT_FILE = (
    ROOT / "data" / "referensi"
    / "detail_data_flag_non_official.csv"
)

df = pd.read_csv(INPUT_FILE)

print("=" * 75)
print("PEMERIKSAAN DETAIL FLAG FAOSTAT NON-OFFICIAL")
print("=" * 75)

# Data yang bukan angka resmi
non_official = df[df["Flag"] != "A"].copy()

kolom = [
    "Item",
    "Element",
    "Year",
    "Unit",
    "Value",
    "Flag",
    "flag_description"
]

print("\n1. DAFTAR DATA NON-OFFICIAL")
print(non_official[kolom].to_string(index=False))

print("\n2. JUMLAH DATA NON-OFFICIAL PER FLAG")
print(
    non_official.groupby(
        ["Flag", "flag_description"]
    ).size().reset_index(name="jumlah_data").to_string(index=False)
)

print("\n3. JUMLAH DATA NON-OFFICIAL PER KOMODITAS")
print(
    non_official.groupby("Item")
    .size()
    .reset_index(name="jumlah_data")
    .to_string(index=False)
)

non_official.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\nFile disimpan:", OUTPUT_FILE)
print("\nPEMERIKSAAN SELESAI")
