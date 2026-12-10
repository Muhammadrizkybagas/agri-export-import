# KONTRAK DATA BRONZE KE SILVER
## Proyek Rekomendasi Ekspor Impor Hasil Tani

**Developer:** Developer 1 – Data Platform Engineer  
**Status:** Draft kontrak data  
**Periode data utama:** 2024

---

## 1. Tujuan

Dokumen ini menetapkan aturan transformasi data dari layer Bronze ke layer Silver agar data memiliki struktur yang konsisten, kualitas yang terukur, dan dapat digunakan oleh proses analisis serta pengembangan sistem rekomendasi ekspor-impor hasil tani.

Kontrak ini menjadi acuan bagi seluruh anggota tim yang melakukan proses pembersihan, validasi, standardisasi, dan integrasi data.

## 2. Ruang Lingkup Dataset

| Dataset | Sumber | Jumlah baris Bronze |
|---|---|---:|
| Transaksi petani | Data sintetis | 9.900 bersih |
| Harga petani harian | Hasil pemodelan harga | 320.616 |
| Comtrade ekspor | UN Comtrade | 296 |
| Comtrade impor | UN Comtrade | 243 |

Data kotor sebanyak 100 transaksi disimpan terpisah pada `data/label/kotor` dan tidak menjadi bagian dari dataset transaksi bersih.

Data referensi seperti wilayah komoditas, FAOSTAT, harga dunia, kurs, dan kalender panen digunakan sebagai sumber pendukung proses transformasi.

## 3. Kontrak Dataset Transaksi Petani

**Lokasi Bronze:** `data/bronze/transaksi_petani`

**Jumlah baris:** 9.900

**Primary key:** `transaction_id`

| Kolom | Tipe data | Aturan |
|---|---|---|
| transaction_id | STRING | Wajib terisi dan unik |
| farmer_id | STRING | Wajib terisi |
| transaction_date | DATE | Wajib terisi, periode 2024 |
| province_name | STRING | Mengikuti nama provinsi standar |
| commodity_lite | STRING | Mengikuti nama komoditas standar |
| hs6_code | STRING | Dipertahankan sebagai kode HS |
| hs_description | STRING | Deskripsi kode HS |
| grade | STRING | Hanya A, B, atau C |
| quantity_kg | DOUBLE | Harus lebih dari 0 |
| world_price_usd_per_kg | DOUBLE | Boleh NULL jika referensi tidak tersedia |
| usd_idr | DOUBLE | Harus lebih dari 0 jika tersedia |
| marketing_spread | DOUBLE | Rentang 0 sampai 1 |
| grade_multiplier | DOUBLE | Harus lebih dari 0 |
| farmer_price_idr_per_kg | DOUBLE | Tidak boleh negatif |
| total_value_idr | DOUBLE | Tidak boleh negatif |
| price_source | STRING | Sumber harga |
| area_thousand_ha | DOUBLE | Boleh NULL |
| production_thousand_ton | DOUBLE | Boleh NULL |

### Aturan transformasi

1. Memastikan `transaction_id` tidak kosong dan tidak duplikat.
2. Menstandarkan nama provinsi dan komoditas berdasarkan referensi.
3. Memastikan tanggal transaksi berada pada periode 2024.
4. Memastikan grade hanya terdiri dari A, B, dan C.
5. Memastikan kuantitas tidak negatif atau nol.
6. Mempertahankan nilai NULL pada referensi harga yang tidak tersedia.
7. Memeriksa konsistensi perhitungan nilai transaksi:

   `total_value_idr = quantity_kg × farmer_price_idr_per_kg`

8. Memastikan nilai harga dan kurs tidak negatif.

## 4. Kontrak Dataset Harga Petani Harian

**Lokasi Bronze:** `data/bronze/harga_petani_harian`

**Jumlah baris:** 320.616

**Kandidat business key:** `date + region_name + commodity_name + grade`

| Kolom | Tipe data | Aturan |
|---|---|---|
| date | DATE | Wajib terisi |
| region_name | STRING | Nama wilayah standar |
| region_level | STRING | Saat ini bernilai province |
| commodity_name | STRING | Nama komoditas standar |
| grade | STRING | A, B, atau C |
| area_thousand_ha | DOUBLE | Boleh NULL |
| production_thousand_ton | DOUBLE | Boleh NULL |
| region_status | STRING | Status referensi wilayah |
| world_price_usd_per_kg | DOUBLE | Boleh NULL |
| usd_idr | DOUBLE | Harus positif jika tersedia |
| marketing_spread | DOUBLE | Rentang 0 sampai 1 |
| grade_multiplier | DOUBLE | Harus positif |
| farmer_price_idr_per_kg | DOUBLE | Boleh NULL jika referensi harga tidak tersedia |
| price_source | STRING | Sumber harga |
| price_method | STRING | Metode pembentukan harga |
| price_frequency | STRING | Frekuensi sumber harga |
| reference_year | INT32 | Tahun referensi |
| source_name | STRING | Nama sumber data |

### Aturan transformasi

1. Memastikan kombinasi business key tidak duplikat.
2. Memastikan tanggal berada dalam rentang 1 Januari sampai 31 Desember 2024.
3. Memastikan grade hanya A, B, atau C.
4. Memastikan `region_level` sesuai tingkat wilayah yang tersedia.
5. Mempertahankan harga NULL apabila referensi harga dunia tidak tersedia.
6. Memastikan kurs positif dan tidak kosong.
7. Memastikan harga tidak bernilai negatif.
8. Mempertahankan informasi metode dan sumber pembentukan harga.

### Catatan interpretasi

Harga petani harian merupakan harga indikatif hasil pemodelan dari harga dunia, kurs USD-IDR, asumsi spread pemasaran, dan pengali grade. Harga dunia bulanan diperluas ke tanggal harian. Data ini bukan hasil survei harga aktual petani.

Data wilayah yang tersedia saat ini berada pada tingkat provinsi, belum kabupaten.

## 5. Kontrak Dataset UN Comtrade

**Lokasi Bronze:**
- `data/raw/comtrade/comtrade_2024_X.parquet`
- `data/raw/comtrade/comtrade_2024_M.parquet`

| Dataset | Jumlah baris |
|---|---:|
| Ekspor (X) | 296 |
| Impor (M) | 243 |

### Skema kolom sumber

Kedua dataset memiliki struktur kolom yang sama.

| Kolom | Tipe data |
|---|---|
| typeCode | STRING |
| freqCode | STRING |
| refPeriodId | INT64 |
| refYear | INT64 |
| refMonth | INT64 |
| period | STRING |
| reporterCode | INT64 |
| reporterISO | STRING |
| reporterDesc | STRING |
| flowCode | STRING |
| flowDesc | STRING |
| partnerCode | INT64 |
| partnerISO | STRING |
| partnerDesc | STRING |
| partner2Code | INT64 |
| partner2ISO | STRING |
| partner2Desc | STRING |
| classificationCode | STRING |
| classificationSearchCode | STRING |
| isOriginalClassification | BOOLEAN |
| cmdCode | STRING |
| cmdDesc | STRING |
| aggrLevel | INT64 |
| isLeaf | BOOLEAN |
| customsCode | STRING |
| customsDesc | STRING |
| mosCode | STRING |
| motCode | INT64 |
| motDesc | STRING |
| qtyUnitCode | INT64 |
| qtyUnitAbbr | STRING |
| qty | DOUBLE |
| isQtyEstimated | BOOLEAN |
| altQtyUnitCode | INT64 |
| altQtyUnitAbbr | STRING |
| altQty | DOUBLE |
| isAltQtyEstimated | BOOLEAN |
| netWgt | DOUBLE |
| isNetWgtEstimated | BOOLEAN |
| grossWgt | DOUBLE |
| isGrossWgtEstimated | BOOLEAN |
| cifvalue | DOUBLE atau NULL |
| fobvalue | DOUBLE atau NULL |
| primaryValue | DOUBLE |
| legacyEstimationFlag | INT64 |
| isReported | BOOLEAN |
| isAggregate | BOOLEAN |

### Aturan transformasi

1. Mempertahankan seluruh kolom sumber UN Comtrade pada proses awal Silver.
2. Memastikan `refYear` sesuai periode pengambilan data, yaitu 2024.
3. Memastikan `flowCode` sesuai jenis perdagangan:
   - X untuk ekspor.
   - M untuk impor.
4. Mempertahankan kode komoditas HS dalam format STRING agar digit awal tidak hilang.
5. Memeriksa nilai `primaryValue`, `qty`, `netWgt`, dan `grossWgt`.
6. Tidak mengubah nilai NULL menjadi nol.
7. Mempertahankan indikator estimasi seperti `isQtyEstimated` dan `isNetWgtEstimated`.
8. Memeriksa duplikasi berdasarkan kombinasi atribut perdagangan yang relevan sebelum menetapkan business key final.

### Penanganan nilai NULL

Pada data ekspor, `cifvalue` memiliki tipe NULL karena seluruh nilainya kosong. Pada data impor, `fobvalue` memiliki tipe NULL karena seluruh nilainya kosong.

Kondisi tersebut tidak boleh diartikan sebagai nilai transaksi nol. Kolom tetap dipertahankan sebagai bagian dari struktur sumber dan dapat diberi tipe nullable yang sesuai pada Silver.

## 6. Aturan Standardisasi Umum

### 6.1 Standardisasi wilayah

- Menggunakan referensi `wilayah_komoditas_10_komoditas.csv`.
- Menyamakan variasi penulisan nama provinsi.
- Tidak mengasumsikan wilayah yang tidak tersedia sebagai wilayah dengan produksi nol.
- Mempertahankan tingkat wilayah sesuai sumber aslinya.

### 6.2 Standardisasi komoditas

- Menggunakan nama komoditas standar dari referensi proyek.
- Mempertahankan kode HS sebagai STRING.
- Tidak melakukan pemetaan komoditas yang tidak memiliki dasar referensi.

### 6.3 Standardisasi tanggal

- Menggunakan tipe DATE untuk kolom tanggal.
- Memastikan format tanggal konsisten.
- Mempertahankan periode sumber data untuk kebutuhan lineage.

### 6.4 Standardisasi nilai numerik

- Memastikan nilai kuantitas, harga, kurs, dan nilai transaksi menggunakan tipe numerik.
- Tidak mengganti nilai NULL dengan nol tanpa dasar bisnis.
- Memastikan nilai yang secara bisnis harus positif tidak bernilai negatif atau nol.

## 7. Penanganan Data Kotor dan NULL

Data yang tidak memenuhi aturan kualitas tidak boleh langsung dihapus.

| Kondisi | Penanganan |
|---|---|
| Primary key kosong | Ditolak atau dikarantina |
| Primary key duplikat | Ditinjau dan dikarantina |
| Kuantitas negatif | Ditolak atau dikarantina |
| Tanggal tidak valid | Ditolak atau dikarantina |
| Grade di luar A/B/C | Ditinjau dan dikarantina |
| Harga tidak tersedia | Dipertahankan sebagai NULL |
| Kurs tidak tersedia | Dikarantina jika dibutuhkan untuk perhitungan harga |
| Referensi wilayah tidak ditemukan | Ditandai untuk validasi |
| Nilai estimasi sumber | Dipertahankan bersama indikator estimasinya |

Data kotor sintetis sebanyak 100 baris memiliki alasan `quantity_kg_negative`. Data tersebut dipisahkan dari 9.900 transaksi bersih dan disimpan pada `data/label/kotor`.

## 8. Kriteria Kelulusan Data Silver

Dataset dapat dinyatakan lolos ke layer Silver apabila memenuhi ketentuan berikut:

1. Struktur kolom sesuai kontrak.
2. Tipe data sudah sesuai.
3. Primary key atau business key telah diperiksa.
4. Tidak terdapat duplikasi yang belum ditangani.
5. Nilai wajib tidak kosong.
6. Nilai numerik memenuhi aturan bisnis.
7. Nama wilayah dan komoditas telah distandardisasi.
8. Data NULL telah ditangani sesuai aturan.
9. Data yang ditolak atau dikarantina memiliki alasan yang jelas.
10. Asal data dan proses transformasi dapat ditelusuri.

## 9. Metadata dan Data Lineage

Setiap dataset Silver perlu memiliki informasi pendukung:

- Nama dataset.
- Sumber data.
- Lokasi data Bronze.
- Waktu proses transformasi.
- Jumlah baris input.
- Jumlah baris output.
- Jumlah baris yang ditolak.
- Jumlah duplikasi.
- Jumlah nilai NULL pada kolom penting.
- Status validasi.
- Versi proses transformasi.

Informasi tersebut digunakan untuk audit dan penelusuran perubahan data.

## 10. Batasan dan Catatan Implementasi

1. Data transaksi petani merupakan data sintetis untuk simulasi.
2. Harga petani harian merupakan estimasi, bukan harga aktual hasil survei.
3. Referensi harga dunia tersedia untuk enam dari sepuluh komoditas.
4. Referensi wilayah saat ini berada pada tingkat provinsi.
5. Kalender panen yang telah diverifikasi saat ini hanya tersedia untuk komoditas beras.
6. Data Comtrade yang tersedia pada tahap ini mencakup tahun 2024.
7. Kontrak ini dapat diperbarui apabila terdapat perubahan skema, sumber data, atau kebutuhan bisnis.

---

**Dokumen ini menjadi acuan awal transformasi Bronze ke Silver dan perlu disesuaikan apabila terdapat perubahan skema atau hasil validasi pada tahap implementasi.**