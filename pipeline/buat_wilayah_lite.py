
from pathlib import Path
import pandas as pd

INPUT = Path("data/referensi/wilayah_komoditas.csv")
OUTPUT = Path("data/referensi/wilayah_komoditas_lite.csv")

df = pd.read_csv(INPUT)

# Pemetaan nama komoditas BPS ke komoditas Lite
mapping = {
    "Kopi": "Coffee",
    "Teh": "Tea",
    "Kakao": "Cocoa",
    "Karet": "Natural rubber",
    "Kelapa Sawit": "Palm oil",
}

# Ambil hanya komoditas yang sesuai dengan daftar Lite
lite = df[df["commodity_name"].isin(mapping.keys())].copy()

lite["commodity_lite"] = lite["commodity_name"].map(mapping)

# Simpan hanya wilayah yang memiliki luas dan produksi positif
lite = lite[lite["region_status"] == "aktif"].copy()

lite["source_name"] = "BPS - Statistik Perkebunan 2024"
lite["reference_year"] = 2024

lite = lite.rename(columns={
    "commodity_name": "commodity_bps",
    "province_name": "province_name"
})

lite = lite.sort_values(
    ["commodity_lite", "province_name"]
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
lite.to_csv(OUTPUT, index=False)

print("=" * 60)
print("REFERENSI WILAYAH KOMODITAS LITE")
print("=" * 60)

print("Jumlah baris:", len(lite))
print("Jumlah provinsi:", lite["province_name"].nunique())

print("\nJumlah wilayah per komoditas:")
print(
    lite.groupby("commodity_lite")["province_name"]
    .nunique()
    .to_string()
)

print("\nFile tersimpan:", OUTPUT)
