
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

FILE_REFERENSI = ROOT / "data" / "referensi" / "MANIFEST.csv"
FILE_FINAL = ROOT / "data" / "MANIFEST.csv"

print("=" * 75)
print("AUDIT AKHIR MANIFEST DEVELOPER 1")
print("=" * 75)

df = pd.read_csv(FILE_FINAL)
df_ref = pd.read_csv(FILE_REFERENSI)

# 1. Jumlah dataset
print("\n1. JUMLAH DATASET")
print("Jumlah dataset:", len(df))

# 2. Pemeriksaan duplikasi
print("\n2. PEMERIKSAAN DUPLIKASI")

duplicate_dataset = df[df.duplicated("dataset", keep=False)]
duplicate_path = df[df.duplicated("file_path", keep=False)]

print("Dataset duplikat:", len(duplicate_dataset))
print("Path duplikat:", len(duplicate_path))

if len(duplicate_dataset):
    print(duplicate_dataset[["dataset", "file_path"]])

if len(duplicate_path):
    print(duplicate_path[["dataset", "file_path"]])

# 3. Pemeriksaan file
print("\n3. PEMERIKSAAN KEBERADAAN FILE")

missing_files = []

for _, row in df.iterrows():
    path = ROOT / row["file_path"]

    if not path.exists():
        missing_files.append(row["file_path"])
        print("[GAGAL]", row["file_path"])
    else:
        print("[OK]", row["dataset"])

# 4. Pemeriksaan status
print("\n4. DISTRIBUSI STATUS")
print(df["status"].value_counts(dropna=False).to_string())

# 5. Pemeriksaan download date
print("\n5. DOWNLOAD DATE")
print("Tanggal unduh belum diisi:", df["download_date"].isna().sum())
print("Tanggal unduh terisi:", df["download_date"].notna().sum())

# 6. Pemeriksaan jumlah baris CSV
print("\n6. VALIDASI JUMLAH BARIS CSV")

csv_errors = []

for _, row in df[df["format"] == "CSV"].iterrows():
    path = ROOT / row["file_path"]

    if not path.exists():
        continue

    actual_rows = len(pd.read_csv(path))

    if pd.isna(row["row_count"]) or actual_rows != int(row["row_count"]):
        csv_errors.append(row["dataset"])
        print(
            f"[TIDAK SESUAI] {row['dataset']} "
            f"| Manifest: {row['row_count']} "
            f"| Aktual: {actual_rows}"
        )
    else:
        print(f"[SESUAI] {row['dataset']} | {actual_rows} baris")

# 7. Bandingkan dua MANIFEST
print("\n7. PERBANDINGAN DUA MANIFEST")

same = df.equals(df_ref)
print("Isi kedua MANIFEST sama:", same)

# 8. Kesimpulan
print("\n" + "=" * 75)
print("KESIMPULAN AUDIT")
print("=" * 75)

checks = {
    "Jumlah dataset 17": len(df) == 17,
    "Tidak ada dataset duplikat": len(duplicate_dataset) == 0,
    "Tidak ada path duplikat": len(duplicate_path) == 0,
    "Semua file tersedia": len(missing_files) == 0,
    "Semua CSV sesuai jumlah baris": len(csv_errors) == 0,
    "Kedua MANIFEST identik": same
}

for name, result in checks.items():
    print(f"[{'LULUS' if result else 'GAGAL'}] {name}")

print("\nJumlah pemeriksaan lulus:", sum(checks.values()), "/", len(checks))
print("\nAUDIT SELESAI")
