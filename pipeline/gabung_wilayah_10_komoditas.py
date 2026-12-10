
from pathlib import Path
import pandas as pd

FOLDER = Path("data/referensi")

file_9 = FOLDER / "wilayah_komoditas_9_komoditas.csv"
file_vanilla = FOLDER / "wilayah_komoditas_vanilla.csv"

output_file = FOLDER / "wilayah_komoditas_10_komoditas.csv"

df9 = pd.read_csv(file_9)
df_vanilla = pd.read_csv(file_vanilla)

df = pd.concat(
    [df9, df_vanilla],
    ignore_index=True
)

key = ["province_name", "commodity_lite"]

duplicates = df[df.duplicated(key, keep=False)]

if not duplicates.empty:
    print("Ditemukan duplikasi:")
    print(duplicates[key].to_string(index=False))
    raise ValueError("Penggabungan dihentikan karena ada duplikasi.")

df.to_csv(output_file, index=False)

print("=" * 60)
print("REFERENSI WILAYAH 10 KOMODITAS")
print("=" * 60)

print("Jumlah baris:", len(df))
print("Jumlah provinsi:", df["province_name"].nunique())

print("\nJumlah wilayah per komoditas:")
print(df.groupby("commodity_lite")["province_name"].nunique())

print("\nDuplikasi:", df.duplicated(key).sum())
print("Produksi kosong:", df["production_thousand_ton"].isna().sum())
print("Luas kosong:", df["area_thousand_ha"].isna().sum())

print("\nFile tersimpan:", output_file)
