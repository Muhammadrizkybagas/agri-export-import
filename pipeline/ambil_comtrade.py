
import os
import time
import pandas as pd
import comtradeapicall

from pathlib import Path
from dotenv import load_dotenv

# ==========================================
# 1. KONFIGURASI
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_DIR / ".env")

API_KEY = os.getenv("COMTRADE_KEY")

if not API_KEY:
    raise ValueError("COMTRADE_KEY tidak ditemukan.")

TAHUN = "2024"
REPORTER = "360"
FLOWS = ["X", "M"]

FILE_KOMODITAS = (
    PROJECT_DIR / "data/referensi/komoditas_lite.csv"
)

FILE_NEGARA = (
    PROJECT_DIR / "data/referensi/negara_mitra.csv"
)

OUTPUT_DIR = PROJECT_DIR / "data/raw/comtrade"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. MEMBACA REFERENSI
# ==========================================

df_komoditas = pd.read_csv(
    FILE_KOMODITAS,
    dtype={"hs4_parent": str, "hs6_code": str}
)

df_negara = pd.read_csv(
    FILE_NEGARA,
    dtype={"partner_code": str}
)

hs6_codes = (
    df_komoditas["hs6_code"]
    .drop_duplicates()
    .tolist()
)

partner_codes = (
    df_negara["partner_code"]
    .drop_duplicates()
    .tolist()
)

print("Jumlah kode HS6:", len(hs6_codes))
print("Jumlah negara mitra:", len(partner_codes))


# ==========================================
# 3. FUNGSI PENGAMBILAN DATA
# ==========================================

def ambil_data(flow):

    nama_file = f"comtrade_{TAHUN}_{flow}.parquet"
    output_file = OUTPUT_DIR / nama_file

    # Cek apakah file sudah tersedia
    if output_file.exists():
        print(f"\nFile sudah tersedia: {nama_file}")
        print("Pengambilan data dilewati.")
        return

    print(f"\nMengambil data flow {flow}...")

    df = comtradeapicall.getFinalData(
        subscription_key=API_KEY,
        typeCode="C",
        freqCode="A",
        clCode="HS",
        period=TAHUN,
        reporterCode=REPORTER,
        cmdCode=",".join(hs6_codes),
        flowCode=flow,
        partnerCode=",".join(partner_codes),
        partner2Code=None,
        customsCode=None,
        motCode=None,
        maxRecords=100000,
        format_output="JSON",
        aggregateBy=None,
        breakdownMode="classic",
        countOnly=None,
        includeDesc=True
    )

    if df is None or df.empty:
        print(f"Tidak ada data untuk flow {flow}.")
        return

    # Menyamakan format kode HS
    df["cmdCode"] = (
        df["cmdCode"].astype(str).str.zfill(6)
    )

    # Menyimpan hasil
    df.to_parquet(output_file, index=False)

    print("Pengambilan data berhasil!")
    print("Jumlah baris:", len(df))
    print("File:", output_file.name)
    

# ==========================================
# 4. MENJALANKAN PIPELINE
# ==========================================

for i, flow in enumerate(FLOWS):

    ambil_data(flow)

    if i < len(FLOWS) - 1:
        time.sleep(1.2)


print("\nPipeline Comtrade selesai.")
