
from pathlib import Path
import os
import sys
import pandas as pd

# ============================================================
# KONFIGURASI
# ============================================================

FILE_TRANSAKSI = Path("data/bronze/transaksi_petani")
FILE_KOTOR = Path("data/label/kotor")
FILE_HARGA = Path("data/bronze/harga_petani_harian")

OUTPUT_AUDIT = Path("data/referensi/audit_akhir_bronze.csv")

TARGET_TRANSAKSI = 9900
TARGET_KOTOR = 100
TARGET_HARGA = 320616

# ============================================================
# KONFIGURASI HADOOP WINDOWS
# ============================================================

os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["hadoop.home.dir"] = r"C:\hadoop"
os.environ["PATH"] = (
    r"C:\hadoop\bin;" + os.environ["PATH"]
)

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# ============================================================
# PERSIAPAN
# ============================================================

OUTPUT_AUDIT.parent.mkdir(
    parents=True,
    exist_ok=True
)

print("=" * 75)
print("AUDIT AKHIR DATA BRONZE - DEVELOPER 1")
print("=" * 75)

spark = (
    SparkSession.builder
    .appName("AuditAkhirBronze")
    .master("local[*]")
    .config("spark.sql.shuffle.partitions", "4")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("ERROR")

hasil_audit = []

def catat(nama, nilai, target, status):
    hasil_audit.append({
        "pemeriksaan": nama,
        "nilai_aktual": str(nilai),
        "target": str(target),
        "status": status
    })

def periksa_file(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {path}"
        )

def cek_status(kondisi):
    return "LULUS" if kondisi else "GAGAL"

try:

    # ========================================================
    # 1. MEMERIKSA FILE
    # ========================================================

    print("\n[1] Memeriksa keberadaan dataset...")

    for nama, path in [
        ("Transaksi bersih", FILE_TRANSAKSI),
        ("Transaksi kotor", FILE_KOTOR),
        ("Harga petani harian", FILE_HARGA),
    ]:
        tersedia = path.exists()

        print(
            f"[{'TERSEDIA' if tersedia else 'TIDAK ADA'}] "
            f"{nama}: {path}"
        )

        catat(
            f"File {nama}",
            tersedia,
            True,
            cek_status(tersedia)
        )

        if not tersedia:
            raise FileNotFoundError(
                f"Dataset tidak ditemukan: {path}"
            )

    # ========================================================
    # 2. MEMBACA DATASET PARQUET
    # ========================================================

    print("\n[2] Membaca dataset Parquet...")

    transaksi = spark.read.parquet(
        str(FILE_TRANSAKSI)
    )

    kotor = spark.read.parquet(
        str(FILE_KOTOR)
    )

    harga = spark.read.parquet(
        str(FILE_HARGA)
    )

    print("Transaksi bersih :", transaksi.count())
    print("Transaksi kotor  :", kotor.count())
    print("Harga harian     :", harga.count())

    # ========================================================
    # 3. AUDIT TRANSAKSI BERSIH
    # ========================================================

    print("\n[3] Audit transaksi bersih...")

    jumlah_transaksi = transaksi.count()

    catat(
        "Jumlah transaksi bersih",
        jumlah_transaksi,
        TARGET_TRANSAKSI,
        cek_status(jumlah_transaksi == TARGET_TRANSAKSI)
    )

    print("Jumlah baris:", jumlah_transaksi)

    # Pemeriksaan ID
    kolom_id = next(
        (
            kolom for kolom in ["id", "transaction_id"]
            if kolom in transaksi.columns
        ),
        None
    )

    if kolom_id:
        id_kosong = transaksi.filter(
            F.col(kolom_id).isNull()
        ).count()

        id_unik = transaksi.select(
            kolom_id
        ).distinct().count()

        catat(
            "ID transaksi kosong",
            id_kosong,
            0,
            cek_status(id_kosong == 0)
        )

        catat(
            "ID transaksi unik",
            id_unik,
            jumlah_transaksi,
            cek_status(id_unik == jumlah_transaksi)
        )

        print("Kolom ID:", kolom_id)
        print("ID kosong:", id_kosong)
        print("ID unik:", id_unik)

    else:
        print("[PERHATIAN] Kolom ID transaksi tidak ditemukan.")

    # Pemeriksaan quantity negatif
    if "quantity_kg" in transaksi.columns:

        quantity_negatif = transaksi.filter(
            F.col("quantity_kg") < 0
        ).count()

        catat(
            "Quantity negatif pada transaksi bersih",
            quantity_negatif,
            0,
            cek_status(quantity_negatif == 0)
        )

        print("Quantity negatif:", quantity_negatif)

    # ========================================================
    # 4. AUDIT TRANSAKSI KOTOR
    # ========================================================

    print("\n[4] Audit transaksi kotor...")

    jumlah_kotor = kotor.count()

    catat(
        "Jumlah transaksi kotor",
        jumlah_kotor,
        TARGET_KOTOR,
        cek_status(jumlah_kotor == TARGET_KOTOR)
    )

    print("Jumlah baris:", jumlah_kotor)

    if "dirty_reason" in kotor.columns:

        print("\nDistribusi alasan data kotor:")

        kotor.groupBy(
            "dirty_reason"
        ).count().orderBy(
            F.desc("count")
        ).show(truncate=False)

    # ========================================================
    # 5. AUDIT TOTAL TRANSAKSI
    # ========================================================

    print("\n[5] Audit total transaksi...")

    total_transaksi = jumlah_transaksi + jumlah_kotor
    target_total = TARGET_TRANSAKSI + TARGET_KOTOR

    catat(
        "Total transaksi bersih dan kotor",
        total_transaksi,
        target_total,
        cek_status(total_transaksi == target_total)
    )

    print("Total transaksi:", total_transaksi)

    # ========================================================
    # 6. AUDIT HARGA PETANI HARIAN
    # ========================================================

    print("\n[6] Audit harga petani harian...")

    jumlah_harga = harga.count()

    catat(
        "Jumlah harga petani harian",
        jumlah_harga,
        TARGET_HARGA,
        cek_status(jumlah_harga == TARGET_HARGA)
    )

    jumlah_tanggal = harga.select(
        "date"
    ).distinct().count()

    jumlah_provinsi = harga.select(
        "region_name"
    ).distinct().count()

    jumlah_komoditas = harga.select(
        "commodity_name"
    ).distinct().count()

    jumlah_grade = harga.select(
        "grade"
    ).distinct().count()

    print("Jumlah baris     :", jumlah_harga)
    print("Jumlah tanggal   :", jumlah_tanggal)
    print("Jumlah provinsi  :", jumlah_provinsi)
    print("Jumlah komoditas :", jumlah_komoditas)
    print("Jumlah grade     :", jumlah_grade)

    for nama, aktual, target in [
        ("Jumlah tanggal harga", jumlah_tanggal, 366),
        ("Jumlah provinsi harga", jumlah_provinsi, 38),
        ("Jumlah komoditas harga", jumlah_komoditas, 10),
        ("Jumlah grade harga", jumlah_grade, 3),
    ]:
        catat(
            nama,
            aktual,
            target,
            cek_status(aktual == target)
        )

    # ========================================================
    # 7. AUDIT KURS DAN HARGA
    # ========================================================

    print("\n[7] Audit nilai kurs dan harga...")

    kurs_kosong = harga.filter(
        F.col("usd_idr").isNull()
    ).count()

    harga_kosong = harga.filter(
        F.col("farmer_price_idr_per_kg").isNull()
    ).count()

    harga_negatif = harga.filter(
        F.col("farmer_price_idr_per_kg") < 0
    ).count()

    catat(
        "Kurs USD-IDR kosong",
        kurs_kosong,
        0,
        cek_status(kurs_kosong == 0)
    )

    catat(
        "Harga negatif",
        harga_negatif,
        0,
        cek_status(harga_negatif == 0)
    )

    print("Kurs kosong    :", kurs_kosong)
    print("Harga kosong   :", harga_kosong)
    print("Harga negatif  :", harga_negatif)

    # Empat komoditas tidak memiliki referensi harga.
    komoditas_tanpa_harga = [
        "Cloves",
        "Mango/mangosteen",
        "Pepper",
        "Vanilla",
    ]

    harga_kosong_per_komoditas = (
        harga.groupBy("commodity_name")
        .agg(
            F.count("*").alias("jumlah_baris"),
            F.sum(
                F.when(
                    F.col("farmer_price_idr_per_kg").isNull(),
                    1
                ).otherwise(0)
            ).alias("harga_kosong")
        )
    )

    print("\nKetersediaan harga per komoditas:")

    harga_kosong_per_komoditas.orderBy(
        "commodity_name"
    ).show(truncate=False)

    # Pemeriksaan harga kosong hanya pada empat komoditas.
    harga_kosong_komoditas_tanpa_referensi = harga.filter(
        F.col("commodity_name").isin(
            komoditas_tanpa_harga
        )
        & F.col("farmer_price_idr_per_kg").isNull()
    ).count()

    total_baris_tanpa_referensi = harga.filter(
        F.col("commodity_name").isin(
            komoditas_tanpa_harga
        )
    ).count()

    catat(
        "Harga kosong komoditas tanpa referensi",
        harga_kosong_komoditas_tanpa_referensi,
        total_baris_tanpa_referensi,
        cek_status(
            harga_kosong_komoditas_tanpa_referensi
            == total_baris_tanpa_referensi
        )
    )

    # Enam komoditas dengan referensi harus memiliki harga.
    harga_kosong_komoditas_berreferensi = harga.filter(
        ~F.col("commodity_name").isin(
            komoditas_tanpa_harga
        )
        & F.col("farmer_price_idr_per_kg").isNull()
    ).count()

    catat(
        "Harga kosong komoditas dengan referensi",
        harga_kosong_komoditas_berreferensi,
        0,
        cek_status(
            harga_kosong_komoditas_berreferensi == 0
        )
    )

    # ========================================================
    # 8. AUDIT DUPLIKASI HARGA
    # ========================================================

    print("\n[8] Audit duplikasi harga...")

    kolom_kunci = [
        "date",
        "region_name",
        "commodity_name",
        "grade"
    ]

    duplikat_harga = (
        harga.groupBy(kolom_kunci)
        .count()
        .filter(F.col("count") > 1)
        .count()
    )

    catat(
        "Duplikasi kunci harga",
        duplikat_harga,
        0,
        cek_status(duplikat_harga == 0)
    )

    print("Duplikasi kunci:", duplikat_harga)

    # ========================================================
    # 9. AUDIT RENTANG TANGGAL
    # ========================================================

    print("\n[9] Audit rentang tanggal...")

    rentang = harga.agg(
        F.min("date").alias("tanggal_awal"),
        F.max("date").alias("tanggal_akhir")
    ).first()

    tanggal_awal = str(rentang["tanggal_awal"])
    tanggal_akhir = str(rentang["tanggal_akhir"])

    print("Tanggal awal :", tanggal_awal)
    print("Tanggal akhir:", tanggal_akhir)

    catat(
        "Tanggal awal",
        tanggal_awal,
        "2024-01-01",
        cek_status(tanggal_awal == "2024-01-01")
    )

    catat(
        "Tanggal akhir",
        tanggal_akhir,
        "2024-12-31",
        cek_status(tanggal_akhir == "2024-12-31")
    )

    # ========================================================
    # 10. AUDIT STRUKTUR DATASET
    # ========================================================

    print("\n[10] Audit struktur kolom...")

    print("\nKolom transaksi bersih:")
    print(transaksi.columns)

    print("\nKolom transaksi kotor:")
    print(kotor.columns)

    print("\nKolom harga petani:")
    print(harga.columns)

    catat(
        "Kolom harga petani",
        len(harga.columns),
        18,
        cek_status(len(harga.columns) == 18)
    )

    # ========================================================
    # 11. MENYIMPAN LAPORAN AUDIT
    # ========================================================

    print("\n[11] Menyimpan laporan audit...")

    laporan = pd.DataFrame(hasil_audit)

    laporan.to_csv(
        OUTPUT_AUDIT,
        index=False,
        encoding="utf-8-sig"
    )

    print("[TERSIMPAN]", OUTPUT_AUDIT)

    # ========================================================
    # 12. RINGKASAN AUDIT
    # ========================================================

    print("\n" + "=" * 75)
    print("RINGKASAN AUDIT AKHIR BRONZE")
    print("=" * 75)

    print(laporan.to_string(index=False))

    jumlah_lulus = (
        laporan["status"] == "LULUS"
    ).sum()

    jumlah_gagal = (
        laporan["status"] == "GAGAL"
    ).sum()

    print("\nJumlah pemeriksaan:", len(laporan))
    print("LULUS             :", jumlah_lulus)
    print("GAGAL             :", jumlah_gagal)

    if jumlah_gagal == 0:
        print("\n[BERHASIL] SELURUH AUDIT BRONZE LOLOS.")
    else:
        print("\n[PERHATIAN] MASIH ADA PEMERIKSAAN YANG GAGAL.")

    print("\nLaporan audit:", OUTPUT_AUDIT)

finally:
    spark.stop()

print("\n" + "=" * 75)
print("PROSES AUDIT AKHIR BRONZE SELESAI")
print("=" * 75)
