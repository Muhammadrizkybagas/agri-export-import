from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

FILE_WILAYAH = (
    ROOT / "data" / "referensi" /
    "wilayah_komoditas_10_komoditas.csv"
)

FILE_KOMODITAS = (
    ROOT / "data" / "referensi" /
    "komoditas_lite.csv"
)

# Baca referensi
df_wilayah = pd.read_csv(FILE_WILAYAH)
df_komoditas = pd.read_csv(FILE_KOMODITAS, dtype={"hs6_code": str})

print("=" * 80)
print("DAFTAR LENGKAP KODE HS6")
print("=" * 80)

print(
    df_komoditas[
        ["commodity_name", "hs4_parent", "hs6_code", "description"]
    ].to_string(index=False)
)

print("\n" + "=" * 80)
print("PEMETAAN KOMODITAS WILAYAH BPS")
print("=" * 80)

mapping = (
    df_wilayah[["commodity_lite", "commodity_bps"]]
    .drop_duplicates()
    .sort_values("commodity_lite")
)

print(mapping.to_string(index=False))

print("\n" + "=" * 80)
print("JUMLAH WILAYAH PER KOMODITAS")
print("=" * 80)

print(
    df_wilayah.groupby("commodity_lite")["province_name"]
    .nunique()
    .sort_values(ascending=False)
    .to_string()
)