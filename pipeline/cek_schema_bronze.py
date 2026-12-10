
from pathlib import Path
import pyarrow.parquet as pq
import pyarrow.dataset as ds

ROOT = Path(__file__).resolve().parent.parent

DATASETS = {
    "TRANSAKSI PETANI": ROOT / "data/bronze/transaksi_petani",
    "HARGA PETANI HARIAN": ROOT / "data/bronze/harga_petani_harian",
    "COMTRADE EKSPOR": ROOT / "data/raw/comtrade/comtrade_2024_X.parquet",
    "COMTRADE IMPOR": ROOT / "data/raw/comtrade/comtrade_2024_M.parquet",
}

for nama, path in DATASETS.items():
    print("\n" + "=" * 80)
    print(nama)
    print("=" * 80)

    if not path.exists():
        print("[TIDAK DITEMUKAN]", path)
        continue

    try:
        if path.is_dir():
            dataset = ds.dataset(str(path), format="parquet")
            schema = dataset.schema
            jumlah_baris = dataset.count_rows()
        else:
            parquet_file = pq.ParquetFile(path)
            schema = parquet_file.schema_arrow
            jumlah_baris = parquet_file.metadata.num_rows

        print("Jumlah baris:", jumlah_baris)
        print("\nKolom dan tipe data:")

        for field in schema:
            print(f"- {field.name}: {field.type}")

    except Exception as e:
        print("GAGAL MEMBACA:", str(e))
