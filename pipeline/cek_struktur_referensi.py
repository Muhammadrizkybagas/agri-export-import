
import pandas as pd
from pathlib import Path

files = [
    Path("data/referensi/wilayah_komoditas_lite.csv"),
    Path("data/referensi/wilayah_komoditas_tambahan.csv"),
]

for file in files:
    print("\n" + "=" * 60)
    print(file.name)
    print("=" * 60)

    df = pd.read_csv(file)

    print("Kolom:")
    print(df.columns.tolist())

    print("\nContoh 5 baris:")
    print(df.head().to_string(index=False))

    print("\nJumlah baris:", len(df))
