
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "data" / "referensi"
    / "faostat_10_komoditas_2024.csv"
)

FLAG_FILE = (
    ROOT / "data" / "referensi"
    / "referensi_flag_faostat.csv"
)

OUTPUT_FILE = (
    ROOT / "data" / "referensi"
    / "faostat_10_komoditas_2024_lengkap.csv"
)

AUDIT_FILE = (
    ROOT / "data" / "referensi"
    / "audit_flag_faostat.csv"
)

print("=" * 65)
print("PENGGABUNGAN DATA DAN REFERENSI FLAG FAOSTAT")
print("=" * 65)

# 1. Membaca data
data = pd.read_csv(INPUT_FILE)
flags = pd.read_csv(FLAG_FILE)

# 2. Membersihkan spasi pada kode dan deskripsi flag
data["Flag"] = data["Flag"].astype("string").str.strip()
flags["Flag"] = flags["Flag"].astype("string").str.strip()
flags[" Description"] = (
    flags[" Description"].astype("string").str.strip()
)

# 3. Menggabungkan keterangan flag
data = data.merge(
    flags,
    on="Flag",
    how="left"
)

data = data.rename(
    columns={" Description": "flag_description"}
)

# 4. Menyimpan data lengkap
data.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# 5. Membuat audit distribusi flag
audit = (
    data.groupby(
        ["Flag", "flag_description"],
        dropna=False
    )
    .size()
    .reset_index(name="jumlah_data")
)

audit["persentase"] = (
    audit["jumlah_data"] / len(data) * 100
).round(2)

audit.to_csv(
    AUDIT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# 6. Pemeriksaan hasil
print("\nJumlah baris sebelum penggabungan:", len(data))
print("Jumlah baris setelah penggabungan:", len(data))
print("Jumlah data tanpa keterangan flag:", 
      data["flag_description"].isna().sum())

print("\nDistribusi flag:")
print(audit.to_string(index=False))

print("\nJumlah komoditas:",
      data["Item"].nunique() if "Item" in data.columns
      else data["commodity_name"].nunique())

print("\nFile berhasil disimpan:")
print(OUTPUT_FILE)
print(AUDIT_FILE)

print("\nPEMERIKSAAN SELESAI")
