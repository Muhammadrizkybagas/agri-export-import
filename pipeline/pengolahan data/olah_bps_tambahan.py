
from pathlib import Path
import pandas as pd

FOLDER = Path("data/raw/bps")
OUTPUT = Path("data/referensi")

FILE_PADI = FOLDER / (
    "Luas Panen, Produktivitas, dan Produksi Padi Menurut Provinsi, 2024.csv"
)

FILE_BUAH = FOLDER / (
    "Produksi Tanaman Buah-buahan dan Sayuran Tahunan Menurut Provinsi "
    "dan Jenis Tanaman, 2024.csv"
)

def status_wilayah(nilai):
    if pd.isna(nilai):
        return "perlu_verifikasi"
    elif nilai > 0:
        return "aktif"
    else:
        return "nol_pada_indikator"


def angka(nilai):
    return pd.to_numeric(
        nilai.astype(str).str.strip().replace("-", pd.NA),
        errors="coerce"
    )


# =========================================================
# 1. OLAH DATA PADI
# =========================================================

print("Mengolah data padi...")

df_padi = pd.read_csv(FILE_PADI)

df_padi.columns = df_padi.columns.str.strip()

df_padi = df_padi[
    df_padi["Provinsi"].notna()
].copy()

df_padi["Provinsi"] = df_padi["Provinsi"].astype(str).str.strip()

# Menghapus agregat nasional
df_padi = df_padi[
    df_padi["Provinsi"].str.upper() != "INDONESIA"
].copy()

df_padi["production_ton"] = angka(
    df_padi["Rekap Produksi Padi (ton) (Ton)"]
)

df_padi["harvest_area_ha"] = angka(
    df_padi["Luas Panen Tanaman Padi (ha) (Ha)"]
)

df_padi["productivity_ku_per_ha"] = angka(
    df_padi["Produktivitas Tanaman Padi (ku/ha) (Ku/ha)"]
)

hasil_padi = pd.DataFrame({
    "province_name": df_padi["Provinsi"],
    "commodity_name": "Rice",
    "commodity_detail": "Padi",
    "production_ton": df_padi["production_ton"],
    "harvest_area_ha": df_padi["harvest_area_ha"],
    "productivity_ku_per_ha": df_padi["productivity_ku_per_ha"],
    "source_indicator": "Produksi padi sebagai proxy wilayah penghasil beras",
})

hasil_padi["region_status"] = hasil_padi["production_ton"].apply(
    status_wilayah
)


# =========================================================
# 2. OLAH DATA MANGGA DAN MANGGIS
# =========================================================

print("Mengolah data mangga dan manggis...")

df_buah = pd.read_csv(FILE_BUAH)

df_buah.columns = df_buah.columns.str.strip()

df_buah = df_buah[
    df_buah["Provinsi"].notna()
].copy()

df_buah["Provinsi"] = df_buah["Provinsi"].astype(str).str.strip()

# Menghapus agregat nasional dan baris keterangan
df_buah = df_buah[
    ~df_buah["Provinsi"].str.upper().isin(
        ["INDONESIA", "KETERANGAN", "ANGKA TETAP"]
    )
].copy()

# Kolom produksi dalam satuan kuintal
kolom_mangga = "Produksi Mangga (kuintal) (Kw)"
kolom_manggis = "Produksi Manggis (kuintal) (Kw)"

# Kuintal ke ton: dibagi 10
produksi_mangga = angka(df_buah[kolom_mangga]) / 10
produksi_manggis = angka(df_buah[kolom_manggis]) / 10

hasil_mangga = pd.DataFrame({
    "province_name": df_buah["Provinsi"],
    "commodity_name": "Mango/mangosteen",
    "commodity_detail": "Mangga",
    "production_ton": produksi_mangga,
    "harvest_area_ha": pd.NA,
    "productivity_ku_per_ha": pd.NA,
    "source_indicator": "Produksi mangga BPS",
})

hasil_manggis = pd.DataFrame({
    "province_name": df_buah["Provinsi"],
    "commodity_name": "Mango/mangosteen",
    "commodity_detail": "Manggis",
    "production_ton": produksi_manggis,
    "harvest_area_ha": pd.NA,
    "productivity_ku_per_ha": pd.NA,
    "source_indicator": "Produksi manggis BPS",
})

hasil_mangga["region_status"] = hasil_mangga["production_ton"].apply(
    status_wilayah
)

hasil_manggis["region_status"] = hasil_manggis["production_ton"].apply(
    status_wilayah
)


# =========================================================
# 3. GABUNGKAN DATA TAMBAHAN
# =========================================================

hasil = pd.concat(
    [hasil_padi, hasil_mangga, hasil_manggis],
    ignore_index=True
)

# Rapikan tipe data
for kolom in [
    "production_ton",
    "harvest_area_ha",
    "productivity_ku_per_ha"
]:
    hasil[kolom] = pd.to_numeric(hasil[kolom], errors="coerce")

hasil = hasil.sort_values(
    ["commodity_name", "province_name", "commodity_detail"]
).reset_index(drop=True)

OUTPUT.mkdir(parents=True, exist_ok=True)

path_output = OUTPUT / "wilayah_komoditas_tambahan.csv"
hasil.to_csv(path_output, index=False, encoding="utf-8-sig")


# =========================================================
# 4. AUDIT HASIL
# =========================================================

print("\n" + "=" * 55)
print("HASIL PENGOLAHAN REFERENSI BPS TAMBAHAN")
print("=" * 55)

print("Jumlah baris:", len(hasil))
print("Jumlah provinsi:", hasil["province_name"].nunique())

print("\nJumlah baris per komoditas dan detail:")
print(
    hasil.groupby(
        ["commodity_name", "commodity_detail"]
    ).size()
)

print("\nStatus wilayah:")
print(
    hasil.groupby(
        ["commodity_name", "commodity_detail", "region_status"]
    ).size()
)

print("\nDuplikasi:")
print(
    hasil.duplicated(
        ["province_name", "commodity_name", "commodity_detail"]
    ).sum()
)

print("\nNilai produksi kosong:")
print(hasil["production_ton"].isna().sum())

print("\nFile tersimpan:", path_output)
