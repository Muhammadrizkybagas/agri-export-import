
from pathlib import Path
import pandas as pd
import numpy as np
import os
import sys

# ============================================================
# KONFIGURASI
# ============================================================

TAHUN = 2024

FILE_HARGA_DUNIA = Path("data/referensi/harga_dunia.csv")
FILE_KURS = Path("data/raw/kurs/kurs_usd_idr.csv")
FILE_WILAYAH = Path("data/referensi/wilayah_komoditas_10_komoditas.csv")

OUTPUT_CSV = Path("data/bronze/harga_petani_harian.csv")
OUTPUT_PARQUET = Path("data/bronze/harga_petani_harian")

SPREAD_PEMASARAN = 0.225

GRADE_MULTIPLIER = {
    "A": 1.10,
    "B": 1.00,
    "C": 0.90,
}

KOMODITAS_TARGET = [
    "Cloves",
    "Cocoa",
    "Coffee",
    "Mango/mangosteen",
    "Natural rubber",
    "Palm oil",
    "Pepper",
    "Rice",
    "Tea",
    "Vanilla",
]

KOMODITAS_DENGAN_HARGA = [
    "Cocoa",
    "Coffee",
    "Natural rubber",
    "Palm oil",
    "Rice",
    "Tea",
]

# ============================================================
# FUNGSI PEMERIKSAAN FILE
# ============================================================

def periksa_file(path):
    if not path.exists():
        raise FileNotFoundError(
            f"File tidak ditemukan: {path}"
        )


# ============================================================
# PERSIAPAN FOLDER
# ============================================================

OUTPUT_CSV.parent.mkdir(
    parents=True,
    exist_ok=True
)

print("=" * 75)
print("PEMBENTUKAN DATA HARGA PETANI HARIAN")
print("=" * 75)

# ============================================================
# 1. MEMERIKSA DAN MEMBACA DATA REFERENSI
# ============================================================

print("\n[1] Membaca data referensi...")

periksa_file(FILE_HARGA_DUNIA)
periksa_file(FILE_KURS)
periksa_file(FILE_WILAYAH)

harga_dunia = pd.read_csv(FILE_HARGA_DUNIA)
kurs = pd.read_csv(FILE_KURS)
wilayah = pd.read_csv(FILE_WILAYAH)

print("Harga dunia :", f"{len(harga_dunia):,}", "baris")
print("Kurs        :", f"{len(kurs):,}", "baris")
print("Wilayah     :", f"{len(wilayah):,}", "baris")

# ============================================================
# 2. MENYIAPKAN REFERENSI HARGA DUNIA
# ============================================================

print("\n[2] Menyiapkan referensi harga dunia...")

harga_dunia["period"] = pd.to_datetime(
    harga_dunia["period"].astype(str) + "-01",
    errors="coerce"
)

harga_dunia["world_price_usd_per_kg"] = pd.to_numeric(
    harga_dunia["world_price_usd_per_kg"],
    errors="coerce"
)

harga_2024 = harga_dunia[
    harga_dunia["period"].dt.year == TAHUN
].copy()

harga_2024["series_lower"] = (
    harga_2024["series_name"]
    .astype(str)
    .str.lower()
)

harga_2024["commodity_target"] = None

# Cocoa
harga_2024.loc[
    harga_2024["series_lower"].str.contains("cocoa"),
    "commodity_target"
] = "Cocoa"

# Coffee: Arabica dan Robusta
harga_2024.loc[
    harga_2024["series_lower"].str.contains("arabica|robusta"),
    "commodity_target"
] = "Coffee"

# Palm oil
harga_2024.loc[
    harga_2024["series_lower"].str.contains("palm"),
    "commodity_target"
] = "Palm oil"

# Rice
harga_2024.loc[
    harga_2024["series_lower"].str.contains("rice"),
    "commodity_target"
] = "Rice"

# Tea
harga_2024.loc[
    harga_2024["series_lower"].str.contains("tea"),
    "commodity_target"
] = "Tea"

# Natural rubber: menggunakan RSS3
harga_2024.loc[
    harga_2024["series_lower"].str.contains("rss3"),
    "commodity_target"
] = "Natural rubber"

harga_terpilih = harga_2024[
    harga_2024["commodity_target"].notna()
].copy()

# Rata-rata harga bulanan per komoditas.
# Khusus kopi, harga Arabica dan Robusta dirata-ratakan.

harga_bulanan = (
    harga_terpilih
    .groupby(
        ["period", "commodity_target"],
        as_index=False
    )["world_price_usd_per_kg"]
    .mean()
)

# Pemeriksaan harga bulanan
if harga_bulanan.empty:
    raise ValueError(
        f"Tidak ditemukan referensi harga dunia tahun {TAHUN}."
    )

if harga_bulanan.duplicated(
    subset=["period", "commodity_target"]
).any():
    raise ValueError(
        "Ditemukan duplikasi referensi harga bulanan."
    )

print(
    "Jumlah referensi harga bulanan:",
    len(harga_bulanan)
)

print("\nKomoditas yang memiliki referensi harga:")
print(
    sorted(
        harga_bulanan["commodity_target"]
        .dropna()
        .unique()
        .tolist()
    )
)

# ============================================================
# 3. MENYIAPKAN KURS USD-IDR
# ============================================================

print("\n[3] Menyiapkan kurs USD-IDR...")

kurs["date"] = pd.to_datetime(
    kurs["date"],
    errors="coerce"
)

kurs["usd_idr"] = pd.to_numeric(
    kurs["usd_idr"],
    errors="coerce"
)

kurs = kurs[
    ["date", "usd_idr"]
].dropna()

kurs = kurs.sort_values("date")

# Memastikan satu tanggal hanya memiliki satu kurs.
kurs = kurs.drop_duplicates(
    subset=["date"],
    keep="last"
)

# Kalender harian tahun 2024.
kalender = pd.DataFrame({
    "date": pd.date_range(
        start=f"{TAHUN}-01-01",
        end=f"{TAHUN}-12-31",
        freq="D"
    )
})

# Menggunakan kurs terakhir yang tersedia pada
# atau sebelum tanggal kalender.
kurs_harian = pd.merge_asof(
    kalender.sort_values("date"),
    kurs.sort_values("date"),
    on="date",
    direction="backward"
)

# Audit kurs sebelum digunakan.
jumlah_kurs_kosong = kurs_harian["usd_idr"].isna().sum()

if jumlah_kurs_kosong > 0:
    tanggal_kosong = kurs_harian.loc[
        kurs_harian["usd_idr"].isna(),
        "date"
    ].dt.strftime("%Y-%m-%d").tolist()

    raise ValueError(
        "Terdapat tanggal yang belum memiliki referensi kurs: "
        f"{tanggal_kosong[:10]}"
    )

if (kurs_harian["usd_idr"] <= 0).any():
    raise ValueError(
        "Ditemukan nilai kurs USD-IDR nol atau negatif."
    )

print("Jumlah hari:", len(kurs_harian))
print(
    "Rentang kurs:",
    kurs_harian["usd_idr"].min(),
    "-",
    kurs_harian["usd_idr"].max()
)

print(
    "Jumlah tanggal tanpa kurs:",
    kurs_harian["usd_idr"].isna().sum()
)

# ============================================================
# 4. MEMBENTUK REFERENSI HARGA DUNIA HARIAN
# ============================================================

print("\n[4] Membentuk harga dunia harian...")

kalender["period"] = (
    kalender["date"]
    .dt.to_period("M")
    .dt.to_timestamp()
)

# Mengembangkan harga bulanan menjadi referensi harian.
# Nilai harga bulanan digunakan untuk setiap hari
# dalam bulan yang sama.

harga_harian = kalender.merge(
    harga_bulanan,
    on="period",
    how="left"
)

print(
    "Jumlah kombinasi tanggal-komoditas:",
    f"{len(harga_harian):,}"
)

# ============================================================
# 5. MENYIAPKAN REFERENSI WILAYAH
# ============================================================

print("\n[5] Menyiapkan referensi wilayah...")

wilayah = wilayah.rename(
    columns={
        "province_name": "region_name",
        "commodity_lite": "commodity_name",
    }
)

kolom_wilayah = [
    "region_name",
    "commodity_name",
    "area_thousand_ha",
    "production_thousand_ton",
    "region_status",
    "reference_year",
    "source_name",
]

kolom_tidak_tersedia = [
    kolom for kolom in kolom_wilayah
    if kolom not in wilayah.columns
]

if kolom_tidak_tersedia:
    raise ValueError(
        f"Kolom wilayah tidak tersedia: {kolom_tidak_tersedia}"
    )

wilayah = wilayah[kolom_wilayah].copy()

wilayah["region_name"] = (
    wilayah["region_name"].astype(str).str.strip()
)

wilayah["commodity_name"] = (
    wilayah["commodity_name"].astype(str).str.strip()
)

wilayah = wilayah[
    wilayah["commodity_name"].isin(KOMODITAS_TARGET)
].copy()

# Satu kombinasi wilayah-komoditas harus unik.
duplikat_wilayah = wilayah.duplicated(
    subset=["region_name", "commodity_name"]
).sum()

if duplikat_wilayah > 0:
    raise ValueError(
        "Ditemukan duplikasi kombinasi wilayah-komoditas."
    )

print("Jumlah referensi wilayah-komoditas:", len(wilayah))
print("Jumlah provinsi:", wilayah["region_name"].nunique())
print(
    "Jumlah komoditas:",
    wilayah["commodity_name"].nunique()
)

# ============================================================
# 6. MEMBENTUK KOMBINASI WILAYAH DAN TANGGAL
# ============================================================

print("\n[6] Membentuk kombinasi wilayah dan tanggal...")

# Setiap kombinasi wilayah-komoditas
# dibuat untuk seluruh tanggal tahun 2024.

data = wilayah.merge(
    kalender[["date", "period"]],
    how="cross"
)

print(
    "Jumlah kombinasi wilayah-tanggal:",
    f"{len(data):,}"
)

# ============================================================
# 7. MENGGABUNGKAN KURS DAN HARGA DUNIA
# ============================================================

print("\n[7] Menggabungkan kurs dan harga dunia...")

# A. Kurs digabungkan secara terpisah berdasarkan tanggal.
# Dengan demikian, semua komoditas memperoleh kurs,
# termasuk komoditas yang tidak memiliki harga dunia.

data = data.merge(
    kurs_harian[["date", "usd_idr"]],
    on="date",
    how="left",
    validate="many_to_one"
)

# B. Harga dunia digabungkan berdasarkan tanggal
# dan nama komoditas.

data = data.merge(
    harga_harian[
        [
            "date",
            "commodity_target",
            "world_price_usd_per_kg",
        ]
    ],
    left_on=["date", "commodity_name"],
    right_on=["date", "commodity_target"],
    how="left",
    validate="many_to_one"
)

data = data.drop(
    columns=["commodity_target"]
)

# Menghitung harga dasar petani.
# Harga dunia USD/kg dikonversi menjadi IDR/kg,
# lalu dikurangi spread pemasaran.

data["base_farmer_price_idr_per_kg"] = (
    data["world_price_usd_per_kg"]
    * data["usd_idr"]
    * (1 - SPREAD_PEMASARAN)
)

# ============================================================
# 8. MEMBENTUK TIGA GRADE HARGA
# ============================================================

print("\n[8] Membentuk harga berdasarkan grade...")

grade_df = pd.DataFrame({
    "grade": list(GRADE_MULTIPLIER.keys()),
    "grade_multiplier": list(GRADE_MULTIPLIER.values()),
})

data = data.merge(
    grade_df,
    how="cross"
)

data["farmer_price_idr_per_kg"] = (
    data["base_farmer_price_idr_per_kg"]
    * data["grade_multiplier"]
)

data["farmer_price_idr_per_kg"] = (
    data["farmer_price_idr_per_kg"].round(0)
)

# ============================================================
# 9. MENAMBAHKAN INFORMASI SUMBER DAN METODE
# ============================================================

print("\n[9] Menambahkan informasi sumber dan metode...")

data["price_source"] = np.where(
    data["world_price_usd_per_kg"].notna(),
    "World Bank Pink Sheet + BI JISDOR",
    None
)

data["price_method"] = (
    "Harga dunia bulanan x kurs JISDOR "
    "x (1 - spread pemasaran) x multiplier grade"
)

data["marketing_spread"] = SPREAD_PEMASARAN

data["price_frequency"] = (
    "daily_modelled_from_monthly"
)

data["region_level"] = "province"

data["reference_year"] = TAHUN

# ============================================================
# 10. MENENTUKAN KOLOM AKHIR
# ============================================================

print("\n[10] Menentukan struktur dataset akhir...")

kolom_output = [
    "date",
    "region_name",
    "region_level",
    "commodity_name",
    "grade",
    "area_thousand_ha",
    "production_thousand_ton",
    "region_status",
    "world_price_usd_per_kg",
    "usd_idr",
    "marketing_spread",
    "grade_multiplier",
    "farmer_price_idr_per_kg",
    "price_source",
    "price_method",
    "price_frequency",
    "reference_year",
    "source_name",
]

data = data[kolom_output].copy()

data = data.sort_values(
    [
        "date",
        "region_name",
        "commodity_name",
        "grade"
    ]
).reset_index(drop=True)

# ============================================================
# 11. AUDIT DATASET
# ============================================================

print("\n[11] Melakukan audit dataset...")

jumlah_baris = len(data)
jumlah_hari = data["date"].nunique()
jumlah_wilayah = data["region_name"].nunique()
jumlah_komoditas = data["commodity_name"].nunique()
jumlah_grade = data["grade"].nunique()

jumlah_harga_kosong = (
    data["farmer_price_idr_per_kg"].isna().sum()
)

jumlah_kurs_kosong = (
    data["usd_idr"].isna().sum()
)

jumlah_harga_negatif = (
    data["farmer_price_idr_per_kg"].dropna() < 0
).sum()

duplikat = data.duplicated(
    subset=[
        "date",
        "region_name",
        "commodity_name",
        "grade"
    ]
).sum()

print("Jumlah baris       :", f"{jumlah_baris:,}")
print("Jumlah tanggal     :", jumlah_hari)
print("Jumlah provinsi    :", jumlah_wilayah)
print("Jumlah komoditas   :", jumlah_komoditas)
print("Jumlah grade       :", jumlah_grade)

print("\nDistribusi komoditas:")
print(
    data["commodity_name"]
    .value_counts()
    .to_string()
)

print("\nKetersediaan harga:")
print(
    data.groupby("commodity_name")[
        "farmer_price_idr_per_kg"
    ].agg(
        jumlah_baris="size",
        harga_tersedia="count",
        harga_kosong=lambda x: x.isna().sum()
    ).to_string()
)

print("\nJumlah harga kosong:", jumlah_harga_kosong)
print("Jumlah kurs kosong:", jumlah_kurs_kosong)
print("Jumlah harga negatif:", jumlah_harga_negatif)
print("Duplikasi kunci:", duplikat)

# Pemeriksaan nilai kurs
if jumlah_kurs_kosong > 0:
    raise ValueError(
        "Ditemukan kurs USD-IDR kosong."
    )

if (data["usd_idr"] <= 0).any():
    raise ValueError(
        "Ditemukan kurs USD-IDR nol atau negatif."
    )

# Pemeriksaan harga negatif
if jumlah_harga_negatif > 0:
    raise ValueError(
        "Ditemukan harga petani negatif."
    )

# Pemeriksaan duplikasi
if duplikat > 0:
    raise ValueError(
        "Ditemukan kombinasi tanggal-wilayah-komoditas-grade duplikat."
    )

# Pemeriksaan jumlah baris yang diharapkan
jumlah_baris_diharapkan = (
    len(wilayah)
    * jumlah_hari
    * len(GRADE_MULTIPLIER)
)

if jumlah_baris != jumlah_baris_diharapkan:
    raise ValueError(
        "Jumlah baris tidak sesuai dengan kombinasi "
        "wilayah, tanggal, dan grade."
    )

# Pemeriksaan komoditas
if set(data["commodity_name"].unique()) != set(KOMODITAS_TARGET):
    raise ValueError(
        "Daftar komoditas pada dataset tidak sesuai target."
    )

# Pemeriksaan ketersediaan referensi harga
komoditas_berharga = set(
    data.loc[
        data["farmer_price_idr_per_kg"].notna(),
        "commodity_name"
    ].unique()
)

if komoditas_berharga != set(KOMODITAS_DENGAN_HARGA):
    raise ValueError(
        "Ketersediaan harga tidak sesuai referensi dunia."
    )

print("\n[LOLOS] Seluruh pemeriksaan kualitas data berhasil.")

# ============================================================
# 12. MENYIMPAN DATA CSV
# ============================================================

print("\n[12] Menyimpan dataset CSV...")

data.to_csv(
    OUTPUT_CSV,
    index=False,
    encoding="utf-8-sig"
)

print("[TERSIMPAN]", OUTPUT_CSV)
print("Ukuran CSV:", f"{OUTPUT_CSV.stat().st_size / 1024 / 1024:.2f} MB")

# ============================================================
# 13. MENYIMPAN DATA PARQUET MENGGUNAKAN SPARK
# ============================================================

print("\n[13] Menyimpan dataset Parquet menggunakan Spark...")

# Konfigurasi Hadoop untuk Windows.
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["hadoop.home.dir"] = r"C:\hadoop"

os.environ["PATH"] = (
    r"C:\hadoop\bin;" + os.environ["PATH"]
)

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("GenerateHargaPetaniHarian")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    # Membaca CSV hasil pembentukan.
    df_spark = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(OUTPUT_CSV))
    )

    # Menyimpan Parquet.
    (
        df_spark.write
        .mode("overwrite")
        .parquet(str(OUTPUT_PARQUET))
    )

    # Membaca ulang Parquet untuk verifikasi.
    hasil = spark.read.parquet(
        str(OUTPUT_PARQUET)
    )

    jumlah_parquet = hasil.count()

    print("\nHasil verifikasi Parquet:")
    print("Jumlah baris Parquet:", f"{jumlah_parquet:,}")
    print("Jumlah kolom Parquet:", len(hasil.columns))

    hasil.printSchema()

    # Memastikan jumlah baris CSV dan Parquet sama.
    if jumlah_parquet != jumlah_baris:
        raise ValueError(
            "Jumlah baris CSV dan Parquet tidak sama."
        )

    print("\n[LOLOS] Verifikasi Parquet berhasil.")

finally:
    spark.stop()

# ============================================================
# 14. RINGKASAN AKHIR
# ============================================================

print("\n" + "=" * 75)
print("PEMBENTUKAN HARGA PETANI HARIAN SELESAI")
print("=" * 75)

print("Tahun             :", TAHUN)
print("Jumlah baris      :", f"{jumlah_baris:,}")
print("Jumlah provinsi   :", jumlah_wilayah)
print("Jumlah komoditas  :", jumlah_komoditas)
print("Jumlah tanggal    :", jumlah_hari)
print("Jumlah grade      :", jumlah_grade)
print("Kurs kosong       :", jumlah_kurs_kosong)
print("Harga kosong      :", jumlah_harga_kosong)
print("Duplikasi         :", duplikat)

print("\nFile keluaran:")
print("CSV     :", OUTPUT_CSV)
print("PARQUET :", OUTPUT_PARQUET)

print("=" * 75)
