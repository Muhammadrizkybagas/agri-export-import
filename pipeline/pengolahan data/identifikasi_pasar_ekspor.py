
from pathlib import Path
import pandas as pd
import numpy as np
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

# ============================================================
# 1. KONFIGURASI DIREKTORI
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[2]

RAW_DIR = ROOT_DIR / "data" / "raw" / "comtrade"
OUTPUT_DIR = ROOT_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TAHUN_ANALISIS = range(2020, 2026)

# ============================================================
# 2. MEMBACA DATA EKSPOR UN COMTRADE
# ============================================================

print("=" * 70)
print("IDENTIFIKASI PASAR EKSPOR INDONESIA")
print("=" * 70)

data_tahunan = []

for tahun in TAHUN_ANALISIS:

    file_path = RAW_DIR / f"comtrade_{tahun}_X.parquet"

    if not file_path.exists():
        print(f"PERINGATAN: File tidak ditemukan: {file_path}")
        continue

    data = pd.read_parquet(file_path)

    data_tahunan.append(data)

    print(
        f"Tahun {tahun}: {len(data):,} baris"
    )

if not data_tahunan:
    raise FileNotFoundError(
        "Tidak ada file data ekspor UN Comtrade yang ditemukan."
    )

df = pd.concat(data_tahunan, ignore_index=True)

print(f"\nTotal data mentah: {len(df):,} baris")

# ============================================================
# 3. VALIDASI STRUKTUR DATA
# ============================================================

kolom_wajib = [
    "refYear",
    "reporterISO",
    "flowCode",
    "partnerCode",
    "partnerISO",
    "partnerDesc",
    "classificationCode",
    "cmdCode",
    "cmdDesc",
    "aggrLevel",
    "isLeaf",
    "isReported",
    "isAggregate",
    "primaryValue",
    "netWgt"
]

kolom_hilang = [
    kolom for kolom in kolom_wajib
    if kolom not in df.columns
]

if kolom_hilang:
    raise ValueError(
        f"Kolom berikut tidak ditemukan: {kolom_hilang}"
    )

# ============================================================
# 4. PEMBERSIHAN DATA
# ============================================================

print("\n" + "=" * 70)
print("PEMBERSIHAN DATA")
print("=" * 70)

jumlah_awal = len(df)

# Pastikan tipe data numerik
df["refYear"] = pd.to_numeric(
    df["refYear"], errors="coerce"
)

df["partnerCode"] = pd.to_numeric(
    df["partnerCode"], errors="coerce"
)

df["primaryValue"] = pd.to_numeric(
    df["primaryValue"], errors="coerce"
)

df["netWgt"] = pd.to_numeric(
    df["netWgt"], errors="coerce"
)

df["cmdCode"] = (
    df["cmdCode"]
    .astype("string")
    .str.strip()
)

# Hanya mengambil data ekspor Indonesia
df = df[
    (df["reporterISO"] == "IDN") &
    (df["flowCode"] == "X")
].copy()

# Mengambil kode HS enam digit
df = df[
    df["cmdCode"].str.fullmatch(r"\d{6}", na=False)
].copy()

# Mengambil partner negara, bukan World (partnerCode = 0)
df = df[
    df["partnerCode"].notna() &
    (df["partnerCode"] != 0)
].copy()

# Memastikan identitas negara tujuan tersedia
df = df[
    df["partnerISO"].notna() &
    df["partnerDesc"].notna()
].copy()

df = df[
    (df["partnerISO"].astype(str).str.strip() != "") &
    (df["partnerDesc"].astype(str).str.strip() != "")
].copy()

# Nilai ekspor harus tersedia
df = df[
    df["primaryValue"].notna()
].copy()

# Memastikan observasi merupakan level HS6
df = df[
    (df["aggrLevel"] == 6) &
    (df["isLeaf"] == True)
].copy()

# Catatan:
# isReported dan isAggregate tidak digunakan sebagai filter.
# Keduanya disimpan sebagai informasi status data.

jumlah_bersih = len(df)

print(f"Data awal       : {jumlah_awal:,}")
print(f"Data setelah filter: {jumlah_bersih:,}")
print(f"Data terbuang   : {jumlah_awal - jumlah_bersih:,}")

# ============================================================
# 5. VALIDASI KUALITAS DATA
# ============================================================

print("\n" + "=" * 70)
print("VALIDASI KUALITAS DATA")
print("=" * 70)

print("\nA. Jumlah observasi per tahun")
print(df["refYear"].value_counts().sort_index())

print("\nB. Status pelaporan")
print(
    pd.crosstab(
        df["refYear"],
        df["isReported"],
        margins=True
    )
)

print("\nC. Status agregasi")
print(
    pd.crosstab(
        df["refYear"],
        df["isAggregate"],
        margins=True
    )
)

print("\nD. Klasifikasi HS")
print(df["classificationCode"].value_counts(dropna=False))

print("\nE. Pemeriksaan nilai dan berat")

print("Nilai ekspor kosong:", df["primaryValue"].isna().sum())
print("Berat ekspor kosong:", df["netWgt"].isna().sum())

print("Nilai ekspor nol:", (df["primaryValue"] == 0).sum())
print("Nilai ekspor negatif:", (df["primaryValue"] < 0).sum())

print("Berat ekspor nol:", (df["netWgt"] == 0).sum())
print("Berat ekspor negatif:", (df["netWgt"] < 0).sum())

# ============================================================
# 6. PEMERIKSAAN DUPLIKASI
# ============================================================

kunci = [
    "refYear",
    "classificationCode",
    "cmdCode",
    "partnerCode"
]

duplikat = df.duplicated(
    subset=kunci,
    keep=False
)

print("\nJumlah baris duplikat berdasarkan kunci:", duplikat.sum())

# Tidak menghapus duplikat secara otomatis.
# Jika ditemukan, perlu diperiksa dimensi data lainnya.

# ============================================================
# 7. MENYIMPAN DATA OBSERVASI BERSIH
# ============================================================

kolom_simpan = [
    "refYear",
    "reporterISO",
    "flowCode",
    "partnerCode",
    "partnerISO",
    "partnerDesc",
    "classificationCode",
    "classificationSearchCode",
    "isOriginalClassification",
    "cmdCode",
    "cmdDesc",
    "aggrLevel",
    "isLeaf",
    "isReported",
    "isAggregate",
    "primaryValue",
    "netWgt"
]

kolom_simpan = [
    kolom for kolom in kolom_simpan
    if kolom in df.columns
]

observasi_bersih = df[kolom_simpan].copy()

observasi_bersih.to_csv(
    OUTPUT_DIR / "observasi_ekspor_bersih.csv",
    index=False
)

# ============================================================
# 8. AGREGASI PASAR EKSPOR
# ============================================================

print("\n" + "=" * 70)
print("AGREGASI PASAR EKSPOR")
print("=" * 70)

# Klasifikasi tetap dipisahkan agar HS5 dan HS6
# tidak langsung dicampur dalam satu kelompok.

kunci_agregasi = [
    "classificationCode",
    "cmdCode",
    "cmdDesc",
    "partnerCode",
    "partnerISO",
    "partnerDesc"
]

pasar = (
    df.groupby(kunci_agregasi, dropna=False)
    .agg(
        jumlah_observasi=("primaryValue", "count"),
        jumlah_tahun=("refYear", "nunique"),
        tahun_awal=("refYear", "min"),
        tahun_akhir=("refYear", "max"),
        total_nilai_usd=("primaryValue", "sum"),
        total_berat_kg=(
            "netWgt",
            lambda x: x.sum(min_count=1)
        ),
        jumlah_reported=("isReported", "sum"),
        jumlah_aggregate=("isAggregate", "sum")
    )
    .reset_index()
)

# Rata-rata nilai ekspor per tahun observasi
pasar["rata_rata_nilai_per_tahun"] = (
    pasar["total_nilai_usd"] / pasar["jumlah_tahun"]
)

# Nilai ekspor per kilogram jika berat tersedia dan positif
pasar["nilai_per_kg"] = np.where(
    pasar["total_berat_kg"] > 0,
    pasar["total_nilai_usd"] / pasar["total_berat_kg"],
    np.nan
)

# ============================================================
# 9. PEMERINGKATAN PASAR EKSPOR
# ============================================================

pasar = pasar.sort_values(
    by="total_nilai_usd",
    ascending=False
).reset_index(drop=True)

pasar["peringkat"] = np.arange(1, len(pasar) + 1)

kolom_pasar = [
    "peringkat",
    "classificationCode",
    "cmdCode",
    "cmdDesc",
    "partnerCode",
    "partnerISO",
    "partnerDesc",
    "jumlah_observasi",
    "jumlah_tahun",
    "tahun_awal",
    "tahun_akhir",
    "total_nilai_usd",
    "total_berat_kg",
    "rata_rata_nilai_per_tahun",
    "nilai_per_kg",
    "jumlah_reported",
    "jumlah_aggregate"
]

pasar = pasar[kolom_pasar]

pasar.to_csv(
    OUTPUT_DIR / "pasar_ekspor_indonesia.csv",
    index=False
)

print("\n10 pasar ekspor terbesar:")
print(
    pasar.head(10)[
        [
            "peringkat",
            "cmdCode",
            "partnerDesc",
            "jumlah_tahun",
            "total_nilai_usd",
            "total_berat_kg"
        ]
    ].to_string(index=False)
)

# ============================================================
# 10. MENYIAPKAN DAFTAR CALON TARIF DAN BIAYA EKSPOR
# ============================================================

# Daftar kandidat berdasarkan nilai ekspor tertinggi.
# Jumlah kandidat dapat disesuaikan.

JUMLAH_KANDIDAT = 100

kandidat = pasar.head(JUMLAH_KANDIDAT).copy()

kandidat["tarif_mfn_persen"] = np.nan
kandidat["tarif_preferensi_persen"] = np.nan
kandidat["perjanjian_perdagangan"] = ""
kandidat["tahun_tarif"] = np.nan
kandidat["sumber_tarif"] = ""
kandidat["status_tarif"] = "Belum dikumpulkan"

kandidat["biaya_karantina"] = np.nan
kandidat["biaya_dokumen"] = np.nan
kandidat["biaya_pelabuhan"] = np.nan
kandidat["biaya_freight"] = np.nan
kandidat["mata_uang_biaya"] = ""
kandidat["satuan_biaya"] = ""
kandidat["sumber_biaya"] = ""
kandidat["status_biaya"] = "Belum dikumpulkan"

kandidat["catatan"] = ""

kandidat.to_csv(
    OUTPUT_DIR / "kandidat_tarif_biaya_ekspor.csv",
    index=False
)

# ============================================================
# 11. LAPORAN VALIDASI
# ============================================================

validasi = (
    df.groupby("refYear")
    .agg(
        jumlah_observasi=("cmdCode", "count"),
        jumlah_komoditas=("cmdCode", "nunique"),
        jumlah_negara=("partnerISO", "nunique"),
        total_nilai_usd=("primaryValue", "sum"),
        total_berat_kg=(
            "netWgt",
            lambda x: x.sum(min_count=1)
        ),
        jumlah_reported=("isReported", "sum"),
        jumlah_aggregate=("isAggregate", "sum"),
        berat_kosong=("netWgt", lambda x: x.isna().sum())
    )
    .reset_index()
)

validasi.to_csv(
    OUTPUT_DIR / "validasi_ekspor.csv",
    index=False
)

# ============================================================
# 12. RINGKASAN HASIL
# ============================================================

print("\n" + "=" * 70)
print("PROSES SELESAI")
print("=" * 70)

print(f"Jumlah observasi bersih : {len(df):,}")
print(f"Jumlah komoditas HS6    : {df['cmdCode'].nunique():,}")
print(f"Jumlah negara tujuan    : {df['partnerISO'].nunique():,}")
print(f"Jumlah kombinasi pasar  : {len(pasar):,}")
print(f"Jumlah kandidat         : {len(kandidat):,}")

print("\nFile berhasil dibuat:")

print("- observasi_ekspor_bersih.csv")
print("- pasar_ekspor_indonesia.csv")
print("- kandidat_tarif_biaya_ekspor.csv")
print("- validasi_ekspor.csv")

print("\nLokasi penyimpanan:")
print(OUTPUT_DIR)


print("\n10 KANDIDAT PASAR EKSPOR TERBESAR")

print(
    pasar.head(10)[
        [
            "peringkat",
            "classificationCode",
            "cmdCode",
            "cmdDesc",
            "partnerISO",
            "partnerDesc",
            "jumlah_tahun",
            "total_nilai_usd",
            "total_berat_kg"
        ]
    ].to_string(index=False)
)
