# Implementasi NeuralProphet untuk prediksi volume bongkar dan muat kargo udara domestik

Aplikasi skripsi untuk dua deret bulanan **bongkar** dan **muat** kargo udara domestik (ton/bulan). Kategori data publik BPS yang dipakai adalah **Soekarno Hatta-Jakarta**. Setiap deret dilatih sebagai model univariat tersendiri untuk memprediksi satu bulan berikutnya. Aplikasi web dikembangkan dengan metode Waterfall untuk menyajikan hasil penelitian; aplikasi ini bukan sistem resmi bandara.

Rancangan penelitian dan pengembangan lengkap: [PLAN_PROYEK.md](PLAN_PROYEK.md).
Angka hasil validasi, uji, rincian prediksi bulanan, dan ex-post Juli 2026: [HASIL_EKSPERIMEN.md](HASIL_EKSPERIMEN.md).
Analisis galat, tolok ukur sederhana, dan kepekaan seed: [DIAGNOSTIK_PENELITIAN.md](DIAGNOSTIK_PENELITIAN.md).
MASE, interpretasi komponen, dan backtest 42 bulan: [PENGAYAAN_PENELITIAN.md](PENGAYAAN_PENELITIAN.md).
Uji Diebold-Mariano: [UJI_SIGNIFIKANSI.md](UJI_SIGNIFIKANSI.md); koreksi Holm dan rata-rata lima seed: [ANALISIS_POST_HOC.md](ANALISIS_POST_HOC.md).
Kurva loss dan sensitivitas epoch: [DIAGNOSTIK_PELATIHAN.md](DIAGNOSTIK_PELATIHAN.md).
Jejak sumber, sidik jari data, dan versi lingkungan: [JEJAK_PENELITIAN.md](JEJAK_PENELITIAN.md).
Rancangan dan keputusan integrasi data langsung: [RENCANA_INTEGRASI_BPS_API.md](RENCANA_INTEGRASI_BPS_API.md).
Matriks dan hasil pengujian fungsional black-box: [PENGUJIAN_BLACK_BOX.md](PENGUJIAN_BLACK_BOX.md); catatan deployment: [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md).

## Data dan rancangan eksperimen

Data penelitian dibekukan pada **Januari 2017–Juni 2026 (114 bulan)**. Berkas BPS di `data/` sudah memuat Juli 2026, tetapi bulan itu tidak masuk eksperimen inti. Tab Data dan Eksperimen memakai [BPS Web API](https://webapi.bps.go.id/documentation/) untuk membaca publikasi terbaru, yang mungkin telah direvisi. Sumber tabel: [BPS](https://www.bps.go.id/id/statistics-table/2/MjM1MSMy/bongkar-muat-barang-angkutan-udara-dalam-negeri-di-5-bandara-utama.html).

| Bagian | Periode | Banyak bulan | Fungsi |
| --- | --- | ---: | --- |
| Train | Jan 2017–Des 2023 | 84 | Latih kandidat `n_lags` |
| Validasi | Jan–Des 2024 | 12 | Pilih `n_lags` dengan MAE terkecil |
| Uji | Jan 2025–Jun 2026 | 18 | Evaluasi akhir MAE, RMSE, MAPE |

Kandidat lookback adalah 3, 6, dan 12 bulan. Setiap model memiliki tren, musiman tahunan, dan autoregresi (`n_forecasts=1`), dengan 100 epoch dan learning rate 0,01 yang sama. Pada validasi dan uji, `yhat1` untuk bulan tertentu memakai data aktual dari bulan-bulan sebelumnya sebagai riwayat. Parameter model tetap dibekukan sepanjang masing-masing periode evaluasi. Setelah lookback dipilih, model dilatih ulang dengan train+validasi sebelum diuji; setelah pengujian, model dilatih pada seluruh 114 bulan untuk prediksi Juli 2026. Nilai uji tidak dipakai untuk memilih lookback.

Prediksi Juli 2026 yang ditampilkan adalah prediksi yang dibuat seolah-olah data berakhir pada Juni 2026. Nilai Juli yang kini tersedia di berkas BPS tidak dimasukkan ke eksperimen inti.

| Deret | Lookback terpilih | MAE uji (ton) | RMSE uji (ton) | MAPE uji | Prediksi Juli 2026 (ton) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Bongkar | 6 bulan | 1.189,47 | 1.457,03 | 13,66% | 9.768,53 |
| Muat | 3 bulan | 1.310,38 | 1.561,21 | 7,36% | 16.909,51 |

Semua angka dihitung dari model nyata dan disimpan dengan presisi penuh di `artifacts/report.json`. Metrik uji berasal dari 18 bulan uji per deret; prediksi Juli dibuat setelah model dilatih ulang pada 114 bulan.

Hanya `n_lags` yang dipilih lewat validasi; parameter lain ditetapkan sebelum eksperimen: `ar_layers=[]` (AR linear tanpa lapisan tersembunyi), `growth="linear"`, `n_changepoints=10`, `yearly_seasonality=True` (orde Fourier bawaan 6), musiman mingguan/harian nonaktif, tanpa kovariat eksternal. Menurut rumus, model muat memiliki 27 parameter dan bongkar 30 (tren 12, musiman 12, AR = jumlah lag). NeuralProphet 0.9.0 menyimpan satu delta kemiringan tambahan untuk segmen pertama, sehingga bobot yang benar-benar dilatih adalah **28 (muat) dan 31 (bongkar)**, keduanya kurang dari sepertiga 96 bulan pelatihan ulang.

## Hasil utama

Dua aturan pembanding dievaluasi pada 18 bulan uji yang sama dan hanya memakai nilai sebelum bulan target:

| Deret | Metode | MAE (ton) | RMSE (ton) | MAPE |
| --- | --- | ---: | ---: | ---: |
| Bongkar | NeuralProphet | 1.189,47 | 1.457,03 | 13,66% |
| Bongkar | Bulan sebelumnya | 1.384,56 | 1.647,73 | 15,24% |
| Bongkar | Bulan sama tahun lalu | 1.101,89 | 1.411,81 | 12,99% |
| Muat | NeuralProphet | 1.310,38 | 1.561,21 | 7,36% |
| Muat | Bulan sebelumnya | 1.230,06 | 1.583,57 | 6,61% |
| Muat | Bulan sama tahun lalu | 2.621,94 | 3.246,14 | 15,39% |

- MAE NeuralProphet lebih tinggi daripada pembanding terbaik, yaitu 87,58 ton pada bongkar dan 80,33 ton pada muat. Namun, uji Diebold-Mariano (loss absolut, koreksi Harvey-Leybourne-Newbold) menunjukkan selisih itu tidak signifikan (p = 0,676 dan 0,777). **NeuralProphet belum terbukti lebih akurat ataupun kurang akurat daripada pembanding sederhana terbaik.**
- Pada muat, NeuralProphet lebih akurat daripada aturan bulan sama tahun lalu (p = 0,010). Setelah koreksi Holm atas 16 uji, selisih ini tidak lagi signifikan (p = 0,126). Yang tetap signifikan setelah koreksi hanya muat terhadap aturan bulan sama tahun lalu pada walk-forward 42 bulan.
- Rata-rata prediksi lima seed menghasilkan MAE 1.085,42 ton (bongkar) dan 1.188,98 ton (muat). Selisihnya dengan pembanding terbaik juga tidak signifikan (p = 0,940 dan 0,882). Seed 42 tetap hasil utama karena ditetapkan sebelum pengujian.
- MAE uji setara sekitar 12% dari rata-rata bulanan bongkar pada periode uji (9.810 ton) dan 7% untuk muat (18.376 ton). Jika dibagi rata pada 546 hari uji, angka ini setara sekitar 39 dan 43 ton per hari. Penelitian tidak memiliki data kapasitas, sehingga dampak operasionalnya tidak dinilai.
- Ex-post Juli 2026: aktual 10.633 ton (bongkar) dan 15.496 ton (muat). Galat NeuralProphet 8,13% dan 9,12%. Pada bongkar, NeuralProphet lebih dekat daripada kedua pembanding; pada muat, aturan bulan sebelumnya lebih dekat (4,14%). Hasil satu bulan ini dilaporkan terpisah dari metrik uji.

Hasil hanya berlaku untuk kategori Soekarno Hatta-Jakarta dan periode uji tersebut, serta belum menunjukkan keberhasilan operasional.

## Skenario evaluasi dan kebutuhan sistem

Hanya S1 yang menentukan konfigurasi. S3–S8 adalah analisis tambahan yang tidak memilih ulang lag, sedangkan S9 menguji masukan bermasalah. Eksperimen luring melibatkan **370 pelatihan model**: 368 untuk S1–S8, ditambah 2 untuk rekonstruksi komponen.

| Kode | Skenario | Data dan pelatihan | Bukti |
| --- | --- | --- | --- |
| S1 | Pemilihan lag 3/6/12 | Latih 84, validasi 12 bulan; 6 pelatihan | `report.json` |
| S2 | Uji resmi kronologis | Latih 96, uji 18 bulan; 2 pelatihan | `report.json` |
| S3 | Pembanding sederhana | 18 bulan uji yang sama; tanpa pelatihan | `diagnostics.json` |
| S4 | Uji Diebold-Mariano | Prediksi S2, S3, S6; 8 perbandingan per deret; tanpa pelatihan | `significance.json`, `posthoc.json` |
| S5 | Pengulangan lima seed | Latih 96, uji 18 bulan; 10 pelatihan | `diagnostics.json` |
| S6 | Walk-forward tersarang | 42 origin × 4 pelatihan × 2 deret = 336 pelatihan | `walk_forward.json` |
| S7 | Sensitivitas epoch dan kurva loss | 5 epoch × 2 deret + 2 kurva loss = 12 pelatihan | `training_diagnostics.json` |
| S8 | Ex-post Juli 2026 | Latih 114 bulan; 1 pelatihan per deret; 1 titik | `report.json`, CSV 2026 |
| S9 | Ketahanan masukan | Fixture; pengujian otomatis | `tests/` |

| ID | Kebutuhan fungsional | Cakupan | Kasus uji |
| --- | --- | --- | --- |
| F01 | Kategori inti, 114 bulan, batas Juni, dua prediksi Juli, status sumber | Inti | BB-01, BB-25, BB-28 |
| F02 | Pilih Bongkar/Muat untuk kandidat lag, metrik, 18 pasangan, grafik uji | Inti | BB-04 |
| F03 | Unduh laporan penelitian JSON | Inti | BB-13 (manual) |
| F04 | Diagnostik, MASE, komponen, backtest, DM, Holm, lima seed dari artefak yang cocok | Tambahan | BB-05, BB-16–BB-19, BB-21, BB-22, BB-26, BB-27 |
| E01 | Lima bandara dari BPS Web API dengan filter target dan tahun | Eksplorasi | BB-02, BB-03, BB-11, BB-29 |
| E02 | Arsip inti tetap tersedia saat API gagal, dengan status sumber | Eksplorasi | BB-06, BB-23, BB-24, BB-28 |
| E03 | Latih hanya lewat tombol dengan bandara, target, riwayat, lag, epoch, musiman | Eksplorasi | BB-07, BB-08, BB-10, BB-12 |
| E04 | Cegah pelatihan ulang masukan identik; sembunyikan hasil konfigurasi lama | Eksplorasi | BB-08, BB-09 |
| E05 | Jejak hasil sesi maksimal 10 dan unduhan JSON eksplorasi | Eksplorasi | BB-13 (manual) |

Kebutuhan nonfungsional:
- API key dibaca dari variabel lingkungan atau Streamlit Secrets.
- Cache API enam jam, satu pekerjaan pelatihan pada satu waktu, dan minimal 60 bulan data eksperimen.
- Ringkasan inti tidak berubah ketika pilihan eksplorasi diganti.
- Tidak ada klaim kapasitas pengguna serentak yang terukur.
Statistik deskriptif 114 bulan dapat diperiksa ulang dengan `python audit_data.py`:

| Deret | Minimum (ton) | Maksimum (ton) | Rata-rata perubahan absolut bulanan (ton) | Rata-rata perubahan absolut bulanan (%) |
| --- | ---: | ---: | ---: | ---: |
| Bongkar | 2.994 | 14.368 | 1.154,91 | 14,99 |
| Muat | 8.980 | 25.539 | 1.682,81 | 10,16 |

Angka tersebut menunjukkan perbedaan rentang dan besarnya perubahan relatif, sehingga dapat dipakai sebagai uraian deskriptif dua deret pada latar belakang. Angka persentase adalah rata-rata nilai absolut perubahan terhadap bulan sebelumnya.

## Menjalankan secara lokal

NeuralProphet 0.9.0 memerlukan **Python 3.9–3.12**; gunakan Python 3.12. Python 3.13 tidak dapat memasang versi tersebut.
Metadata paketnya menulis `Requires-Python <=3.12`, sehingga pip menolak Python 3.12.1 ke atas. Pasang dependensi dengan [uv](https://docs.astral.sh/uv/), seperti lingkungan penelitian dan CI.
Proyek NeuralProphet [menyarankan WSL2 untuk Windows](https://pypi.org/project/neuralprophet/); target deployment Streamlit Community Cloud berbasis Linux.

```powershell
uv venv --python 3.12 .venv
.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
python train.py
streamlit run app.py
```

`requirements.txt` memuat paket utama dan mengunci semua dependensi turunan ke `requirements-lock.txt` lewat baris `-c`. Dengan begitu, Cloud, devcontainer, dan CI memasang versi yang sama dengan lingkungan penelitian. Di Linux x86_64, `torch` dipasang dari wheel CPU resmi PyTorch karena wheel PyPI Linux menarik paket CUDA berukuran gigabyte yang tidak dipakai. Windows tetap memakai `torch==2.14.0` dari PyPI.

Untuk mengaktifkan data langsung, buat `.streamlit/secrets.toml` (sudah diabaikan Git) dengan isi:

```toml
BPS_API_KEY = "key-anda-dari-bps"
```

Nilainya adalah **key saja**, bukan URL endpoint. Pada Streamlit Community Cloud, simpan baris yang sama di **Settings → Secrets**. Jangan memasukkan key ke repositori atau mengirimkannya lewat chat. Tanpa key atau saat API gagal, tab Data menampilkan arsip penelitian yang diberi label, dan pelatihan dengan data terbaru tidak tersedia.

`train.py` dapat membuat ulang `artifacts/report.json` berisi konfigurasi, hasil validasi, prediksi dan metrik uji, serta prediksi satu bulan berikutnya. Artefak hasil saat ini sudah tersedia. Aplikasi membacanya tanpa melatih ulang saat setiap pengunjung membuka halaman. Jika berkas belum ada, buat dengan `python train.py` sebelum deploy. Jalankan `python export_results.py` setelah pelatihan untuk memperbarui `HASIL_EKSPERIMEN.md` dan `python audit_provenance.py --write` setelah meninjau perubahan untuk memperbarui sidik jari penelitian.

Jalankan `python diagnose.py` **secara offline** untuk menghitung ulang analisis tambahan. Perintah ini melatih sepuluh model (lima seed untuk masing-masing deret) dengan lookback yang sudah dipilih, lalu menulis `artifacts/diagnostics.json` dan `DIAGNOSTIK_PENELITIAN.md`. Aplikasi hanya membaca artefak tersebut; membuka tab Diagnostik tidak menjalankan pelatihan. Seed 42 mereproduksi prediksi uji resmi, dan artefak tambahan menyimpan SHA-256 data serta laporan resmi.

Uji data, parser API, antarmuka, hasil, diagnostik, batas waktu prediksi, jejak penelitian, pelatihan ulang, dan kecocokan dokumen hasil dengan artefaknya dapat dijalankan lewat `python -m unittest discover -s tests -v`. GitHub Actions ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)) menjalankan tes yang sama pada Linux dan Python 3.12 setiap push ke `main` dan setiap pull request. Di CI, hanya perbandingan versi Python/paket pada manifest yang dilewati karena lingkungannya bukan lingkungan penelitian. Hash CSV dan laporan tetap diperiksa byte per byte. `python audit_provenance.py` memeriksa bahwa CSV, laporan, dan versi lingkungan masih cocok dengan manifest. `requirements-lock.txt` merekam versi lengkap paket pada lingkungan yang menghasilkan hasil di atas.

## Interaksi aplikasi

Analisis tambahan dapat direproduksi dengan `python enrich.py`, `python walk_forward.py --workers 4`, lalu `python export_enrichment.py`. Backtest nested menghasilkan 42 prediksi per deret pada Januari 2023–Juni 2026; setiap origin memakai 12 bulan validasi terdahulu untuk memilih lag, lalu melatih ulang sampai origin. Seluruh 336 fit berjalan offline. Worker lokal masing-masing memakai satu thread CPU; `--workers 1` mengurangi beban. Checkpoint `.tmp/walk_forward_checkpoint.json` memungkinkan proses dilanjutkan tanpa mengulang bulan yang sudah selesai. Artefak akhir menyimpan batas train/validasi tiap bulan, konfigurasi, prediksi, dan hash sumber.

`python significance.py` menghitung uji Diebold-Mariano (koreksi Harvey-Leybourne-Newbold) dari prediksi yang sudah tersimpan, tanpa pelatihan, dan menulis `artifacts/significance.json` serta [UJI_SIGNIFIKANSI.md](UJI_SIGNIFIKANSI.md). `python posthoc.py` menghitung analisis post hoc dari artefak tersebut, tanpa pelatihan: koreksi Holm atas 16 uji Diebold-Mariano (dan pengelompokan alternatif 8 uji per periode) serta rata-rata prediksi lima seed. Hasilnya ditulis ke `artifacts/posthoc.json` dan [ANALISIS_POST_HOC.md](ANALISIS_POST_HOC.md), dan tidak menggantikan hasil resmi seed 42. `python training_diagnostics.py` membuat grafik data 114 bulan, kurva loss model uji resmi (wajib mereproduksi 18 prediksi resmi), dan sensitivitas epoch pada validasi 2024 saja; hasilnya ada di `artifacts/training_diagnostics.json` dan [DIAGNOSTIK_PELATIHAN.md](DIAGNOSTIK_PELATIHAN.md). Keduanya tidak mengubah laporan resmi dan ditampilkan di tab Diagnostik dari artefak, dengan pemeriksaan hash yang sama seperti analisis tambahan lain. `python diagnose.py --docs-only` menulis ulang `DIAGNOSTIK_PENELITIAN.md` dari artefak tanpa pelatihan. Kalimat perbandingan dengan tolok ukur pada dokumen yang dihasilkan dihitung dari metrik, bukan ditulis tetap.

Model resmi memakai **AR linear** (`ar_layers=[]`), 10 kandidat changepoint, 100 epoch, dan learning rate 0,01. Hanya `n_lags` yang dituning. MASE memakai penyebut dari data latih hingga Desember 2024; interpretasi komponen memakai model yang mereproduksi uji resmi. Grafik PNG dan tabel CSV siap digunakan di naskah tersedia di `artifacts/figures/`.

- **Ringkasan:** sumber data penelitian dan status BPS Web API, grafik dua deret, prediksi Juli 2026, ukuran kesalahan uji, dan pengecekan ex-post Juli 2026 terhadap aktual serta dua pembanding.
- **Data:** statistik deskriptif, grafik, tabel, dan unduhan CSV dari API BPS (urutan sesuai wireframe); pilih salah satu dari lima bandara utama, deret bongkar/muat, dan rentang tahun. Waktu pengambilan dan bulan terakhir tersedia ditampilkan. Sejak Oktober 2026, BPS membatasi satu permintaan maksimal tiga tahun dan memakai `:` untuk rentang, sehingga aplikasi mengambil 2017–2019, 2020–2022, 2023–2025, dan 2026 lalu menggabungkannya. Bulan yang baru terbit untuk sebagian bandara ditahan sampai kelima bandara lengkap. Jika API gagal, aplikasi menunggu lima menit sebelum mencoba lagi agar setiap klik tidak tertahan oleh percobaan ulang.
- **Evaluasi model:** pembagian kronologis, kandidat lookback, MAE/RMSE/MAPE uji, dan grafik aktual versus prediksi.
- **Diagnostik penelitian:** galat bertanda per bulan, tiga bulan dengan galat terbesar, metrik aturan bulan sebelumnya dan bulan sama tahun lalu pada 18 bulan uji yang sama, variasi hasil lima seed beserta rata-rata prediksi lima seed, MASE dan komponen, walk-forward 42 bulan, uji Diebold-Mariano dengan p terkoreksi Holm, serta kurva loss dan sensitivitas epoch. Analisis ini hanya untuk kategori penelitian Soekarno Hatta-Jakarta. Unduhan ZIP per deret juga memuat grafik data 114 bulan dan tabel uji signifikansi.
- **Eksperimen:** pilih bandara, target bongkar atau muat, riwayat 60/84/semua bulan, lookback 3/6/12, epoch 25/50/100, dan musiman tahunan. Data diambil dari API tanpa unggah CSV. Satu klik melatih satu deret dan memprediksi satu bulan berikutnya. Hasil dan jejak parameter dapat diunduh sebagai JSON; hasil tersimpan hanya dalam sesi pengguna dan tidak mengganti laporan skripsi.

Eksperimen satu kali pelatihan tidak memiliki metrik uji tersendiri. MAE, RMSE, dan MAPE pada tab Evaluasi model hanya berlaku bagi dua deret penelitian Soekarno Hatta-Jakarta. Aplikasi memakai cache API enam jam, satu pekerjaan pelatihan untuk semua pengunjung, dan satu thread CPU. Pelatihan NeuralProphet tetap dapat terkena batas CPU Streamlit Community Cloud; catat durasi dan periksa Cloud logs jika terjadi pembatasan.

## Menayangkan secara online

Deployment berada di [prediksi-kargo-domestik.streamlit.app](https://prediksi-kargo-domestik.streamlit.app/), dari [repositori GitHub proyek](https://github.com/davsantoso/neuralprophet), branch `main`, entrypoint `app.py`, dan Python 3.12. `.venv/`, `.python/`, dan checkpoint sementara diabaikan oleh `.gitignore`. Catatan pemeriksaan ada di [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md).

Aplikasi online tidak bergantung pada laptop lokal setelah deploy. Community Cloud menidurkan aplikasi yang tidak dikunjungi selama 12 jam; pengunjung dapat membangunkannya. Pelatihan ulang memerlukan sumber daya lebih besar daripada membaca hasil tersimpan, sehingga pengujian fitur tersebut di platform hosting tetap diperlukan.

