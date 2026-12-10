import os
import sys
from pathlib import Path
import pandas as pd

from pyspark.sql import SparkSession
from pyspark.sql import functions as F


# ============================================================
# 1. KONFIGURASI
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

FILE_WILAYAH = ROOT / "data/referensi/wilayah_komoditas_10_komoditas.csv"
FILE_HS6 = ROOT / "data/referensi/komoditas_lite.csv"
FILE_HARGA = ROOT / "data/referensi/harga_dunia.csv"
FILE_KURS = ROOT / "data/raw/kurs/kurs_usd_idr.csv"

OUTPUT_BERSIH = ROOT / "data/bronze/transaksi_petani"
OUTPUT_KOTOR = ROOT / "data/label/kotor"

JUMLAH_TRANSAKSI = 10000
JUMLAH_KOTOR = 100
TAHUN = 2024

# Pemetaan nama komoditas pada file HS6 ke nama komoditas Lite
MAPPING_HS6 = {
    "Kopi": "Coffee",
    "Teh": "Tea",
    "Lada": "Pepper",
    "Vanili": "Vanilla",
    "Cengkeh": "Cloves",
    "Kakao biji": "Cocoa",
    "Manggis mangga buah tropis": "Mango/mangosteen",
    "Karet alam": "Natural rubber",
    "Minyak sawit": "Palm oil",
    "Beras": "Rice"
}


# ============================================================
# 2. MEMERIKSA FILE REFERENSI
# ============================================================

print("=" * 75)
print("PEMERIKSAAN FILE REFERENSI")
print("=" * 75)

FILES = [FILE_WILAYAH, FILE_HS6, FILE_HARGA, FILE_KURS]

for file in FILES:
    if not file.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {file}")
    print("[TERSEDIA]", file.relative_to(ROOT))


# ============================================================
# 3. MEMBACA REFERENSI WILAYAH DAN HS6
# ============================================================

df_wilayah = pd.read_csv(FILE_WILAYAH)
df_hs6 = pd.read_csv(FILE_HS6, dtype={"hs6_code": str})

# Hanya wilayah aktif yang mempunyai data produksi
df_wilayah = df_wilayah[
    (df_wilayah["region_status"] == "aktif")
    & (df_wilayah["production_thousand_ton"].notna())
].copy()

df_wilayah["commodity_lite"] = (
    df_wilayah["commodity_lite"].astype(str).str.strip()
)

df_hs6["commodity_lite"] = (
    df_hs6["commodity_name"].map(MAPPING_HS6)
)

if df_hs6["commodity_lite"].isna().any():
    raise ValueError("Ada nama komoditas HS6 yang belum memiliki pemetaan.")

# Komoditas diambil dari referensi wilayah
daftar_komoditas = sorted(df_wilayah["commodity_lite"].unique())

if len(daftar_komoditas) != 10:
    raise ValueError(
        f"Seharusnya ada 10 komoditas, ditemukan {len(daftar_komoditas)}."
    )

print("\nKomoditas yang digunakan:")
for nama in daftar_komoditas:
    print("-", nama)

# Dimensi komoditas
commodity_rows = []

for idx, nama in enumerate(daftar_komoditas):
    wilayah_komoditas = df_wilayah[
        df_wilayah["commodity_lite"] == nama
    ]

    hs_komoditas = df_hs6[
        df_hs6["commodity_lite"] == nama
    ]

    if wilayah_komoditas.empty:
        raise ValueError(f"Tidak ada wilayah untuk {nama}.")

    if hs_komoditas.empty:
        raise ValueError(f"Tidak ada kode HS6 untuk {nama}.")

    commodity_rows.append({
        "commodity_idx": idx,
        "commodity_lite": nama,
        "province_count": len(wilayah_komoditas),
        "hs_count": len(hs_komoditas)
    })

df_commodity_dim = pd.DataFrame(commodity_rows)

# Dimensi wilayah
province_rows = []

for _, row in df_commodity_dim.iterrows():
    nama = row["commodity_lite"]
    idx = int(row["commodity_idx"])

    wilayah_komoditas = (
        df_wilayah[df_wilayah["commodity_lite"] == nama]
        .sort_values("province_name")
        .reset_index(drop=True)
    )

    for province_idx, wilayah in wilayah_komoditas.iterrows():
        province_rows.append({
            "commodity_idx": idx,
            "province_idx": province_idx,
            "province_name": wilayah["province_name"],
            "area_thousand_ha": wilayah["area_thousand_ha"],
            "production_thousand_ton": wilayah["production_thousand_ton"]
        })

df_province_dim = pd.DataFrame(province_rows)

# Dimensi HS6
hs_rows = []

for _, row in df_commodity_dim.iterrows():
    nama = row["commodity_lite"]
    idx = int(row["commodity_idx"])

    hs_komoditas = (
        df_hs6[df_hs6["commodity_lite"] == nama]
        .sort_values("hs6_code")
        .reset_index(drop=True)
    )

    for hs_idx, hs in hs_komoditas.iterrows():
        hs_rows.append({
            "commodity_idx": idx,
            "hs_idx": hs_idx,
            "hs6_code": hs["hs6_code"],
            "hs_description": hs["description"]
        })

df_hs_dim = pd.DataFrame(hs_rows)


# ============================================================
# 4. MENYIAPKAN HARGA DUNIA TAHUN 2024
# ============================================================

df_harga = pd.read_csv(FILE_HARGA)

df_harga["period"] = pd.to_datetime(
    df_harga["period"], format="%Y-%m"
)

df_harga = df_harga[
    df_harga["period"].dt.year == TAHUN
].copy()

# Seri harga yang digunakan untuk masing-masing komoditas.
# Coffee menggunakan rata-rata Arabica dan Robusta.
# Natural rubber menggunakan RSS3.
harga_terpilih = {
    "Cocoa": ["Cocoa"],
    "Coffee": ["Coffee, Arabica", "Coffee, Robusta"],
    "Natural rubber": ["Rubber, RSS3"],
    "Palm oil": ["Palm oil"],
    "Rice": ["Rice, Thai 5%"],
    "Tea": ["Tea, avg 3 auctions"]
}

harga_bulanan = []

for commodity, series_list in harga_terpilih.items():

    data = df_harga[
        df_harga["series_name"].isin(series_list)
    ].copy()

    if commodity == "Coffee":
        data = (
            data.groupby("period", as_index=False)
            ["world_price_usd_per_kg"].mean()
        )

    else:
        data = (
            data.groupby("period", as_index=False)
            ["world_price_usd_per_kg"].mean()
        )

    data["commodity_lite"] = commodity

    harga_bulanan.append(
        data[[
            "period",
            "commodity_lite",
            "world_price_usd_per_kg"
        ]]
    )

df_harga_bulanan = pd.concat(
    harga_bulanan,
    ignore_index=True
)

# Kalender harian 2024
kalender = pd.DataFrame({
    "date": pd.date_range(
        start=f"{TAHUN}-01-01",
        end=f"{TAHUN}-12-31",
        freq="D"
    )
})

kalender["period"] = kalender["date"].dt.to_period("M")

df_harga_bulanan["period"] = (
    df_harga_bulanan["period"].dt.to_period("M")
)

# Mengembangkan harga bulanan menjadi referensi harian.
# Harga setiap hari mengikuti harga pada bulan tersebut.
df_harga_harian = kalender.merge(
    df_harga_bulanan,
    on="period",
    how="left"
)

# ============================================================
# 5. MENYIAPKAN KURS JISDOR
# ============================================================

df_kurs = pd.read_csv(FILE_KURS)

df_kurs["date"] = pd.to_datetime(df_kurs["date"])
df_kurs["usd_idr"] = pd.to_numeric(
    df_kurs["usd_idr"], errors="coerce"
)

df_kurs = (
    df_kurs.dropna(subset=["date", "usd_idr"])
    .sort_values("date")
)

# Isi tanggal tanpa publikasi dengan kurs terakhir yang tersedia.
# Cara ini bukan interpolasi; hanya memakai observasi terakhir.
df_kurs_harian = (
    df_kurs.set_index("date")[["usd_idr"]]
    .reindex(kalender["date"])
    .ffill()
    .reset_index()
)

# Gabungkan harga dan kurs
df_harga_harian = df_harga_harian.merge(
    df_kurs_harian,
    on="date",
    how="left"
)

df_harga_harian["price_source"] = "World Bank Pink Sheet"

df_harga_harian.loc[
    df_harga_harian["world_price_usd_per_kg"].isna(),
    "price_source"
] = None

df_harga_harian["date"] = (
    df_harga_harian["date"].dt.strftime("%Y-%m-%d")
)

df_harga_harian = df_harga_harian[
    [
        "date",
        "commodity_lite",
        "world_price_usd_per_kg",
        "usd_idr",
        "price_source"
    ]
]

print("\nJumlah referensi harga harian:")
print(len(df_harga_harian))

print("\nKetersediaan harga dunia:")
print(
    df_harga_harian.groupby("commodity_lite")
    ["world_price_usd_per_kg"]
    .count()
)


# ============================================================
# 6. MEMBUAT SPARK SESSION
# ============================================================

# Mengarahkan Spark ke Python dari virtual environment aktif.
PYTHON_EXECUTABLE = sys.executable

os.environ["PYSPARK_PYTHON"] = PYTHON_EXECUTABLE
os.environ["PYSPARK_DRIVER_PYTHON"] = PYTHON_EXECUTABLE

spark = (
    SparkSession.builder
    .appName("Generate Transaksi Petani")
    .master("local[*]")
    .config("spark.pyspark.python", PYTHON_EXECUTABLE)
    .config("spark.pyspark.driver.python", PYTHON_EXECUTABLE)
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")


# ============================================================
# 7. MENGUBAH REFERENSI MENJADI SPARK DATAFRAME
# ============================================================

commodity_dim = spark.createDataFrame(df_commodity_dim)
province_dim = spark.createDataFrame(df_province_dim)
hs_dim = spark.createDataFrame(df_hs_dim)
harga_dim = spark.createDataFrame(df_harga_harian)

# Pastikan kolom tanggal menjadi tipe DATE
harga_dim = harga_dim.withColumn(
    "date",
    F.to_date("date")
)


# ============================================================
# 8. GENERATOR 10.000 TRANSAKSI DENGAN SPARK.RANGE
# ============================================================

print("\n" + "=" * 75)
print("MEMBUAT TRANSAKSI PETANI")
print("=" * 75)

df = spark.range(JUMLAH_TRANSAKSI)

# Indeks komoditas: pembagian seimbang, 1.000 transaksi per komoditas.
df = df.withColumn(
    "commodity_idx",
    F.pmod(F.col("id"), F.lit(10)).cast("int")
)

df = df.join(
    commodity_dim,
    on="commodity_idx",
    how="inner"
)

# Pilih provinsi berdasarkan referensi komoditas.
df = df.withColumn(
    "province_idx",
    F.pmod(
        F.xxhash64("id", F.lit(42)),
        F.col("province_count")
    ).cast("int")
)

df = df.join(
    province_dim,
    on=["commodity_idx", "province_idx"],
    how="inner"
)

# Pilih kode HS6 yang sesuai dengan komoditas.
df = df.withColumn(
    "hs_idx",
    F.pmod(
        F.xxhash64("id", F.lit(99)),
        F.col("hs_count")
    ).cast("int")
)

df = df.join(
    hs_dim,
    on=["commodity_idx", "hs_idx"],
    how="inner"
)

# Tanggal transaksi acak tetapi tetap berada di tahun 2024.
df = df.withColumn(
    "transaction_date",
    F.date_add(
        F.to_date(F.lit(f"{TAHUN}-01-01")),
        F.pmod(
            F.xxhash64("id", F.lit(2024)),
            F.lit(366)
        ).cast("int")
    )
)

# ID transaksi dan petani sintetis.
df = df.withColumn(
    "transaction_id",
    F.concat(
        F.lit("TRX2024"),
        F.lpad(F.col("id").cast("string"), 6, "0")
    )
)

df = df.withColumn(
    "farmer_id",
    F.concat(
        F.lit("PETANI"),
        F.lpad(
            (
                F.pmod(
                    F.xxhash64("id", F.lit(123)),
                    F.lit(2000)
                ) + 1
            ).cast("string"),
            4,
            "0"
        )
    )
)

# Grade A, B, atau C.
df = df.withColumn(
    "grade",
    F.when(
        F.pmod(F.xxhash64("id", F.lit(7)), F.lit(3)) == 0,
        "A"
    ).when(
        F.pmod(F.xxhash64("id", F.lit(7)), F.lit(3)) == 1,
        "B"
    ).otherwise("C")
)

# Kuantitas 100 sampai 1.000 kg.
df = df.withColumn(
    "quantity_kg",
    (
        F.lit(100)
        + F.pmod(
            F.xxhash64("id", F.lit(55)),
            F.lit(901)
        )
    ).cast("double")
)

# Spread pemasaran 15% sampai 30%.
df = df.withColumn(
    "marketing_spread",
    (
        F.lit(15)
        + F.pmod(
            F.xxhash64("id", F.lit(77)),
            F.lit(16)
        )
    ) / F.lit(100.0)
)

# Penyesuaian harga berdasarkan grade.
df = df.withColumn(
    "grade_multiplier",
    F.when(F.col("grade") == "A", F.lit(1.10))
    .when(F.col("grade") == "B", F.lit(1.00))
    .otherwise(F.lit(0.90))
)


# Join harga dunia dan kurs berdasarkan tanggal dan komoditas.
# Menggunakan alias agar tidak menghasilkan kolom duplikat.

df_transaksi = df.alias("t")
df_referensi_harga = harga_dim.alias("h")

df = (
    df_transaksi.join(
        df_referensi_harga,
        (
            F.col("t.transaction_date") == F.col("h.date")
        ) & (
            F.col("t.commodity_lite") == F.col("h.commodity_lite")
        ),
        how="left"
    )
    .select(
        "t.*",
        F.col("h.world_price_usd_per_kg"),
        F.col("h.usd_idr"),
        F.col("h.price_source")
    )
)


# Harga petani IDR/kg.
# Rumus simulasi:
# Harga dunia USD/kg x kurs USD/IDR
# x (1 - spread pemasaran) x faktor grade.
df = df.withColumn(
    "farmer_price_idr_per_kg",
    F.when(
        F.col("world_price_usd_per_kg").isNotNull()
        & F.col("usd_idr").isNotNull(),
        F.round(
            F.col("world_price_usd_per_kg")
            * F.col("usd_idr")
            * (F.lit(1.0) - F.col("marketing_spread"))
            * F.col("grade_multiplier"),
            2
        )
    ).otherwise(F.lit(None).cast("double"))
)

# ============================================================
# 9. MEMBUAT 1% DATA KOTOR
# ============================================================

# Setiap ID kelipatan 100 dijadikan data kotor.
df = df.withColumn(
    "is_dirty",
    F.when(
        F.col("id") >= JUMLAH_TRANSAKSI - JUMLAH_KOTOR,
        F.lit(1)
    ).otherwise(F.lit(0))
)

# Simulasi kesalahan: kuantitas negatif.
df = df.withColumn(
    "dirty_reason",
    F.when(
        F.col("is_dirty") == 1,
        F.lit("quantity_kg_negative")
    ).otherwise(F.lit(None).cast("string"))
)

df = df.withColumn(
    "quantity_kg",
    F.when(
        F.col("is_dirty") == 1,
        F.col("quantity_kg") * F.lit(-1)
    ).otherwise(F.col("quantity_kg"))
)

df = df.withColumn(
    "total_value_idr",
    F.round(
        F.col("quantity_kg") * F.col("farmer_price_idr_per_kg"),
        2
    )
)


# ============================================================
# 10. MEMBENTUK OUTPUT
# ============================================================

kolom_output = [
    "transaction_id",
    "farmer_id",
    "transaction_date",
    "province_name",
    "commodity_lite",
    "hs6_code",
    "hs_description",
    "grade",
    "quantity_kg",
    "world_price_usd_per_kg",
    "usd_idr",
    "marketing_spread",
    "grade_multiplier",
    "farmer_price_idr_per_kg",
    "total_value_idr",
    "price_source",
    "area_thousand_ha",
    "production_thousand_ton"
]

# Transaksi bersih
df_bersih = (
    df.filter(F.col("is_dirty") == 0)
    .select(*kolom_output)
)

# Data kotor beserta alasan kesalahan
df_kotor = (
    df.filter(F.col("is_dirty") == 1)
    .select(
        *kolom_output,
        "dirty_reason"
    )
)


# ============================================================
# 11. MENYIMPAN PARQUET
# ============================================================

print("\nMenyimpan transaksi bersih...")
(
    df_bersih.write
    .mode("overwrite")
    .parquet(str(OUTPUT_BERSIH))
)

print("Menyimpan data kotor...")
(
    df_kotor.write
    .mode("overwrite")
    .parquet(str(OUTPUT_KOTOR))
)


# ============================================================
# 12. AUDIT HASIL GENERATOR
# ============================================================

jumlah_awal = df.count()
jumlah_bersih = df_bersih.count()
jumlah_kotor = df_kotor.count()

print("\n" + "=" * 75)
print("HASIL GENERATOR TRANSAKSI PETANI")
print("=" * 75)

print("Total transaksi awal :", jumlah_awal)
print("Transaksi bersih     :", jumlah_bersih)
print("Transaksi kotor      :", jumlah_kotor)
print(
    "Persentase kotor     :",
    round(jumlah_kotor / jumlah_awal * 100, 2),
    "%"
)

print("\nJumlah transaksi per komoditas:")
df_bersih.groupBy("commodity_lite").count().orderBy(
    "commodity_lite"
).show(20, truncate=False)

print("\nJumlah transaksi per grade:")
df_bersih.groupBy("grade").count().orderBy(
    "grade"
).show()

print("\nKetersediaan harga petani:")
df_bersih.groupBy("commodity_lite").agg(
    F.count("farmer_price_idr_per_kg").alias("harga_tersedia"),
    F.count("*").alias("total_transaksi")
).orderBy("commodity_lite").show(20, truncate=False)

print("\nContoh 10 transaksi bersih:")
df_bersih.show(10, truncate=False)

print("\nContoh 10 data kotor:")
df_kotor.show(10, truncate=False)

print("\nLokasi output:")
print("Transaksi bersih:", OUTPUT_BERSIH)
print("Data kotor      :", OUTPUT_KOTOR)

print("\nGENERATOR SELESAI.")

spark.stop()
