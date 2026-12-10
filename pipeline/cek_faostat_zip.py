
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent

ZIP_FILE = (
    ROOT
    / "data"
    / "raw"
    / "faostat"
    / "Production_Crops_Livestock_E_All_Data_(Normalized).zip"
)

print("=" * 70)
print("PEMERIKSAAN FILE FAOSTAT")
print("=" * 70)

# 1. Periksa keberadaan file
if not ZIP_FILE.exists():
    raise FileNotFoundError(
        f"File FAOSTAT tidak ditemukan:\n{ZIP_FILE}"
    )

print(f"\nFile ditemukan: {ZIP_FILE}")
print(f"Ukuran ZIP: {ZIP_FILE.stat().st_size / (1024 * 1024):.2f} MB")

# 2. Baca isi ZIP
with zipfile.ZipFile(ZIP_FILE, "r") as arsip:

    daftar_file = arsip.infolist()

    print(f"\nJumlah file dalam ZIP: {len(daftar_file)}")
    print("\nDAFTAR FILE:")

    for file in daftar_file:
        print(
            f"- {file.filename} "
            f"({file.file_size / (1024 * 1024):.2f} MB)"
        )

    # 3. Periksa integritas ZIP
    print("\nPEMERIKSAAN INTEGRITAS")

    hasil = arsip.testzip()

    if hasil is None:
        print("[LULUS] File ZIP tidak menunjukkan kerusakan.")
    else:
        print(f"[GAGAL] File bermasalah: {hasil}")

print("\n" + "=" * 70)
print("PEMERIKSAAN SELESAI")
print("=" * 70)
