
from pathlib import Path
import pandas as pd

FOLDER = Path("data/raw/bps")

FILES = [
    "Luas Panen, Produktivitas, dan Produksi Padi Menurut Provinsi, 2024.csv",
    "Produksi Tanaman Buah-buahan dan Sayuran Tahunan Menurut Provinsi dan Jenis Tanaman, 2024.csv",
]

for filename in FILES:
    path = FOLDER / filename

    print("\n" + "=" * 70)
    print(filename)
    print("=" * 70)

    if not path.exists():
        print("[TIDAK DITEMUKAN]", path)
        continue

    df = pd.read_csv(path, header=None)

    print("Ukuran data:", df.shape)
    print("\n10 baris pertama:")
    print(df.head(10).to_string(index=False, header=False))

    print("\n10 baris terakhir:")
    print(df.tail(10).to_string(index=False, header=False))
