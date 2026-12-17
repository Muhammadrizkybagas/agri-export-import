import os
import time
import pandas as pd
import comtradeapicall

from pathlib import Path
from dotenv import load_dotenv

# 1. KONFIGURASI

PROJECT_DIR = Path(__file__).resolve().parents[2]

ENV_FILE = PROJECT_DIR / ".env"

print("Lokasi script :", Path(__file__).resolve())
print("Root project  :", PROJECT_DIR)
print("Lokasi .env   :", ENV_FILE)
print(".env tersedia :", ENV_FILE.exists())

load_dotenv(ENV_FILE, override=True)

API_KEY = os.getenv("COMTRADE_KEY")

print("API Key terbaca:", bool(API_KEY))

if not API_KEY:
    raise ValueError("COMTRADE_KEY tidak ditemukan di file .env.")

TAHUN = list(range(2020, 2027))

REPORTER = "360"  # Indonesia
FLOWS = ["X", "M"]

FILE_KOMODITAS = (
    PROJECT_DIR / "data/referensi/komoditas_lite.csv"
)

OUTPUT_DIR = PROJECT_DIR / "data/raw/comtrade"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MAX_RECORDS = 250000
JEDA_API = 1.2

# 2. MEMBACA REFERENSI KOMODITAS

df_komoditas = pd.read_csv(
    FILE_KOMODITAS,
    dtype={"hs4_parent": str, "hs6_code": str}
)

hs6_codes = (
    df_komoditas["hs6_code"]
    .dropna()
    .astype(str)
    .str.zfill(6)
    .drop_duplicates()
    .tolist()
)

if not hs6_codes:
    raise ValueError("Daftar HS6 kosong.")

print("Jumlah kode HS6:", len(hs6_codes))
print("Periode:", TAHUN)
print("Reporter:", REPORTER)
print("Negara mitra: seluruh negara yang tersedia")

# 3. FUNGSI PENGAMBILAN DATA

def ambil_data(flow):

    nama_file = f"comtrade_{'export' if flow == 'X' else 'import'}.parquet"
    output_file = OUTPUT_DIR / nama_file

    # Menampung hasil semua tahun
    seluruh_data = []

    print("\n" + "=" * 55)
    print(f"MENGAMBIL DATA FLOW: {flow}")
    print("=" * 55)

    for tahun in TAHUN:

        file_tahunan = OUTPUT_DIR / (
            f"comtrade_{tahun}_{flow}.parquet"
        )

        # Resume: lewati tahun yang sudah berhasil diambil
        if file_tahunan.exists() and tahun != 2024:
            print(f"\n[{tahun}] File sudah tersedia, membaca ulang...")
            df_tahun = pd.read_parquet(file_tahunan)

        else:
            print(f"\n[{tahun}] Mengambil data dari UN Comtrade...")

            try:
                df_tahun = comtradeapicall.getFinalData(
                    subscription_key=API_KEY,
                    typeCode="C",
                    freqCode="A",
                    clCode="HS",
                    period=str(tahun),
                    reporterCode=REPORTER,
                    cmdCode=",".join(hs6_codes),
                    flowCode=flow,

                    # None = seluruh negara mitra
                    partnerCode=None,

                    partner2Code=None,
                    customsCode=None,
                    motCode=None,
                    maxRecords=MAX_RECORDS,
                    format_output="JSON",
                    aggregateBy=None,
                    breakdownMode="classic",
                    countOnly=None,
                    includeDesc=True
                )

                if df_tahun is None or df_tahun.empty:
                    print(f"[{tahun}] Tidak ada data.")
                    continue

                # Standarisasi kode HS6
                df_tahun["cmdCode"] = (
                    df_tahun["cmdCode"]
                    .astype(str)
                    .str.zfill(6)
                )

                # Simpan data per tahun agar bisa dilanjutkan
                df_tahun.to_parquet(
                    file_tahunan,
                    index=False
                )

                print(f"[{tahun}] Berhasil: {len(df_tahun):,} baris")

                # Peringatan jika mencapai batas pengambilan
                if len(df_tahun) >= MAX_RECORDS:
                    print(
                        f"PERINGATAN: jumlah baris mencapai "
                        f"{MAX_RECORDS:,}. Perlu cek kelengkapan data "
                        "karena hasil mungkin terpotong."
                    )

                time.sleep(JEDA_API)

            except Exception as e:
                print(f"[{tahun}] Gagal mengambil data: {e}")
                continue

        seluruh_data.append(df_tahun)

    # 4. MENGGABUNGKAN SELURUH TAHUN

    if not seluruh_data:
        print(f"\nTidak ada data berhasil untuk flow {flow}.")
        return

    df_final = pd.concat(
        seluruh_data,
        ignore_index=True
    )

    # Menyamakan tipe tahun
    if "refYear" in df_final.columns:
        df_final["refYear"] = pd.to_numeric(
            df_final["refYear"],
            errors="coerce"
        ).astype("Int64")

    # Simpan data gabungan
    df_final.to_parquet(
        output_file,
        index=False
    )

    print("\nPenggabungan selesai!")
    print("Jumlah baris:", f"{len(df_final):,}")
    print("Jumlah tahun:", df_final["refYear"].nunique())
    print("Tahun tersedia:", sorted(
        df_final["refYear"].dropna().unique().tolist()
    ))
    print("Jumlah negara mitra:", df_final["partnerISO"].nunique())
    print("Jumlah HS6:", df_final["cmdCode"].nunique())
    print("File:", output_file)


# 5. MENJALANKAN PIPELINE

for i, flow in enumerate(FLOWS):

    ambil_data(flow)

    if i < len(FLOWS) - 1:
        time.sleep(JEDA_API)

print("\nPipeline Comtrade selesai.")
