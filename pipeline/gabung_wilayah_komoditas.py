
from pathlib import Path
import pandas as pd

FOLDER = Path("data/referensi")

FILE_LITE = FOLDER / "wilayah_komoditas_lite.csv"
FILE_TAMBAHAN = FOLDER / "wilayah_komoditas_tambahan.csv"

OUTPUT = FOLDER / "wilayah_komoditas_lengkap.csv"

# =====================================================
# 1. BACA REFERENSI LITE SEBELUMNYA
# =====================================================

df_lite = pd.read_csv(FILE_LITE)

df_lite["province_name"] = (
    df_lite["province_name"].astype(str).str.strip().str.upper()
)

df_lite["commodity_lite"] = df_lite["commodity_lite"].str.strip()

# =====================================================
# 2. BACA REFERENSI TAMBAHAN
# =====================================================

df = pd.read_csv(FILE_TAMBAHAN)

df["province_name"] = (
    df["province_name"].astype(str).str.strip().str.upper()
)

# =====================================================
# 3. BENTUK REFERENSI RICE
# =====================================================

rice = df[df["commodity_name"] == "Rice"].copy()

rice_result = pd.DataFrame({
    "province_name": rice["province_name"],
    "commodity_bps": "Padi (proxy beras)",
    "area_thousand_ha": rice["harvest_area_ha"] / 1000,
    "production_thousand_ton": rice["production_ton"] / 1000,
    "region_status": rice["region_status"],
    "reference_year": 2024,
    "source_name": "BPS - Luas Panen, Produktivitas, dan Produksi Padi 2024",
    "commodity_lite": "Rice",
})

# =====================================================
# 4. BENTUK REFERENSI MANGO/MANGOSTEEN
# =====================================================

buah = df[
    df["commodity_name"] == "Mango/mangosteen"
].copy()

# Pisahkan data mangga dan manggis
mangga = buah[
    buah["commodity_detail"] == "Mangga"
][["province_name", "production_ton"]].rename(
    columns={"production_ton": "produksi_mangga"}
)

manggis = buah[
    buah["commodity_detail"] == "Manggis"
][["province_name", "production_ton"]].rename(
    columns={"production_ton": "produksi_manggis"}
)

# Gabungkan berdasarkan provinsi
buah_gabungan = mangga.merge(
    manggis,
    on="province_name",
    how="outer"
)

# Jumlahkan produksi yang tersedia.
# Jika salah satu komponen kosong, hasil tetap memakai
# nilai yang tersedia, tetapi statusnya perlu diverifikasi.
buah_gabungan["production_ton"] = buah_gabungan[
    ["produksi_mangga", "produksi_manggis"]
].sum(axis=1, min_count=1)

buah_gabungan["region_status"] = "aktif"

data_tidak_lengkap = (
    buah_gabungan["produksi_mangga"].isna()
    | buah_gabungan["produksi_manggis"].isna()
)

buah_gabungan.loc[
    data_tidak_lengkap, "region_status"
] = "perlu_verifikasi"

mango_result = pd.DataFrame({
    "province_name": buah_gabungan["province_name"],
    "commodity_bps": "Mangga + Manggis",
    "area_thousand_ha": pd.NA,
    "production_thousand_ton": (
        buah_gabungan["production_ton"] / 1000
    ),
    "region_status": buah_gabungan["region_status"],
    "reference_year": 2024,
    "source_name": (
        "BPS - Produksi Tanaman Buah-buahan dan Sayuran Tahunan 2024"
    ),
    "commodity_lite": "Mango/mangosteen",
})

# =====================================================
# 5. GABUNGKAN SEMUA REFERENSI
# =====================================================

hasil = pd.concat(
    [
        df_lite,
        rice_result,
        mango_result
    ],
    ignore_index=True
)

# Pastikan urutan kolom konsisten
kolom = [
    "province_name",
    "commodity_bps",
    "area_thousand_ha",
    "production_thousand_ton",
    "region_status",
    "reference_year",
    "source_name",
    "commodity_lite",
]

hasil = hasil[kolom]

# Rapikan tipe data
hasil["area_thousand_ha"] = pd.to_numeric(
    hasil["area_thousand_ha"], errors="coerce"
)

hasil["production_thousand_ton"] = pd.to_numeric(
    hasil["production_thousand_ton"], errors="coerce"
)

hasil["reference_year"] = pd.to_numeric(
    hasil["reference_year"], errors="coerce"
).astype("Int64")

hasil = hasil.sort_values(
    ["commodity_lite", "province_name"]
).reset_index(drop=True)

# =====================================================
# 6. SIMPAN HASIL
# =====================================================

hasil.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 7. AUDIT HASIL AKHIR
# =====================================================

print("\n" + "=" * 60)
print("REFERENSI WILAYAH KOMODITAS LENGKAP")
print("=" * 60)

print("Jumlah baris:", len(hasil))
print("Jumlah provinsi:", hasil["province_name"].nunique())

print("\nJumlah wilayah per komoditas:")
print(
    hasil.groupby("commodity_lite")["province_name"].nunique()
)

print("\nJumlah baris per komoditas:")
print(hasil["commodity_lite"].value_counts())

print("\nStatus wilayah:")
print(
    hasil.groupby(
        ["commodity_lite", "region_status"]
    ).size()
)

print("\nDuplikasi provinsi-komoditas:")
print(
    hasil.duplicated(
        ["province_name", "commodity_lite"]
    ).sum()
)

print("\nNilai produksi kosong:")
print(hasil["production_thousand_ton"].isna().sum())

print("\nFile tersimpan:", OUTPUT)
