
from pathlib import Path
import zipfile
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent

ZIP_FILE = (
    ROOT / "data" / "raw" / "faostat"
    / "Production_Crops_Livestock_E_All_Data_(Normalized).zip"
)

CSV_NAME = "Production_Crops_Livestock_E_All_Data_(Normalized).csv"

OUTPUT_DIR = ROOT / "data" / "raw" / "faostat"
OUTPUT_FILE = OUTPUT_DIR / "faostat_indonesia_2024.csv"

CHUNK_SIZE = 200_000

print("=" * 70)
print("PENGOLAHAN DATA FAOSTAT - INDONESIA 2024")
print("=" * 70)

if not ZIP_FILE.exists():
    raise FileNotFoundError(f"ZIP tidak ditemukan: {ZIP_FILE}")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Kolom sesuai struktur asli FAOSTAT
required_columns = [
    "Area Code",
    "Area Code (M49)",
    "Area",
    "Item Code",
    "Item Code (CPC)",
    "Item",
    "Element Code",
    "Element",
    "Year Code",
    "Year",
    "Unit",
    "Value",
    "Flag",
    "Note"
]

total_rows = 0
jumlah_chunk = 0
pertama = True

with zipfile.ZipFile(ZIP_FILE, "r") as arsip:

    if CSV_NAME not in arsip.namelist():
        raise FileNotFoundError(
            f"CSV utama tidak ditemukan: {CSV_NAME}"
        )

    # Periksa header
    with arsip.open(CSV_NAME) as file_csv:
        header = pd.read_csv(file_csv, nrows=0)
        available_columns = header.columns.tolist()

    print("\nKolom dataset:")
    print(available_columns)

    missing_columns = [
        col for col in required_columns
        if col not in available_columns
    ]

    if missing_columns:
        raise ValueError(
            f"Kolom tidak ditemukan: {missing_columns}"
        )

    # Proses data per chunk
    with arsip.open(CSV_NAME) as file_csv:

        reader = pd.read_csv(
            file_csv,
            usecols=required_columns,
            chunksize=CHUNK_SIZE,
            low_memory=False
        )

        for chunk in reader:
            jumlah_chunk += 1

            chunk["Year"] = pd.to_numeric(
                chunk["Year"],
                errors="coerce"
            )

            filtered = chunk[
                (chunk["Area"].astype(str).str.strip() == "Indonesia")
                & (chunk["Year"] == 2024)
            ].copy()

            if not filtered.empty:

                filtered.to_csv(
                    OUTPUT_FILE,
                    index=False,
                    mode="w" if pertama else "a",
                    header=pertama,
                    encoding="utf-8-sig" if pertama else "utf-8"
                )

                total_rows += len(filtered)
                pertama = False

            print(
                f"Chunk {jumlah_chunk} selesai | "
                f"Baris terkumpul: {total_rows:,}"
            )

if total_rows == 0:
    print("\n[PERINGATAN] Data Indonesia tahun 2024 tidak ditemukan.")

else:
    df = pd.read_csv(OUTPUT_FILE)

    print("\n" + "=" * 70)
    print("AUDIT HASIL FAOSTAT")
    print("=" * 70)

    print(f"Total baris      : {len(df):,}")
    print(f"Jumlah komoditas : {df['Item'].nunique():,}")
    print(f"Jumlah elemen    : {df['Element'].nunique():,}")
    print(f"Tahun            : {sorted(df['Year'].dropna().unique())}")

    print("\nDAFTAR ELEMEN:")
    print(df["Element"].value_counts().to_string())

    print("\nDAFTAR KOMODITAS:")
    for item in sorted(df["Item"].dropna().unique()):
        print(f"- {item}")

    print(f"\nFile output: {OUTPUT_FILE}")

print("\n" + "=" * 70)
print("PENGOLAHAN SELESAI")
print("=" * 70)
