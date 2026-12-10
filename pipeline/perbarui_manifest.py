
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

MANIFEST_FILE = ROOT / "data" / "referensi" / "MANIFEST.csv"
FINAL_FILE = ROOT / "data" / "MANIFEST.csv"

print("=" * 70)
print("PEMBARUAN MANIFEST DEVELOPER 1")
print("=" * 70)

# 1. Baca MANIFEST lama
if not MANIFEST_FILE.exists():
    raise FileNotFoundError(f"MANIFEST tidak ditemukan: {MANIFEST_FILE}")

df = pd.read_csv(MANIFEST_FILE)

# 2. Perbaiki lokasi file yang sebelumnya keliru
perbaikan_path = {
    "data/raw/referensi/world_bank_pink_sheet_monthly.xlsx":
        "data/raw/pink_sheet/world_bank_pink_sheet_monthly.xlsx",

    "data/referensi/kurs_usd_idr.csv":
        "data/raw/kurs/kurs_usd_idr.csv"
}

df["file_path"] = df["file_path"].replace(perbaikan_path)

# 3. Daftar file FAOSTAT yang akan ditambahkan
faostat_files = [
    {
        "dataset": "FAOSTAT Original Normalized",
        "source": "FAOSTAT",
        "file_path": "data/raw/faostat/Production_Crops_Livestock_E_All_Data_(Normalized).zip",
        "format": "ZIP",
        "frequency": "Tahunan",
        "period_start": "1961",
        "period_end": "2024",
        "notes": "Arsip data FAOSTAT normalized beserta file referensi"
    },
    {
        "dataset": "FAOSTAT Indonesia 2024",
        "source": "FAOSTAT",
        "file_path": "data/raw/faostat/faostat_indonesia_2024.csv",
        "format": "CSV",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Hasil penyaringan data FAOSTAT untuk Indonesia tahun 2024"
    },
    {
        "dataset": "FAOSTAT 10 Komoditas 2024",
        "source": "FAOSTAT",
        "file_path": "data/referensi/faostat_10_komoditas_2024_lengkap.csv",
        "format": "CSV",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "10 komoditas, 3 elemen per komoditas, dilengkapi keterangan flag resmi"
    }
]

# 4. Tambahkan file yang tersedia
kolom = df.columns.tolist()

for item in faostat_files:

    file_path = ROOT / item["file_path"]

    if not file_path.exists():
        print(f"[TIDAK DITEMUKAN] {item['file_path']}")
        continue

    # Hitung jumlah baris untuk CSV
    if item["format"] == "CSV":
        row_count = len(pd.read_csv(file_path))
    else:
        row_count = pd.NA

    # Informasi aktual file
    file_size_kb = round(file_path.stat().st_size / 1024, 2)

    file_modified_at = pd.Timestamp(
        file_path.stat().st_mtime,
        unit="s"
    ).strftime("%Y-%m-%d %H:%M:%S")

    record = {
        "dataset": item["dataset"],
        "source": item["source"],
        "file_path": item["file_path"],
        "format": item["format"],
        "frequency": item["frequency"],
        "period_start": item["period_start"],
        "period_end": item["period_end"],
        "row_count": row_count,
        "file_size_kb": file_size_kb,
        "file_modified_at": file_modified_at,
        "download_date": pd.NA,
        "status": "TERSEDIA",
        "notes": item["notes"]
    }

    # Hindari penambahan dataset yang sama dua kali
    df = df[df["dataset"] != item["dataset"]]
    df = pd.concat(
        [df, pd.DataFrame([record])],
        ignore_index=True
    )

    print(f"[DITAMBAHKAN] {item['dataset']}")

# 5. Validasi seluruh lokasi file
print("\nPEMERIKSAAN LOKASI FILE")

for _, row in df.iterrows():
    path = ROOT / row["file_path"]

    if path.exists():
        print(f"[TERSEDIA] {row['dataset']}")
    else:
        print(f"[TIDAK DITEMUKAN] {row['dataset']} -> {row['file_path']}")

# 6. Simpan MANIFEST referensi
df.to_csv(
    MANIFEST_FILE,
    index=False,
    encoding="utf-8-sig"
)

# 7. Simpan salinan MANIFEST final
FINAL_FILE.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(
    FINAL_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 70)
print("RINGKASAN MANIFEST")
print("=" * 70)

print("Jumlah dataset:", len(df))
print("\nDistribusi sumber:")
print(df["source"].value_counts().to_string())

print("\nDistribusi format:")
print(df["format"].value_counts().to_string())

print("\nMANIFEST referensi:", MANIFEST_FILE)
print("MANIFEST final:", FINAL_FILE)

print("\nPEMBARUAN MANIFEST SELESAI")
