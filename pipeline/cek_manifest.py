
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "data" / "referensi" / "MANIFEST.csv"

print("=" * 65)
print("PEMERIKSAAN MANIFEST DEVELOPER 1")
print("=" * 65)

if not FILE.exists():
    print("MANIFEST belum ditemukan:", FILE)
else:
    df = pd.read_csv(FILE)

    print("\nKolom:")
    print(df.columns.tolist())

    print("\nJumlah baris:", len(df))

    print("\nIsi MANIFEST:")
    print(df.to_string(index=False))

    print("\nTipe data:")
    print(df.dtypes)

    print("\nFile:", FILE)
