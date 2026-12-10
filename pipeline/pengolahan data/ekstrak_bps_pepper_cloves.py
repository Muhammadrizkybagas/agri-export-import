
import pdfplumber
from pathlib import Path

PDF_FILE = Path(
    "data/raw/bps/statistik_perkebunan_2024.pdf.pdf"
)

OUTPUT_DIR = Path("data/raw/bps/hasil_ekstraksi")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Nomor halaman PDF dimulai dari 1
TARGET_PAGES = {
    "pepper_2024": 379,
    "cloves_2024": 269,
}

if not PDF_FILE.exists():
    raise FileNotFoundError(f"PDF tidak ditemukan: {PDF_FILE}")

with pdfplumber.open(PDF_FILE) as pdf:

    for nama, nomor_halaman in TARGET_PAGES.items():

        halaman = pdf.pages[nomor_halaman - 1]
        teks = halaman.extract_text()

        if not teks:
            print(f"[PERINGATAN] Tidak ada teks: {nama}")
            continue

        output_file = OUTPUT_DIR / f"{nama}.txt"
        output_file.write_text(teks, encoding="utf-8")

        print("\n" + "=" * 65)
        print(nama.upper())
        print("=" * 65)

        print(teks)

        print("\nFile tersimpan:", output_file)
