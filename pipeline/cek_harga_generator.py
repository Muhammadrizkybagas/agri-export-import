from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

FILE_HARGA = ROOT / "data" / "referensi" / "harga_dunia.csv"
FILE_KURS = ROOT / "data" / "raw" / "kurs" / "kurs_usd_idr.csv"

# ============================================================
# 1. PEMERIKSAAN HARGA DUNIA
# ============================================================

print("=" * 80)
print("REFERENSI HARGA DUNIA")
print("=" * 80)

harga = pd.read_csv(FILE_HARGA)

print("\nKolom:")
print(harga.columns.tolist())

print("\nDaftar komoditas dan seri harga:")
print(
    harga[
        ["commodity_name", "series_name", "original_unit"]
    ]
    .drop_duplicates()
    .sort_values(["commodity_name", "series_name"])
    .to_string(index=False)
)

print("\nRentang tanggal:")
print("Awal:", harga["period"].min())
print("Akhir:", harga["period"].max())

print("\nContoh data:")
print(harga.head(10).to_string(index=False))

# ============================================================
# 2. PEMERIKSAAN KURS USD/IDR
# ============================================================

print("\n" + "=" * 80)
print("REFERENSI KURS USD/IDR")
print("=" * 80)

kurs = pd.read_csv(FILE_KURS)

print("\nKolom:")
print(kurs.columns.tolist())

print("\nJumlah baris:", len(kurs))
print("\nContoh 5 baris:")
print(kurs.head().to_string(index=False))

print("\nTipe data:")
print(kurs.dtypes.to_string())