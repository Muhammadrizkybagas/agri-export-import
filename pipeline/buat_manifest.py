
from pathlib import Path
from datetime import datetime
import pandas as pd

# =====================================================
# KONFIGURASI
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = PROJECT_DIR / "data" / "referensi" / "MANIFEST.csv"

FILES = [
    {
        "path": "data/raw/comtrade/comtrade_2024_X.parquet",
        "dataset": "UN Comtrade Export",
        "source": "UN Comtrade",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Data ekspor tahun 2024, flow X"
    },
    {
        "path": "data/raw/comtrade/comtrade_2024_M.parquet",
        "dataset": "UN Comtrade Import",
        "source": "UN Comtrade",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Data impor tahun 2024, flow M"
    },
    {
        "path": "data/raw/referensi/world_bank_pink_sheet_monthly.xlsx",
        "dataset": "World Bank Pink Sheet Original",
        "source": "World Bank",
        "frequency": "Bulanan",
        "period_start": "1960-01",
        "period_end": "2026-11",
        "notes": "File Excel sumber asli"
    },
    {
        "path": "data/referensi/harga_dunia.csv",
        "dataset": "Harga Komoditas Dunia",
        "source": "World Bank Pink Sheet",
        "frequency": "Bulanan",
        "period_start": "1960-01",
        "period_end": "2026-11",
        "notes": "Hasil ekstraksi dan konversi satuan harga"
    },
    {
        "path": "data/raw/referensi/jisdor_historis.xlsx",
        "dataset": "BI JISDOR Original",
        "source": "Bank Indonesia",
        "frequency": "Harian",
        "period_start": "2013-05-20",
        "period_end": "2026-11-30",
        "notes": "File Excel sumber asli"
    },
    {
        "path": "data/referensi/kurs_usd_idr.csv",
        "dataset": "Kurs USD IDR",
        "source": "Bank Indonesia JISDOR",
        "frequency": "Harian",
        "period_start": "2013-05-20",
        "period_end": "2026-11-30",
        "notes": "Hasil ekstraksi dan pembersihan data JISDOR"
    }
]


# =====================================================
# FUNGSI PEMERIKSAAN
# =====================================================


def get_row_count(file_path, item):
    suffix = file_path.suffix.lower()

    if suffix == ".csv":
        return len(pd.read_csv(file_path))

    elif suffix == ".parquet":
        return len(pd.read_parquet(file_path))

    elif suffix == ".xlsx":

        if item["dataset"] == "World Bank Pink Sheet Original":
            df = pd.read_excel(
                file_path,
                sheet_name="Monthly Prices",
                header=4,
                skiprows=[5]
            )

        elif item["dataset"] == "BI JISDOR Original":
            df = pd.read_excel(
                file_path,
                sheet_name="Informasi Kurs Jisdor",
                header=4
            )

        else:
            df = pd.read_excel(file_path)

        return len(df)

    return None



# =====================================================
# PEMBUATAN MANIFEST
# =====================================================

manifest = []

for item in FILES:

    full_path = PROJECT_DIR / item["path"]

    if not full_path.exists():
        print(f"[TIDAK DITEMUKAN] {item['path']}")
        status = "FILE TIDAK DITEMUKAN"
        row_count = None
        file_size = None
        modified_at = None

    else:
        print(f"[DIPROSES] {item['path']}")

        status = "TERSEDIA"
        row_count = get_row_count(full_path, item)
        file_size = round(full_path.stat().st_size / 1024, 2)

        modified_at = datetime.fromtimestamp(
            full_path.stat().st_mtime
        ).strftime("%Y-%m-%d %H:%M:%S")

    manifest.append({
        "dataset": item["dataset"],
        "source": item["source"],
        "file_path": item["path"],
        "format": full_path.suffix.replace(".", "").upper(),
        "frequency": item["frequency"],
        "period_start": item["period_start"],
        "period_end": item["period_end"],
        "row_count": row_count,
        "file_size_kb": file_size,
        "file_modified_at": modified_at,
        "download_date": "",
        "status": status,
        "notes": item["notes"]
    })


# =====================================================
# SIMPAN MANIFEST
# =====================================================

df_manifest = pd.DataFrame(manifest)

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

df_manifest.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 55)
print("MANIFEST BERHASIL DIBUAT")
print("=" * 55)

print(df_manifest.to_string(index=False))

print(f"\nLokasi file: {OUTPUT_FILE}")

