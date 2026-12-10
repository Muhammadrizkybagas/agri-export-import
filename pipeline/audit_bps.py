
from pathlib import Path
import pandas as pd

folder = Path("data/raw/bps")

files = list(folder.glob("*.csv"))

if not files:
    print("Tidak ditemukan file CSV di", folder)
    raise SystemExit

print("=" * 65)
print("AUDIT DATA BPS")
print("=" * 65)

for file in files:
    print(f"\nFILE: {file.name}")

    # Coba beberapa encoding dan delimiter umum CSV BPS
    df = None

    for encoding in ["utf-8-sig", "utf-8", "latin1"]:
        for separator in [",", ";"]:
            try:
                temp = pd.read_csv(
                    file,
                    encoding=encoding,
                    sep=separator
                )

                if len(temp.columns) > 1:
                    df = temp
                    break
            except Exception:
                pass

        if df is not None:
            break

    if df is None:
        print("Gagal membaca file.")
        continue

    print("Jumlah baris :", len(df))
    print("Jumlah kolom :", len(df.columns))

    print("\nNama kolom:")
    print(df.columns.tolist())

    print("\n5 baris pertama:")
    print(df.head().to_string(index=False))

    print("\nInformasi tipe data:")
    print(df.dtypes.to_string())

    print("\nJumlah missing value:")
    print(df.isna().sum().to_string())

    print("\n" + "-" * 65)
