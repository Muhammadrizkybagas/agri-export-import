
from pathlib import Path
import csv
from datetime import datetime
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
OUTPUT = RAW_DIR / "MANIFEST.csv"

# Metadata tambahan berdasarkan sumber dan isi file yang sudah diperiksa.
METADATA = {
    "comtrade_2024_X.parquet": {
        "dataset": "UN Comtrade Export",
        "source": "UN Comtrade",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Data ekspor tahun 2024, flow X"
    },
    "comtrade_2024_M.parquet": {
        "dataset": "UN Comtrade Import",
        "source": "UN Comtrade",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Data impor tahun 2024, flow M"
    },
    "world_bank_pink_sheet_monthly.xlsx": {
        "dataset": "World Bank Pink Sheet Original",
        "source": "World Bank",
        "frequency": "Bulanan",
        "period_start": "1960-01",
        "period_end": "2026-11",
        "row_count": 803,
        "notes": "File Excel sumber asli, sheet Monthly Prices"
    },
    "Production_Crops_Livestock_E_All_Data_(Normalized).zip": {
        "dataset": "FAOSTAT Crops and Livestock Normalized Original",
        "source": "FAOSTAT",
        "frequency": "Tahunan",
        "notes": "Arsip ZIP sumber asli FAOSTAT"
    },
    "faostat_indonesia_2024.csv": {
        "dataset": "FAOSTAT Indonesia 2024 Extract",
        "source": "FAOSTAT",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Hasil ekstraksi data Indonesia tahun 2024 dari ZIP FAOSTAT"
    },
    "kurs_usd_idr.csv": {
        "dataset": "BI JISDOR USD IDR Processed",
        "source": "Bank Indonesia",
        "frequency": "Harian",
        "period_start": "2013-05-20",
        "period_end": "2026-11-30",
        "notes": "Data hasil pengolahan dari file JISDOR historis.xlsx"
    },
    "jisdor_historis.xlsx": {
        "dataset": "BI JISDOR Historical Original",
        "source": "Bank Indonesia",
        "frequency": "Harian",
        "period_start": "2013-05-20",
        "period_end": "2026-11-30",
        "notes": "File Excel sumber historis JISDOR"
    },
    "pink_sheet_2024_preview.csv": {
        "dataset": "World Bank Pink Sheet 2024 Preview",
        "source": "World Bank",
        "frequency": "Bulanan",
        "period_start": "2024-01",
        "period_end": "2024-12",
        "notes": "File preview hasil ekstraksi Pink Sheet untuk tahun 2024"
    },
    "cloves_2024.txt": {
        "dataset": "BPS Cloves 2024 Extract",
        "source": "BPS",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Hasil ekstraksi tabel cengkeh dari publikasi statistik perkebunan"
    },
    "pepper_2024.txt": {
        "dataset": "BPS Pepper 2024 Extract",
        "source": "BPS",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Hasil ekstraksi tabel lada dari publikasi statistik perkebunan"
    },
}

# Metadata berdasarkan pola nama file.
BPS_NOTES = {
    "Luas Areal Tanaman Perkebunan Menurut Provinsi dan Jenis Tanaman, 2024.csv":
        "Data luas areal perkebunan menurut provinsi dan jenis tanaman tahun 2024",
    "Produksi Tanaman Perkebunan Menurut Provinsi dan Jenis Tanaman, 2024.csv":
        "Data produksi perkebunan menurut provinsi dan jenis tanaman tahun 2024",
    "Luas Panen, Produktivitas, dan Produksi Padi Menurut Provinsi, 2024.csv":
        "Data luas panen, produktivitas, dan produksi padi menurut provinsi tahun 2024",
    "Produksi Tanaman Buah-buahan dan Sayuran Tahunan Menurut Provinsi dan Jenis Tanaman, 2024.csv":
        "Data produksi buah-buahan dan sayuran tahunan menurut provinsi tahun 2024",
    "OUTLOOK_VANILI_2024.pdf":
        "Publikasi Outlook Komoditas Vanili 2024",
    "statistik_perkebunan_2024.pdf.pdf":
        "Publikasi Statistik Tanaman Perkebunan Tahunan Indonesia 2024",
}


def hitung_baris_csv(path):
    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            return max(sum(1 for _ in csv.reader(f)) - 1, 0)
    except Exception:
        return ""


def hitung_baris_parquet(path):
    try:
        import pyarrow.parquet as pq
        return pq.ParquetFile(path).metadata.num_rows
    except Exception:
        return ""


def metadata_file(path):
    nama = path.name
    ext = path.suffix.lower()

    info = METADATA.get(nama, {}).copy()

    if not info:
        info = {
            "dataset": nama.rsplit(".", 1)[0],
            "source": "BPS" if "bps" in path.parts else "Tidak diketahui",
            "frequency": "",
            "period_start": "",
            "period_end": "",
            "notes": BPS_NOTES.get(nama, "")
        }

        if "2024" in nama:
            info["period_start"] = "2024"
            info["period_end"] = "2024"
            info["frequency"] = "Tahunan"

    if ext == ".csv":
        file_format = "CSV"
        row_count = hitung_baris_csv(path)
    elif ext == ".parquet":
        file_format = "PARQUET"
        row_count = hitung_baris_parquet(path)
    elif ext == ".xlsx":
        file_format = "XLSX"
        row_count = info.get("row_count", "")
    elif ext == ".pdf":
        file_format = "PDF"
        row_count = ""
    elif ext == ".zip":
        file_format = "ZIP"
        row_count = ""
    elif ext == ".txt":
        file_format = "TXT"
        row_count = ""
    else:
        file_format = ext.replace(".", "").upper()
        row_count = ""

    return {
        "dataset": info.get("dataset", nama),
        "source": info.get("source", ""),
        "file_path": path.relative_to(ROOT).as_posix(),
        "format": file_format,
        "frequency": info.get("frequency", ""),
        "period_start": info.get("period_start", ""),
        "period_end": info.get("period_end", ""),
        "row_count": row_count,
        "file_size_kb": round(path.stat().st_size / 1024, 2),
        "file_modified_at": datetime.fromtimestamp(
            path.stat().st_mtime
        ).strftime("%Y-%m-%d %H:%M:%S"),
        "download_date": "",
        "status": "TERSEDIA",
        "notes": info.get("notes", "")
    }


def main():
    files = sorted(
        p for p in RAW_DIR.rglob("*")
        if p.is_file() and p.name != "MANIFEST.csv"
    )

    columns = [
        "dataset",
        "source",
        "file_path",
        "format",
        "frequency",
        "period_start",
        "period_end",
        "row_count",
        "file_size_kb",
        "file_modified_at",
        "download_date",
        "status",
        "notes"
    ]

    rows = [metadata_file(p) for p in files]

    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    print("=" * 75)
    print("PEMBUATAN MANIFEST DATA RAW")
    print("=" * 75)
    print(f"Jumlah file tercatat : {len(rows)}")
    print(f"Jumlah kolom         : {len(columns)}")
    print(f"File output          : {OUTPUT.relative_to(ROOT)}")
    print()

    for row in rows:
        print(f"[{row['format']}] {row['file_path']}")

    print()
    print("Manifest berhasil dibuat.")


if __name__ == "__main__":
    main()

