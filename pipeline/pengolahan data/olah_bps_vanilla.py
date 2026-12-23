
from pathlib import Path
import pandas as pd

OUTPUT_DIR = Path("data/referensi")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Data diambil dari Lampiran 12 Outlook Vanili 2024.
# Angka produksi 2024 merupakan estimasi Ditjen Perkebunan.
data = [
    ["NUSA TENGGARA TIMUR", 657],
    ["JAWA TIMUR", 274],
    ["JAWA BARAT", 129],
    ["SUMATERA UTARA", 131],
    ["SULAWESI UTARA", 72],
    ["SULAWESI SELATAN", 62],
]

df = pd.DataFrame(
    data,
    columns=["province_name", "production_ton"]
)

# Samakan satuan dengan kolom referensi sebelumnya:
# ton menjadi ribu ton; luas belum tersedia.
df["area_thousand_ha"] = None
df["production_thousand_ton"] = (
    df["production_ton"] / 1000
)

df["commodity_bps"] = "Vanili"
df["commodity_lite"] = "Vanilla"
df["region_status"] = "aktif"
df["reference_year"] = 2024
df["source_name"] = (
    "Outlook Komoditas Vanili 2024, "
    "Lampiran 12, halaman 78"
)

columns = [
    "province_name",
    "commodity_bps",
    "area_thousand_ha",
    "production_thousand_ton",
    "region_status",
    "reference_year",
    "source_name",
    "commodity_lite",
]

df = df[columns]

output_file = (
    OUTPUT_DIR / "wilayah_komoditas_vanilla.csv"
)

df.to_csv(output_file, index=False)

print("=" * 55)
print("REFERENSI WILAYAH VANILLA")
print("=" * 55)

print("Jumlah baris:", len(df))
print("Jumlah provinsi:", df["province_name"].nunique())
print("\nData produksi:")
print(
    df[["province_name", "production_thousand_ton"]]
    .to_string(index=False)
)

print("\nTotal produksi enam provinsi:",
      round(df["production_thousand_ton"].sum(), 3),
      "ribu ton")

print("\nLuas kosong:", df["area_thousand_ha"].isna().sum())
print("Duplikasi:", df.duplicated(
    ["province_name", "commodity_lite"]
).sum())

print("\nFile tersimpan:", output_file)
