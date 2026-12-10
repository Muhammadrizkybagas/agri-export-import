# LAPORAN KARAKTERISTIK DATA (5V)  
## Proyek Rekomendasi Ekspor Impor Hasil Tani — Developer 1

### 1. Pendahuluan

Developer 1 bertanggung jawab dalam proses pengumpulan, pemeriksaan, pengolahan awal, dan penyimpanan data yang akan digunakan dalam proyek Rekomendasi Ekspor Impor Hasil Tani.

Sumber data yang digunakan meliputi UN Comtrade, Badan Pusat Statistik (BPS), World Bank Pink Sheet, FAOSTAT, dan Bank Indonesia. Selain data sekunder, proyek ini juga menggunakan data transaksi petani sintetis untuk kebutuhan simulasi.

Analisis karakteristik data dilakukan menggunakan konsep 5V Big Data, yaitu Volume, Velocity, Variety, Veracity, dan Value.

### 2. Volume

Volume menjelaskan jumlah dan ukuran data yang dikumpulkan serta dihasilkan selama proses pengembangan data platform.

Beberapa dataset yang telah berhasil disiapkan adalah:

| Dataset | Jumlah baris |
|---|---:|
| Transaksi petani bersih | 9.900 |
| Transaksi petani kotor | 100 |
| Harga petani harian | 320.616 |
| Harga dunia dari World Bank Pink Sheet | 6.424 |
| Kurs USD-IDR historis | 3.277 |
| Data FAOSTAT Indonesia 2024 | 327 |
| Referensi FAOSTAT 10 komoditas | 30 |
| Referensi wilayah 10 komoditas | 292 |
| Kalender panen | 12 |
| Comtrade ekspor 2024 | 296 |
| Comtrade impor 2024 | 243 |

Dataset harga petani harian memiliki 320.616 baris yang mencakup 38 provinsi, 10 komoditas, 3 grade, dan 366 tanggal pada tahun 2024.

Data transaksi petani dibuat sebanyak 10.000 baris. Sebanyak 9.900 baris merupakan transaksi bersih, sedangkan 100 baris dipisahkan sebagai data kotor. Dengan demikian, proporsi data kotor sebesar 1%

Ukuran Penyimpanan Data

Berdasarkan pemeriksaan folder proyek, ukuran penyimpanan data yang telah disiapkan adalah sebagai berikut:

| Lokasi Data | Jumlah File | Ukuran |
|---|---:|---:|
| Data Raw | 17 | 50,47 MB |
| Data Referensi | 25 | 0,51 MB |
| Bronze Transaksi Petani | 4 | 0,23 MB |
| Bronze Harga Petani Harian | 10 | 0,40 MB |
| Label Data Kotor | 4 | 0,01 MB |
| **Total** | **60** | **51,62 MB** |

Ukuran terbesar terdapat pada folder data/raw, yaitu 50,47 MB. Hal ini terutama dipengaruhi oleh penyimpanan sumber data FAOSTAT dan berbagai file referensi asli. Hasil pemrosesan Bronze masih relatif kecil karena proyek menggunakan profil data Lite. Total ukuran 51,62 MB merupakan penjumlahan ukuran fisik file pada folder yang diperiksa, termasuk file pendukung dan hasil audit.

Pemeriksaan ukuran dilakukan berdasarkan file fisik yang tersedia di masing-masing folder, bukan berdasarkan estimasi ukuran dataset.


### 3. Velocity

Velocity menjelaskan kecepatan pembaruan dan frekuensi ketersediaan data dari masing-masing sumber.

Karakteristik pembaruan sumber data dalam proyek ini berbeda-beda:

| Sumber data | Frekuensi data |
|---|---|
| UN Comtrade | Data perdagangan berdasarkan periode tahunan yang diambil untuk tahun 2024 |
| BPS | Data statistik tahunan, menggunakan referensi tahun 2024 |
| World Bank Pink Sheet | Bulanan |
| FAOSTAT | Tahunan |
| Bank Indonesia JISDOR | Hari kerja atau hari ketika kurs diterbitkan |
| Transaksi petani sintetis | Dihasilkan satu kali untuk simulasi tahun 2024 |
| Harga petani harian | Dibentuk menjadi data harian dari referensi harga dunia bulanan dan kurs USD-IDR |

Dataset harga petani harian memiliki frekuensi harian pada rentang 1 Januari sampai 31 Desember 2024. Namun, harga dunia yang menjadi salah satu sumber perhitungannya berasal dari data bulanan World Bank Pink Sheet yang diperluas ke tanggal harian.

Kurs USD-IDR menggunakan observasi JISDOR terakhir yang tersedia untuk tanggal terkait. Oleh karena itu, frekuensi dataset hasil olahan tidak selalu sama dengan frekuensi pembaruan sumber aslinya.

Pada tahap ini, data masih disimpan sebagai dataset statis dalam format CSV dan Parquet. Dataset harga petani harian telah dibentuk sebagai sumber data harian yang dapat digunakan dalam pengembangan proses streaming berikutnya. Namun, proses pembentukan dataset tersebut belum menggunakan streaming real-time atau mekanisme pemrosesan data secara kontinu.

### 4. Variety

Variety menjelaskan keberagaman sumber, format, struktur, dan jenis data yang digunakan.

Sumber data yang digunakan berasal dari beberapa instansi dan organisasi, yaitu:

1. UN Comtrade, untuk data ekspor dan impor.
2. Badan Pusat Statistik (BPS), untuk data luas areal, produksi, dan referensi wilayah komoditas.
3. World Bank Pink Sheet, untuk data harga komoditas dunia.
4. FAOSTAT, untuk data produksi, luas panen, dan produktivitas komoditas.
5. Bank Indonesia, untuk data kurs JISDOR USD-IDR.

Format data yang digunakan meliputi:

- CSV, untuk data tabular hasil pengolahan dan referensi.
- Parquet, untuk penyimpanan dataset transaksi dan harga petani.
- XLSX, untuk sumber data spreadsheet.
- PDF, untuk publikasi statistik dan referensi komoditas.
- ZIP, untuk paket data FAOSTAT.
- TXT, untuk hasil ekstraksi teks dari dokumen referensi.

Dataset yang dihasilkan juga memiliki struktur yang berbeda. Contohnya, transaksi petani memiliki informasi identitas transaksi, petani, tanggal, provinsi, komoditas, grade, kuantitas, dan nilai transaksi. Sementara itu, harga petani harian memiliki informasi tanggal, wilayah, komoditas, grade, harga dunia, kurs, asumsi pemasaran, dan estimasi harga petani.

Secara keseluruhan, inventaris data Raw mencakup enam format file, yaitu CSV, Parquet, XLSX, PDF, ZIP, dan TXT. Sementara itu, data pada folder Referensi menggunakan lima format, yaitu CSV, Parquet, XLSX, PDF, dan ZIP. Perbedaan format ini menunjukkan bahwa data berasal dari beragam sumber dan memerlukan proses standardisasi sebelum digunakan pada tahap berikutnya.


### 5. Veracity

Veracity menjelaskan tingkat keakuratan, konsistensi, kelengkapan, dan keandalan data.

Pemeriksaan kualitas dilakukan melalui validasi jumlah baris, nilai kosong, duplikasi, rentang tanggal, konsistensi wilayah, serta pemeriksaan nilai yang tidak sesuai.

Hasil pemeriksaan kualitas data utama adalah sebagai berikut:

| Pemeriksaan | Hasil |
|---|---|
| Total transaksi sintetis | 10.000 baris |
| Transaksi bersih | 9.900 baris |
| Transaksi kotor | 100 baris |
| ID transaksi bersih kosong | 0 |
| ID transaksi bersih duplikat | 0 |
| Kuantitas negatif pada transaksi bersih | 0 |
| Duplikasi kunci harga petani | 0 |
| Kurs kosong pada harga petani | 0 |
| Harga negatif | 0 |
| Jumlah pemeriksaan audit akhir Bronze | 22 |
| Pemeriksaan yang lolos | 22 |

Data kotor sengaja dibuat sebanyak 100 baris atau 1% dari total transaksi sintetis. Seluruh data tersebut memiliki alasan quantity_kg_negative, yaitu nilai kuantitas negatif yang sengaja dimasukkan untuk simulasi pengujian kualitas data. Data ini dipisahkan dari dataset transaksi bersih dan disimpan pada data/label/kotor.

Pada dataset harga petani harian terdapat 131.760 nilai harga kosong. Nilai tersebut berasal dari empat komoditas, yaitu cloves, mango/mangosteen, pepper, dan vanilla, yang belum memiliki referensi harga dunia yang sesuai pada sumber harga yang digunakan. Nilai kosong dipertahankan dan tidak diganti dengan angka nol atau harga buatan.

Terdapat pula beberapa keterbatasan sumber data yang perlu diperhatikan:

- Data wilayah yang tersedia pada referensi gabungan berada pada tingkat provinsi, bukan kabupaten.
- Harga petani harian merupakan estimasi model berdasarkan harga dunia, kurs, asumsi spread pemasaran, dan pengali grade; bukan hasil survei harga aktual petani.
- Harga dunia berasal dari data bulanan yang diperluas menjadi data harian.
- Sebagian data FAOSTAT memiliki flag estimated, imputed, atau berasal dari organisasi eksternal.
- Referensi kalender panen yang tersedia pada tahap ini hanya mencakup komoditas beras dan menggunakan kalender nasional.

Hasil audit akhir Bronze menunjukkan bahwa seluruh 22 pemeriksaan berhasil dilalui tanpa kegagalan. Laporan audit tersimpan pada `data/referensi/audit_akhir_bronze.csv`.

### 6. Value

Value menjelaskan manfaat data yang dikumpulkan dan diolah untuk mendukung tujuan proyek.

Data yang telah disiapkan oleh Developer 1 menjadi fondasi bagi proses analisis dan pengembangan sistem rekomendasi ekspor-impor hasil tani.

Beberapa manfaat data tersebut adalah:

1. Data ekspor dan impor dapat digunakan untuk memahami aktivitas perdagangan komoditas Indonesia.
2. Data produksi dan luas areal dapat digunakan untuk menggambarkan potensi komoditas berdasarkan wilayah.
3. Data harga dunia dan kurs USD-IDR dapat menjadi referensi dalam perhitungan estimasi harga.
4. Data transaksi petani sintetis dapat digunakan untuk simulasi transaksi dan pengujian proses pengolahan data.
5. Data harga petani harian dapat menjadi sumber data untuk analisis lanjutan berdasarkan tanggal, wilayah, komoditas, dan grade.
6. Data yang telah disimpan dalam format Parquet dapat digunakan untuk proses pengolahan menggunakan Apache Spark.

Dengan adanya integrasi berbagai sumber data tersebut, tahap pengembangan berikutnya dapat memanfaatkan dataset yang lebih terstruktur dan telah melalui pemeriksaan kualitas.

### 7. Kesimpulan

Berdasarkan analisis 5V, data pada proyek Rekomendasi Ekspor Impor Hasil Tani memiliki karakteristik volume yang cukup beragam, frekuensi pembaruan yang berbeda sesuai sumber, variasi format dan struktur, serta beberapa keterbatasan kualitas yang telah diidentifikasi dan didokumentasikan.

Developer 1 telah berhasil menyiapkan dataset transaksi petani bersih dan kotor serta dataset harga petani harian. Seluruh 22 pemeriksaan pada audit akhir Bronze dinyatakan lulus.

Dataset tersebut menjadi fondasi data platform untuk mendukung proses pengolahan dan analisis pada tahap pengembangan selanjutnya.

**Catatan dan batasan data:** Data transaksi petani merupakan data sintetis untuk kebutuhan simulasi. Harga petani harian merupakan hasil estimasi berdasarkan harga dunia, nilai tukar, asumsi spread pemasaran, dan pengali grade, bukan harga aktual hasil survei. Referensi harga dunia baru tersedia untuk enam dari sepuluh komoditas. Data wilayah saat ini menggunakan tingkat provinsi, bukan kabupaten. Selain itu, harga dunia yang tersedia secara bulanan dikembangkan menjadi estimasi harian, sehingga tidak dapat dianggap sebagai observasi harga harian aktual.