
import os
import sys
from pathlib import Path

os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["hadoop.home.dir"] = r"C:\hadoop"
os.environ["PATH"] = r"C:\hadoop\bin;" + os.environ["PATH"]
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

ROOT = Path(__file__).resolve().parent.parent

PATH_BERSIH = ROOT / "data/bronze/transaksi_petani"
PATH_KOTOR = ROOT / "data/label/kotor"

spark = (
    SparkSession.builder
    .appName("Audit Transaksi Petani")
    .master("local[*]")
    .config("spark.pyspark.python", sys.executable)
    .config("spark.pyspark.driver.python", sys.executable)
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

try:
    print("=" * 75)
    print("AUDIT DATASET TRANSAKSI PETANI")
    print("=" * 75)

    bersih = spark.read.parquet(str(PATH_BERSIH))
    kotor = spark.read.parquet(str(PATH_KOTOR))

    total_bersih = bersih.count()
    total_kotor = kotor.count()
    total = total_bersih + total_kotor

    print("\n1. JUMLAH DATA")
    print("Transaksi bersih :", total_bersih)
    print("Transaksi kotor  :", total_kotor)
    print("Total transaksi  :", total)

    print("\n2. DISTRIBUSI KOMODITAS DATA BERSIH")
    bersih.groupBy("commodity_lite") \
        .count() \
        .orderBy("commodity_lite") \
        .show(20, False)

    print("\n3. DISTRIBUSI KOMODITAS DATA KOTOR")
    kotor.groupBy("commodity_lite") \
        .count() \
        .orderBy("commodity_lite") \
        .show(20, False)

    print("\n4. ALASAN DATA KOTOR")
    kotor.groupBy("dirty_reason") \
        .count() \
        .show(20, False)

    print("\n5. PEMERIKSAAN ID TRANSAKSI")

    gabungan_id = (
        bersih.select("transaction_id")
        .unionByName(kotor.select("transaction_id"))
    )

    jumlah_id_unik = gabungan_id.distinct().count()
    jumlah_id_null = gabungan_id.filter(
        F.col("transaction_id").isNull()
    ).count()

    print("Jumlah ID unik :", jumlah_id_unik)
    print("Jumlah ID null :", jumlah_id_null)
    print("Jumlah duplikat:", total - jumlah_id_unik)

    print("\n6. RENTANG TANGGAL")

    bersih.select(
        F.min("transaction_date").alias("tanggal_awal"),
        F.max("transaction_date").alias("tanggal_akhir")
    ).show()

    print("\n7. PEMERIKSAAN NILAI NEGATIF DATA BERSIH")

    bersih.filter(
        (F.col("quantity_kg") <= 0) |
        (F.col("farmer_price_idr_per_kg") < 0) |
        (F.col("total_value_idr") < 0)
    ).show(20, False)

    print("\n8. PEMERIKSAAN NULL HARGA")

    bersih.groupBy("commodity_lite").agg(
        F.count("*").alias("total_transaksi"),
        F.sum(
            F.when(
                F.col("farmer_price_idr_per_kg").isNull(), 1
            ).otherwise(0)
        ).alias("harga_null"),
        F.sum(
            F.when(
                F.col("farmer_price_idr_per_kg").isNotNull(), 1
            ).otherwise(0)
        ).alias("harga_tersedia")
    ).orderBy("commodity_lite").show(20, False)

    print("\n9. PEMERIKSAAN KOLOM NULL DATA BERSIH")

    for kolom in bersih.columns:
        jumlah_null = bersih.filter(
            F.col(kolom).isNull()
        ).count()

        if jumlah_null > 0:
            print(f"{kolom}: {jumlah_null} NULL")

    print("\n10. RINGKASAN STATUS AUDIT")

    print("Jumlah bersih sesuai :", total_bersih == 9900)
    print("Jumlah kotor sesuai  :", total_kotor == 100)
    print("Jumlah total sesuai  :", total == 10000)
    print("ID unik seluruh data :", jumlah_id_unik == total)
    print("ID tidak null        :", jumlah_id_null == 0)

    print("\nAUDIT SELESAI.")

finally:
    spark.stop()
