
import pandas as pd
from pathlib import Path

folder = Path("data/referensi")

files = {
    "Referensi lama 210 baris": "wilayah_komoditas_lengkap.csv",
    "Tambahan Pepper dan Cloves": "wilayah_komoditas_perkebunan_tambahan.csv",
    "Gabungan 9 komoditas": "wilayah_komoditas_9_komoditas.csv",
}

data = {}

for nama, filename in files.items():
    df = pd.read_csv(folder / filename)

    provinces = set(
        df["province_name"]
        .dropna()
        .astype(str)
        .str.strip()
        .str.upper()
    )

    data[nama] = provinces

    print("\n" + "=" * 60)
    print(nama)
    print("=" * 60)
    print("Jumlah nama provinsi:", len(provinces))

    for province in sorted(provinces):
        print("-", province)

# Bandingkan referensi lama dengan data tambahan
lama = data["Referensi lama 210 baris"]
tambahan = data["Tambahan Pepper dan Cloves"]

print("\n" + "=" * 60)
print("NAMA YANG HANYA ADA DI REFERENSI LAMA")
print("=" * 60)

for p in sorted(lama - tambahan):
    print("-", p)

print("\n" + "=" * 60)
print("NAMA YANG HANYA ADA DI DATA TAMBAHAN")
print("=" * 60)

for p in sorted(tambahan - lama):
    print("-", p)

