
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_DIR / "data/raw/comtrade"

for flow in ["X", "M"]:

    print("\n" + "=" * 50)
    print("FLOW:", flow)
    print("=" * 50)

    for tahun in range(2020, 2027):

        file = DATA_DIR / f"comtrade_{tahun}_{flow}.parquet"

        if not file.exists():
            print(f"{tahun}: File tidak ditemukan")
            continue

        df = pd.read_parquet(file)

        print(f"\nTahun: {tahun}")
        print("Jumlah baris:", len(df))
        print("Negara mitra:", df["partnerISO"].nunique())
        print("Jumlah HS6:", df["cmdCode"].nunique())
        print(
            "Daftar negara:",
            sorted(df["partnerISO"].dropna().unique().tolist())
        )
