
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

MANIFEST_FILE = ROOT / "data" / "referensi" / "MANIFEST.csv"
FINAL_FILE = ROOT / "data" / "MANIFEST.csv"

# Daftar file yang akan dicatat
datasets = [
    {
        "dataset": "BPS Luas Areal Perkebunan 2024",
        "source": "Badan Pusat Statistik",
        "file_path": "data/raw/bps/Luas Areal Tanaman Perkebunan Menurut Provinsi dan Jenis Tanaman, 2024.csv",
        "format": "CSV",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Data luas areal perkebunan menurut provinsi dan jenis tanaman"
    },
    {
        "dataset": "BPS Produksi Perkebunan 2024",
        "source": "Badan Pusat Statistik",
        "file_path": "data/raw/bps/Produksi Tanaman Perkebunan Menurut Provinsi dan Jenis Tanaman, 2024.csv",
        "format": "CSV",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Data produksi tanaman perkebunan menurut provinsi dan jenis tanaman"
    },
    {
        "dataset": "BPS Produksi Padi 2024",
        "source": "Badan Pusat Statistik",
        "file_path": "data/raw/bps/Luas Panen, Produktivitas, dan Produksi Padi Menurut Provinsi, 2024.csv",
        "format": "CSV",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Data luas panen, produktivitas, dan produksi padi menurut provinsi"
    },
    {
        "dataset": "BPS Produksi Buah Tahunan 2024",
        "source": "Badan Pusat Statistik",
        "file_path": "data/raw/bps/Produksi Tanaman Buah-buahan dan Sayuran Tahunan Menurut Provinsi dan Jenis Tanaman, 2024.csv",
        "format": "CSV",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Data produksi buah-buahan dan sayuran tahunan menurut provinsi"
    },
    {
        "dataset": "Statistik Perkebunan Indonesia 2024",
        "source": "Publikasi Statistik Perkebunan",
        "file_path": "data/raw/bps/statistik_perkebunan_2024.pdf.pdf",
        "format": "PDF",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Referensi tabel komoditas lada dan cengkeh"
    },
    {
        "dataset": "Outlook Vanili 2024",
        "source": "Publikasi Outlook Vanili",
        "file_path": "data/raw/bps/OUTLOOK_VANILI_2024.pdf",
        "format": "PDF",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Referensi produksi vanili menurut provinsi, Lampiran 12"
    },
    {
        "dataset": "Referensi Wilayah 10 Komoditas 2024",
        "source": "Kompilasi BPS dan publikasi komoditas",
        "file_path": "data/referensi/wilayah_komoditas_10_komoditas.csv",
        "format": "CSV",
        "frequency": "Tahunan",
        "period_start": "2024",
        "period_end": "2024",
        "notes": "Referensi luas dan produksi 10 komoditas menurut provinsi"
    },
    {
        "dataset": "Kalender Panen Komoditas",
        "source": "FAO GIEWS",
        "file_path": "data/referensi/kalender_panen.csv",
        "format": "CSV",
        "frequency": "Musiman",
        "period_start": "",
        "period_end": "",
        "notes": "Kalender nasional musim tanam dan panen padi Indonesia"
    }
]

print("=" * 70)
print("PENAMBAHAN MANIFEST BPS DAN REFERENSI")
print("=" * 70)

df = pd.read_csv(MANIFEST_FILE)

for item in datasets:
    file_path = ROOT / item["file_path"]

    if not file_path.exists():
        print(f"[TIDAK DITEMUKAN] {item['file_path']}")
        continue

    # Hitung jumlah baris untuk CSV
    if item["format"] == "CSV":
        row_count = len(pd.read_csv(file_path))
    else:
        row_count = pd.NA

    file_size_kb = round(file_path.stat().st_size / 1024, 2)

    modified_at = pd.Timestamp(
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
        "file_modified_at": modified_at,
        "download_date": pd.NA,
        "status": "TERSEDIA",
        "notes": item["notes"]
    }

    # Hindari entri ganda ketika script dijalankan ulang
    df = df[df["dataset"] != item["dataset"]]

    df = pd.concat(
        [df, pd.DataFrame([record])],
        ignore_index=True
    )

    print(
        f"[DITAMBAHKAN] {item['dataset']} "
        f"| Baris: {row_count}"
    )

# Periksa semua path dalam MANIFEST
print("\nPEMERIKSAAN SELURUH PATH")

for _, row in df.iterrows():
    path = ROOT / row["file_path"]

    if path.exists():
        row_status = "TERSEDIA"
    else:
        row_status = "TIDAK DITEMUKAN"

    print(f"[{row_status}] {row['dataset']}")

# Simpan dua salinan MANIFEST
df.to_csv(
    MANIFEST_FILE,
    index=False,
    encoding="utf-8-sig"
)

FINAL_FILE.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(
    FINAL_FILE,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 70)
print("RINGKASAN MANIFEST TERBARU")
print("=" * 70)

print("Jumlah dataset:", len(df))

print("\nDistribusi sumber:")
print(df["source"].value_counts().to_string())

print("\nDistribusi format:")
print(df["format"].value_counts().to_string())

print("\nMANIFEST referensi:", MANIFEST_FILE)
print("MANIFEST final:", FINAL_FILE)

print("\nPROSES SELESAI")
