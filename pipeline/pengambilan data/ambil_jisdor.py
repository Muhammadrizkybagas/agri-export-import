
import pandas as pd
from pathlib import Path

# ==========================================
# 1. KONFIGURASI
# ==========================================

INPUT_FILE = Path(
    "data/raw/referensi/jisdor_historis.xlsx"
)

OUTPUT_FILE = Path(
    "data/referensi/kurs_usd_idr.csv"
)

SHEET_NAME = "Informasi Kurs Jisdor"


# ==========================================
# 2. BACA FILE EXCEL
# ==========================================

print("Membaca data JISDOR Bank Indonesia...")

df = pd.read_excel(
    INPUT_FILE,
    sheet_name=SHEET_NAME,
    header=4
)

print("\nKolom yang ditemukan:")
print(df.columns.tolist())


# ==========================================
# 3. AMBIL KOLOM YANG DIPERLUKAN
# ==========================================

df = df[["Tanggal", "Kurs"]].copy()

df = df.rename(columns={
    "Tanggal": "date",
    "Kurs": "usd_idr"
})


# ==========================================
# 4. BERSIHKAN FORMAT TANGGAL
# ==========================================


df["date"] = pd.to_datetime(
    df["date"],
    errors="coerce",
    format="mixed"
).dt.strftime("%Y-%m-%d")



# ==========================================
# 5. BERSIHKAN FORMAT ANGKA KURS
# ==========================================

def konversi_kurs(value):

    if pd.isna(value):
        return None

    # Jika Excel sudah membaca sebagai angka
    if isinstance(value, (int, float)):
        return float(value)

    # Format Indonesia: 9.760,00 menjadi 9760.00
    value = str(value).strip()
    value = value.replace(".", "")
    value = value.replace(",", ".")

    try:
        return float(value)
    except ValueError:
        return None


df["usd_idr"] = df["usd_idr"].apply(konversi_kurs)


# ==========================================
# 6. TAMBAHKAN INFORMASI SUMBER
# ==========================================

df["currency"] = "USD"
df["source_name"] = "Bank Indonesia JISDOR"


# ==========================================
# 7. VALIDASI DATA
# ==========================================

df = df.dropna(subset=["date"])

df = df.sort_values("date")

# Hapus duplikasi tanggal jika ada.
# Simpan satu nilai per tanggal.
df = df.drop_duplicates(
    subset=["date"],
    keep="last"
)

# Susun kolom
df = df[
    ["date", "usd_idr", "currency", "source_name"]
]


# ==========================================
# 8. SIMPAN CSV
# ==========================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(
    OUTPUT_FILE,
    index=False
)


# ==========================================
# 9. TAMPILKAN HASIL
# ==========================================

print("\n" + "=" * 60)
print("EKSTRAKSI JISDOR SELESAI")
print("=" * 60)

print("Jumlah baris:", len(df))
print("Tanggal awal:", df["date"].min())
print("Tanggal akhir:", df["date"].max())

print("\nJumlah nilai kurs kosong:")
print(df["usd_idr"].isna().sum())

print("\nPreview data:")
print(df.head(10).to_string(index=False))

print("\nData terakhir:")
print(df.tail(5).to_string(index=False))

print("\nFile tersimpan:", OUTPUT_FILE)
