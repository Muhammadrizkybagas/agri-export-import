
from pathlib import Path
import pandas as pd

FILE = Path("data/referensi/wilayah_komoditas_10_komoditas.csv")

df = pd.read_csv(FILE)

vanilla = df[
    df["commodity_lite"].astype(str).str.strip().str.lower() == "vanilla"
].copy()

print("=" * 65)
print("AUDIT KHUSUS REFERENSI WILAYAH VANILLA")
print("=" * 65)

print("\n1. Jumlah data")
print("Jumlah baris:", len(vanilla))
print("Jumlah provinsi:", vanilla["province_name"].nunique())

print("\n2. Detail data Vanilla")
kolom = [
    "province_name",
    "area_thousand_ha",
    "production_thousand_ton",
    "region_status",
    "reference_year",
    "source_name",
]

kolom_tersedia = [c for c in kolom if c in vanilla.columns]
print(vanilla[kolom_tersedia].to_string(index=False))

print("\n3. Pemeriksaan nilai kosong")
print(vanilla[kolom_tersedia].isna().sum())

print("\n4. Tahun referensi")
if "reference_year" in vanilla.columns:
    print(vanilla["reference_year"].value_counts(dropna=False))

print("\n5. Sumber data")
if "source_name" in vanilla.columns:
    print(vanilla["source_name"].value_counts(dropna=False))

print("\n6. Status wilayah")
if "region_status" in vanilla.columns:
    print(vanilla["region_status"].value_counts(dropna=False))

print("\n" + "=" * 65)
print("AUDIT SELESAI")
print("=" * 65)
