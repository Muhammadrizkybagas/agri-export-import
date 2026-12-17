
import pandas as pd
from pathlib import Path

# ==========================================
# 1. KONFIGURASI
# ==========================================

INPUT_FILE = Path(
    "data/raw/referensi/world_bank_pink_sheet_monthly.xlsx"
)

OUTPUT_FILE = Path(
    "data/referensi/harga_dunia.csv"
)

# Indeks kolom berdasarkan hasil pemeriksaan Excel
KOMODITAS = {
    11: {
        "commodity_name": "Cocoa",
        "hs4_parent": "1801",
        "series_name": "Cocoa",
        "original_unit": "USD/kg"
    },
    12: {
        "commodity_name": "Coffee",
        "hs4_parent": "0901",
        "series_name": "Coffee, Arabica",
        "original_unit": "USD/kg"
    },
    13: {
        "commodity_name": "Coffee",
        "hs4_parent": "0901",
        "series_name": "Coffee, Robusta",
        "original_unit": "USD/kg"
    },
    14: {
        "commodity_name": "Tea",
        "hs4_parent": "0902",
        "series_name": "Tea, avg 3 auctions",
        "original_unit": "USD/kg"
    },
    22: {
        "commodity_name": "Palm Oil",
        "hs4_parent": "1511",
        "series_name": "Palm oil",
        "original_unit": "USD/mt"
    },
    32: {
        "commodity_name": "Rice",
        "hs4_parent": "1006",
        "series_name": "Rice, Thai 5%",
        "original_unit": "USD/mt"
    },
    55: {
        "commodity_name": "Natural Rubber",
        "hs4_parent": "4001",
        "series_name": "Rubber, TSR20",
        "original_unit": "USD/kg"
    },
    56: {
        "commodity_name": "Natural Rubber",
        "hs4_parent": "4001",
        "series_name": "Rubber, RSS3",
        "original_unit": "USD/kg"
    }
}


# ==========================================
# 2. BACA EXCEL
# ==========================================

print("Membaca file World Bank Pink Sheet...")

df = pd.read_excel(
    INPUT_FILE,
    sheet_name="Monthly Prices",
    header=None,
    skiprows=6
)

print("Jumlah baris data awal:", len(df))


# ==========================================
# 3. EKSTRAK DATA KOMODITAS
# ==========================================

hasil = []

for kolom, info in KOMODITAS.items():

    temp = pd.DataFrame()

    # Kolom 0 berisi periode
    temp["period"] = df.iloc[:, 0]

    # Kolom harga sesuai indeks komoditas
    temp["original_price"] = pd.to_numeric(
        df.iloc[:, kolom],
        errors="coerce"
    )

    temp["commodity_name"] = info["commodity_name"]
    temp["hs4_parent"] = info["hs4_parent"]
    temp["series_name"] = info["series_name"]
    temp["original_unit"] = info["original_unit"]

    # ======================================
    # 4. KONVERSI KE USD/KG
    # ======================================

    if info["original_unit"] == "USD/mt":
        temp["world_price_usd_per_kg"] = (
            temp["original_price"] / 1000
        )
    else:
        temp["world_price_usd_per_kg"] = (
            temp["original_price"]
        )

    hasil.append(temp)


# ==========================================
# 5. GABUNGKAN DATA
# ==========================================

final = pd.concat(hasil, ignore_index=True)

# Bersihkan periode kosong
final = final.dropna(subset=["period"])

# Ubah periode menjadi format YYYY-MM
def format_period(value):
    if pd.isna(value):
        return None

    value = str(value).strip()

    # Format seperti 1960M01
    if "M" in value:
        return value.replace("M", "-")

    # Jika sudah berupa tanggal
    try:
        return pd.to_datetime(value).strftime("%Y-%m")
    except:
        return None


final["period"] = final["period"].apply(format_period)

# Hapus periode yang tidak berhasil dibaca
final = final.dropna(subset=["period"])

# Urutkan data
final = final.sort_values(
    ["commodity_name", "series_name", "period"]
)

# ==========================================
# 6. SIMPAN CSV
# ==========================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

final.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\nEkstraksi selesai!")
print("Jumlah baris:", len(final))
print("Jumlah periode:", final["period"].nunique())
print("Jumlah seri:", final["series_name"].nunique())
print("File tersimpan:", OUTPUT_FILE)

print("\nPreview hasil:")
print(final.head(15).to_string(index=False))

print("\nJumlah data kosong:")
print(final.isnull().sum())
