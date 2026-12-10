
from pathlib import Path
import pandas as pd

FOLDER = Path("data/raw/bps")
OUTPUT = Path("data/referensi/wilayah_komoditas.csv")

# Cari file berdasarkan nama
files = list(FOLDER.glob("*.csv"))

luas_file = next(
    (f for f in files if "luas areal" in f.name.lower()),
    None
)

produksi_file = next(
    (f for f in files if "produksi" in f.name.lower()),
    None
)

if luas_file is None or produksi_file is None:
    raise FileNotFoundError(
        "File luas areal atau produksi BPS tidak ditemukan."
    )


def baca_bps(path, jenis):
    """Membaca CSV BPS yang memiliki beberapa baris judul."""

    raw = pd.read_csv(
        path,
        header=None,
        encoding="utf-8-sig"
    )

    # Cari baris yang berisi nama komoditas
    header_idx = None

    for i in range(len(raw)):
        values = [
            str(value).strip().lower()
            for value in raw.iloc[i].tolist()
            if pd.notna(value)
        ]

        if any("kelapa sawit" in value for value in values):
            header_idx = i
            break

    if header_idx is None:
        raise ValueError(
            f"Header komoditas tidak ditemukan: {path}"
        )

    # Ambil nama komoditas
    commodities = (
        raw.iloc[header_idx, 1:]
        .astype(str)
        .str.strip()
        .tolist()
    )

    # Data dimulai setelah baris tahun 2024
    data = raw.iloc[header_idx + 2:].copy()

    data = data.iloc[:, :len(commodities) + 1]
    data.columns = ["province_name"] + commodities

    # Hilangkan baris tanpa nama provinsi
    data = data.dropna(subset=["province_name"])

    data["province_name"] = (
        data["province_name"].astype(str).str.strip()
    )

    # Hilangkan baris kosong
    data = data[
        data["province_name"].str.strip() != ""]
    
    # Pisahkan agregat nasional dari daftar provinsi
    data = data[
        data["province_name"].str.upper() != "INDONESIA"]

    # Ubah format lebar menjadi format panjang
    long_data = data.melt(
        id_vars="province_name",
        var_name="commodity_name",
        value_name=jenis
    )

    # Konversi nilai menjadi numerik
    long_data[jenis] = pd.to_numeric(
        long_data[jenis].astype(str).str.replace(
            ",", "", regex=False
        ),
        errors="coerce"
    )

    return long_data


print("Membaca data luas areal...")
luas = baca_bps(luas_file, "area_thousand_ha")

print("Membaca data produksi...")
produksi = baca_bps(produksi_file, "production_thousand_ton")

# Gabungkan berdasarkan provinsi dan komoditas
df = luas.merge(
    produksi,
    on=["province_name", "commodity_name"],
    how="outer",
    validate="one_to_one"
)


def tentukan_status(row):
    area = row["area_thousand_ha"]
    production = row["production_thousand_ton"]

    if pd.notna(area) and pd.notna(production):
        if area > 0 and production > 0:
            return "aktif"
        elif area > 0 or production > 0:
            return "perlu_verifikasi"
        else:
            return "nol_pada_kedua_indikator"

    return "data_tidak_lengkap"


df["region_status"] = df.apply(tentukan_status, axis=1)

df["reference_year"] = 2024
df["source_name"] = "BPS - Statistik Perkebunan 2024"

# Simpan hasil
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

df = df.sort_values(
    ["commodity_name", "province_name"]
)

df.to_csv(OUTPUT, index=False)

# Tampilkan hasil audit
print("\n" + "=" * 60)
print("HASIL PENGOLAHAN BPS")
print("=" * 60)

print("File luas:", luas_file.name)
print("File produksi:", produksi_file.name)
print("Jumlah baris:", len(df))
print("Jumlah provinsi:", df["province_name"].nunique())
print("Jumlah komoditas:", df["commodity_name"].nunique())

print("\nStatus wilayah:")
print(df["region_status"].value_counts().to_string())

print("\nJumlah wilayah aktif per komoditas:")
print(
    df[df["region_status"] == "aktif"]
    .groupby("commodity_name")["province_name"]
    .nunique()
    .to_string()
)

print("\nContoh hasil:")
print(df.head(15).to_string(index=False))

print("\nFile berhasil disimpan:", OUTPUT)
