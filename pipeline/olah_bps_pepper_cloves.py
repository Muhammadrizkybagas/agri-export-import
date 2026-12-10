
from pathlib import Path
import pandas as pd

OUTPUT_DIR = Path("data/referensi")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Format: (provinsi, luas_total_ha, produksi_ton)
# None berarti tanda "-" pada tabel sumber BPS.

pepper_data = [
    ("Aceh", 878, 254),
    ("Sumatera Utara", 337, 279),
    ("Sumatera Barat", 46, 9),
    ("Riau", None, None),
    ("Jambi", 43, 11),
    ("Sumatera Selatan", 11271, 4875),
    ("Bengkulu", 4063, 1429),
    ("Lampung", 45048, 15791),
    ("Bangka Belitung", 28097, 12009),
    ("Kepulauan Riau", 194, 32),
    ("DKI Jakarta", None, None),
    ("Jawa Barat", 2268, 862),
    ("Jawa Tengah", 2166, 583),
    ("D.I. Yogyakarta", 18, 6),
    ("Jawa Timur", 436, 148),
    ("Banten", 838, 270),
    ("Bali", None, None),
    ("Nusa Tenggara Barat", 34, 4),
    ("Nusa Tenggara Timur", 729, 208),
    ("Kalimantan Barat", 10201, 4428),
    ("Kalimantan Tengah", 383, 167),
    ("Kalimantan Selatan", 326, 114),
    ("Kalimantan Timur", 6193, 4797),
    ("Kalimantan Utara", 935, 208),
    ("Sulawesi Utara", None, None),
    ("Sulawesi Tengah", 3257, 618),
    ("Sulawesi Selatan", 17329, 6216),
    ("Sulawesi Tenggara", 15855, 5267),
    ("Gorontalo", 26, None),
    ("Sulawesi Barat", 1082, 310),
    ("Maluku", None, None),
    ("Maluku Utara", 6, 1),
    ("Papua Barat", None, None),
    ("Papua Barat Daya", 40, None),
    ("Papua", 20, 1),
    ("Papua Selatan", 19, 2),
    ("Papua Tengah", 3, None),
    ("Papua Pegunungan", None, None),
]

cloves_data = [
    ("Aceh", 25092, 5542),
    ("Sumatera Utara", 3969, 2008),
    ("Sumatera Barat", 9879, 2428),
    ("Riau", None, None),
    ("Jambi", 190, 27),
    ("Sumatera Selatan", 373, 89),
    ("Bengkulu", 1348, 161),
    ("Lampung", 8214, 2127),
    ("Bangka Belitung", 12, 3),
    ("Kepulauan Riau", 15373, 2327),
    ("DKI Jakarta", None, None),
    ("Jawa Barat", 35028, 10517),
    ("Jawa Tengah", 33162, 5299),
    ("D.I. Yogyakarta", 3107, 856),
    ("Jawa Timur", 37270, 8258),
    ("Banten", 12939, 2633),
    ("Bali", 15484, 2413),
    ("Nusa Tenggara Barat", 2827, 216),
    ("Nusa Tenggara Timur", 19656, 3894),
    ("Kalimantan Barat", 866, 333),
    ("Kalimantan Tengah", 8, None),
    ("Kalimantan Selatan", 303, 37),
    ("Kalimantan Timur", 7, 1),
    ("Kalimantan Utara", 156, 6),
    ("Sulawesi Utara", 72983, 13458),
    ("Sulawesi Tengah", 77515, 25833),
    ("Sulawesi Selatan", 69578, 23202),
    ("Sulawesi Tenggara", 35220, 16534),
    ("Gorontalo", 13595, 1065),
    ("Sulawesi Barat", 3927, 1251),
    ("Maluku", 47327, 21975),
    ("Maluku Utara", 26589, 4786),
    ("Papua Barat", 77, 5),
    ("Papua Barat Daya", 16, 1),
    ("Papua", 178, 21),
    ("Papua Selatan", 57, 5),
    ("Papua Tengah", 88, 10),
    ("Papua Pegunungan", None, None),
]


def buat_dataframe(data, commodity, nama_bps):
    df = pd.DataFrame(
        data,
        columns=[
            "province_name",
            "area_ha",
            "production_ton"
        ]
    )

    df["province_name"] = (
        df["province_name"].str.strip().str.upper()
    )

    df["region_status"] = df["production_ton"].apply(
        lambda x: "aktif" if pd.notna(x) and x > 0
        else "perlu_verifikasi"
    )

    hasil = pd.DataFrame({
        "province_name": df["province_name"],
        "commodity_bps": nama_bps,
        "area_thousand_ha": df["area_ha"] / 1000,
        "production_thousand_ton": df["production_ton"] / 1000,
        "region_status": df["region_status"],
        "reference_year": 2024,
        "source_name": (
            "BPS - Statistik Tanaman Perkebunan Tahunan Indonesia 2024"
        ),
        "commodity_lite": commodity,
    })

    return hasil


# Membuat data masing-masing komoditas
pepper = buat_dataframe(
    pepper_data,
    "Pepper",
    "Lada kering"
)

cloves = buat_dataframe(
    cloves_data,
    "Cloves",
    "Bunga cengkeh kering"
)

# Menggabungkan lada dan cengkeh
hasil = pd.concat(
    [pepper, cloves],
    ignore_index=True
)

hasil = hasil.sort_values(
    ["commodity_lite", "province_name"]
).reset_index(drop=True)

# Simpan
output_file = (
    OUTPUT_DIR / "wilayah_komoditas_perkebunan_tambahan.csv"
)

hasil.to_csv(
    output_file,
    index=False,
    encoding="utf-8-sig"
)

# Audit
print("\n" + "=" * 60)
print("REFERENSI WILAYAH PEPPER DAN CLOVES")
print("=" * 60)

print("Jumlah baris:", len(hasil))
print("Jumlah provinsi:", hasil["province_name"].nunique())

print("\nJumlah wilayah per komoditas:")
print(
    hasil.groupby("commodity_lite")["province_name"].nunique()
)

print("\nStatus wilayah:")
print(
    hasil.groupby(
        ["commodity_lite", "region_status"]
    ).size()
)

print("\nNilai luas kosong:", hasil["area_thousand_ha"].isna().sum())
print(
    "Nilai produksi kosong:",
    hasil["production_thousand_ton"].isna().sum()
)

print(
    "\nDuplikasi provinsi-komoditas:",
    hasil.duplicated(
        ["province_name", "commodity_lite"]
    ).sum()
)

print("\nFile tersimpan:", output_file)
