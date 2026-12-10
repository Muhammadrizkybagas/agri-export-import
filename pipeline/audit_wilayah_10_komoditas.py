
from pathlib import Path
import pandas as pd

FILE = Path("data/referensi/wilayah_komoditas_10_komoditas.csv")

df = pd.read_csv(FILE)

print("=" * 65)
print("AUDIT FINAL REFERENSI WILAYAH 10 KOMODITAS")
print("=" * 65)

# 1. Struktur data
print("\n1. STRUKTUR DATA")
print("Jumlah baris:", len(df))
print("Jumlah kolom:", len(df.columns))
print("Nama kolom:", df.columns.tolist())

# 2. Cakupan wilayah dan komoditas
print("\n2. CAKUPAN WILAYAH")
print("Provinsi unik:", df["province_name"].nunique())

print("\nDaftar provinsi:")
for province in sorted(df["province_name"].dropna().unique()):
    print("-", province)

print("\nJumlah wilayah per komoditas:")
print(df["commodity_lite"].value_counts().sort_index())

# 3. Duplikasi
print("\n3. PEMERIKSAAN DUPLIKASI")

duplicate = df.duplicated(
    subset=["province_name", "commodity_lite"],
    keep=False
)

print("Jumlah baris duplikat:", duplicate.sum())

if duplicate.any():
    print("\nDetail duplikasi:")
    print(
        df.loc[duplicate]
        .sort_values(["commodity_lite", "province_name"])
        .to_string(index=False)
    )
else:
    print("Tidak ditemukan duplikasi.")

# 4. Nilai kosong
print("\n4. PEMERIKSAAN NILAI KOSONG")
print(df.isna().sum())

# 5. Validasi nilai numerik
print("\n5. VALIDASI NILAI NUMERIK")

numeric_cols = [
    "area_thousand_ha",
    "production_thousand_ton"
]

numeric_data = {}

for col in numeric_cols:
    values = pd.to_numeric(df[col], errors="coerce")
    numeric_data[col] = values

    invalid = df[col].notna() & values.isna()

    print(f"\n{col}")
    print("Nilai tidak valid:", invalid.sum())
    print("Nilai negatif:", (values.dropna() < 0).sum())
    print("Nilai nol:", (values.dropna() == 0).sum())
    print("Nilai kosong:", values.isna().sum())

# 6. Tahun referensi
print("\n6. TAHUN REFERENSI")
print(
    df["reference_year"]
    .value_counts(dropna=False)
    .sort_index()
)

# 7. Status wilayah
print("\n7. STATUS WILAYAH")
print(df["region_status"].value_counts(dropna=False))

print("\nStatus per komoditas:")
print(
    pd.crosstab(
        df["commodity_lite"],
        df["region_status"],
        margins=True
    )
)

# 8. Sumber data
print("\n8. SUMBER DATA PER KOMODITAS")

for commodity, group in df.groupby("commodity_lite"):
    print(f"\n{commodity}:")

    for source in group["source_name"].dropna().unique():
        print("-", source)

# 9. Pemeriksaan khusus Vanilla
print("\n9. PEMERIKSAAN KHUSUS VANILLA")

vanilla = df[
    df["commodity_lite"].astype(str).str.strip().str.lower()
    == "vanilla"
]

print("Jumlah wilayah:", len(vanilla))
print(
    "Produksi kosong:",
    vanilla["production_thousand_ton"].isna().sum()
)
print(
    "Luas kosong:",
    vanilla["area_thousand_ha"].isna().sum()
)
print(
    "Tahun:",
    vanilla["reference_year"].unique()
)

# 10. Ringkasan validasi
print("\n10. RINGKASAN VALIDASI")

production = numeric_data["production_thousand_ton"]
area = numeric_data["area_thousand_ha"]

checks = {
    "Jumlah provinsi 38": df["province_name"].nunique() == 38,
    "Jumlah komoditas 10": df["commodity_lite"].nunique() == 10,
    "Tidak ada duplikasi": duplicate.sum() == 0,
    "Tidak ada produksi negatif": production.dropna().ge(0).all(),
    "Tidak ada luas negatif": area.dropna().ge(0).all(),
    "Tidak ada nilai produksi tidak valid": (
        (df["production_thousand_ton"].notna() & production.isna()).sum() == 0
    ),
    "Tidak ada nilai luas tidak valid": (
        (df["area_thousand_ha"].notna() & area.isna()).sum() == 0
    ),
    "Vanilla memiliki 6 wilayah": len(vanilla) == 6,
    "Seluruh tahun referensi 2024": (
        df["reference_year"].notna().all()
        and df["reference_year"].astype(str).eq("2024").all()
    ),
}

for name, result in checks.items():
    print(f"{'LULUS' if result else 'PERIKSA'} - {name}")

print("\n" + "=" * 65)
print("AUDIT SELESAI")
print("=" * 65)
