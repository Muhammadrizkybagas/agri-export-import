
from pathlib import Path
import pandas as pd

FILE = Path("data/referensi/kalender_panen.csv")

df = pd.read_csv(FILE)

print("=" * 65)
print("AUDIT KALENDER PANEN")
print("=" * 65)

print("\n1. STRUKTUR")
print("Jumlah baris:", len(df))
print("Jumlah kolom:", len(df.columns))
print("Kolom:", df.columns.tolist())

print("\n2. KOMODITAS")
print(df["commodity_name"].value_counts(dropna=False))

print("\n3. HS6")
print(df["hs6"].value_counts(dropna=False))

print("\n4. WILAYAH")
print(df["region_name"].value_counts(dropna=False))

print("\n5. STATUS KALENDER")
print(df["calendar_status"].value_counts(dropna=False))

print("\n6. NILAI KOSONG")
print(df.isna().sum())

print("\n7. VALIDASI BULAN")
for col in [
    "planting_month_start",
    "planting_month_end",
    "harvest_month_start",
    "harvest_month_end"
]:
    values = pd.to_numeric(df[col], errors="coerce")
    invalid = values.notna() & ~values.between(1, 12)

    print(
        f"{col}:",
        "nilai tidak valid =", invalid.sum(),
        "| kosong =", values.isna().sum()
    )

print("\n8. DUPLIKASI")
key = ["commodity_name", "hs6", "region_name", "season_name"]
print("Jumlah duplikasi:", df.duplicated(subset=key).sum())

print("\n9. DETAIL KALENDER")
print(df.to_string(index=False))

print("\n" + "=" * 65)
print("AUDIT SELESAI")
print("=" * 65)
