
from pathlib import Path
import pandas as pd

FILES = {
    "Harga Dunia": Path("data/referensi/harga_dunia.csv"),
    "Kurs USD-IDR": Path("data/raw/kurs/kurs_usd_idr.csv"),
    "Wilayah Komoditas": Path(
        "data/referensi/wilayah_komoditas_10_komoditas.csv"
    ),
}

print("=" * 75)
print("PEMERIKSAAN SUMBER DATA HARGA PETANI HARIAN")
print("=" * 75)

for name, path in FILES.items():
    print(f"\n{'-' * 75}")
    print(f"DATASET: {name}")
    print(f"FILE   : {path}")

    if not path.exists():
        print("[TIDAK DITEMUKAN]")
        continue

    df = pd.read_csv(path)

    print(f"Jumlah baris : {len(df):,}")
    print("Kolom        :", df.columns.tolist())
    print("\nContoh data:")
    print(df.head(3).to_string(index=False))

    print("\nTipe data:")
    print(df.dtypes.to_string())

print("\n" + "=" * 75)
print("PEMERIKSAAN SELESAI")
print("=" * 75)
