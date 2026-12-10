
from pathlib import Path
import pandas as pd

FOLDER = Path("data/referensi")

FILE_LAMA = FOLDER / "wilayah_komoditas_lengkap.csv"
FILE_BARU = FOLDER / "wilayah_komoditas_perkebunan_tambahan.csv"

OUTPUT = FOLDER / "wilayah_komoditas_9_komoditas.csv"

# =====================================================
# 1. STANDARISASI NAMA PROVINSI
# =====================================================

province_mapping = {
    "DI YOGYAKARTA": "DI YOGYAKARTA",
    "D.I. YOGYAKARTA": "DI YOGYAKARTA",

    "KEP. BANGKA BELITUNG": "BANGKA BELITUNG",
    "KEPULAUAN BANGKA BELITUNG": "BANGKA BELITUNG",
    "BANGKA BELITUNG": "BANGKA BELITUNG",

    "KEP. RIAU": "KEPULAUAN RIAU",
    "KEPULAUAN RIAU": "KEPULAUAN RIAU",
}


def standardisasi_provinsi(df):
    df = df.copy()

    df["province_name"] = (
        df["province_name"]
        .astype(str)
        .str.strip()
        .str.upper()
        .replace(province_mapping)
    )

    return df


# =====================================================
# 2. BACA DATA
# =====================================================

lama = pd.read_csv(FILE_LAMA)
baru = pd.read_csv(FILE_BARU)

lama = standardisasi_provinsi(lama)
baru = standardisasi_provinsi(baru)

# =====================================================
# 3. GABUNGKAN DATA
# =====================================================

hasil = pd.concat(
    [lama, baru],
    ignore_index=True
)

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

# =====================================================
# 4. AUDIT DUPLIKASI
# =====================================================

duplikat = hasil[
    hasil.duplicated(
        ["province_name", "commodity_lite"],
        keep=False
    )
]

if not duplikat.empty:
    print("Ditemukan duplikasi setelah standarisasi:")
    print(
        duplikat[
            ["province_name", "commodity_lite", "source_name"]
        ].to_string(index=False)
    )

    raise ValueError(
        "Penggabungan dihentikan. Periksa duplikasi terlebih dahulu."
    )

# =====================================================
# 5. URUTKAN DAN SIMPAN
# =====================================================

hasil = hasil.sort_values(
    ["commodity_lite", "province_name"]
).reset_index(drop=True)

hasil.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 6. AUDIT HASIL
# =====================================================

print("\n" + "=" * 60)
print("REFERENSI WILAYAH 9 KOMODITAS - NAMA STANDAR")
print("=" * 60)

print("Jumlah baris:", len(hasil))
print("Jumlah provinsi:", hasil["province_name"].nunique())

print("\nDaftar provinsi:")
for p in sorted(hasil["province_name"].unique()):
    print("-", p)

print("\nJumlah wilayah per komoditas:")
print(
    hasil.groupby("commodity_lite")["province_name"].nunique()
)

print("\nDuplikasi:", hasil.duplicated(
    ["province_name", "commodity_lite"]
).sum())

print("\nProduksi kosong:", hasil["production_thousand_ton"].isna().sum())
print("Luas kosong:", hasil["area_thousand_ha"].isna().sum())

print("\nFile tersimpan:", OUTPUT)
