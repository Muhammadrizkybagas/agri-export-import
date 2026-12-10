
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "data" / "raw" / "faostat"
    / "faostat_indonesia_2024.csv"
)

OUTPUT_DIR = ROOT / "data" / "referensi"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "faostat_10_komoditas_2024.csv"
SUMMARY_FILE = OUTPUT_DIR / "audit_faostat_10_komoditas.csv"

# Pemetaan nama komoditas proyek ke nama FAOSTAT
COMMODITY_MAPPING = {
    "Coffee": "Coffee, green",
    "Tea": "Tea leaves",
    "Pepper": "Pepper (Piper spp.), raw",
    "Vanilla": "Vanilla, raw",
    "Cloves": "Cloves (whole stems), raw",
    "Cocoa": "Cocoa beans",
    "Mango/mangosteen": "Mangoes, guavas and mangosteens",
    "Natural rubber": "Natural rubber in primary forms",
    "Palm oil": "Oil palm fruit",
    "Rice": "Rice"
}

print("=" * 70)
print("FILTER FAOSTAT - 10 KOMODITAS")
print("=" * 70)

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"File tidak ditemukan: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE)

# 1. Filter komoditas
reverse_mapping = {
    faostat_name: commodity
    for commodity, faostat_name in COMMODITY_MAPPING.items()
}

df["commodity_lite"] = df["Item"].map(reverse_mapping)

filtered = df[df["commodity_lite"].notna()].copy()

# 2. Pilih kolom penting
columns = [
    "Area Code",
    "Area Code (M49)",
    "Area",
    "Item Code",
    "Item Code (CPC)",
    "Item",
    "Element Code",
    "Element",
    "Year",
    "Unit",
    "Value",
    "Flag",
    "Note",
    "commodity_lite"
]

filtered = filtered[columns]

# 3. Audit ketersediaan elemen
summary = (
    filtered
    .groupby(
        ["commodity_lite", "Item", "Element", "Unit"],
        dropna=False
    )
    .agg(
        jumlah_baris=("Value", "size"),
        jumlah_nilai_tersedia=("Value", "count"),
        nilai_min=("Value", "min"),
        nilai_max=("Value", "max")
    )
    .reset_index()
)

# 4. Audit duplikasi
duplicate_columns = [
    "Area Code",
    "Item Code",
    "Element Code",
    "Year"
]

duplicate_count = filtered.duplicated(
    subset=duplicate_columns
).sum()

# 5. Simpan hasil
filtered.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

summary.to_csv(
    SUMMARY_FILE,
    index=False,
    encoding="utf-8-sig"
)

# 6. Tampilkan hasil
print("\nHASIL FILTER")
print("-" * 70)

print(f"Total baris FAOSTAT awal : {len(df):,}")
print(f"Total baris hasil filter: {len(filtered):,}")
print(f"Komoditas ditemukan     : {filtered['commodity_lite'].nunique()}")
print(f"Komoditas target        : {len(COMMODITY_MAPPING)}")
print(f"Duplikasi kombinasi     : {duplicate_count}")

print("\nSTATUS 10 KOMODITAS")
for commodity, faostat_name in COMMODITY_MAPPING.items():
    found = filtered[filtered["commodity_lite"] == commodity]

    if found.empty:
        print(f"[TIDAK DITEMUKAN] {commodity} -> {faostat_name}")
    else:
        print(
            f"[TERSEDIA] {commodity} -> {faostat_name} "
            f"({len(found)} baris)"
        )

print("\nRINCIAN ELEMEN DAN SATUAN")
print(summary.to_string(index=False))

print("\nFLAG DATA")
print(filtered["Flag"].value_counts(dropna=False).to_string())

print("\nFILE OUTPUT")
print(OUTPUT_FILE)
print(SUMMARY_FILE)

print("\n" + "=" * 70)
print("FILTER DAN AUDIT SELESAI")
print("=" * 70)
