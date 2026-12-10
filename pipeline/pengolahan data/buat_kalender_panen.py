
import pandas as pd
from pathlib import Path

# Lokasi output
output_path = Path("data/referensi/kalender_panen.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)

# Kode HS6 kelompok beras
rice_hs6 = [
    "100610",  # Padi/gabah
    "100620",  # Beras pecah kulit
    "100630",  # Beras setengah/sepenuhnya digiling
    "100640",  # Beras pecah
]

# Kalender padi Indonesia berdasarkan FAO GIEWS
seasons = [
    {
        "season_name": "Padi Musim 1",
        "planting_month_start": 10,
        "planting_month_end": 12,
        "harvest_month_start": 3,
        "harvest_month_end": 4,
    },
    {
        "season_name": "Padi Musim 2",
        "planting_month_start": 4,
        "planting_month_end": 5,
        "harvest_month_start": 7,
        "harvest_month_end": 8,
    },
    {
        "season_name": "Padi Musim 3",
        "planting_month_start": 8,
        "planting_month_end": 9,
        "harvest_month_start": 11,
        "harvest_month_end": 12,
    },
]

rows = []

for hs6 in rice_hs6:
    for season in seasons:
        rows.append({
            "commodity_name": "Rice",
            "hs6": hs6,
            "region_name": "Indonesia (nasional)",
            **season,
            "source_name": "FAO GIEWS - Indonesia Crop Calendar",
            "source_url": (
                "https://www.fao.org/giews/countrybrief/"
                "country/IDN/pdf/IDN.pdf"
            ),
            "calendar_status": "verified_national",
        })

df = pd.DataFrame(rows)

df.to_csv(output_path, index=False)

print("Kalender panen berhasil dibuat!")
print("Lokasi:", output_path)
print("Jumlah baris:", len(df))
print(df.to_string(index=False))
