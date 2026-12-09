# Pengujian black-box aplikasi prediksi kargo

## Tujuan dan ruang lingkup

Pengujian black-box memeriksa **masukan pengguna dan keluaran aplikasi** tanpa menjadikan cara kerja internal model sebagai kriteria kelulusan. Objeknya adalah aplikasi Streamlit: navigasi, tampilan data, pemilihan deret dan bandara, hasil penelitian, pelatihan interaktif, dan penanganan galat. Akurasi NeuralProphet diuji terpisah melalui MAE, RMSE, dan MAPE pada 18 bulan uji, bukan melalui pengujian black-box.

Pengujian otomatis memakai `streamlit.testing.v1.AppTest` pada aplikasi lokal. Respons API BPS dan hasil pelatihan diganti dengan **fixture terkendali** agar setiap skenario dapat diulang. Fixture memiliki label lima bandara dan 115 bulan hingga Juli 2026. Angkanya hanya untuk pengujian antarmuka dan **bukan klaim angka sebenarnya untuk bandara selain Soekarno Hatta-Jakarta**. Hasil penelitian resmi tetap dibaca dari snapshot 114 bulan Januari 2017–Juni 2026 dan `artifacts/report.json`.

Lingkungan pelaksanaan terakhir: Windows, Python 3.12.13, Streamlit 1.66.1, **4 Desember 2026**. Berkas pelaksana: [`tests/test_black_box.py`](tests/test_black_box.py). Status di bawah adalah hasil pengujian **versi lokal**, bukan otomatis bukti versi yang sedang tayang di Cloud.

## Kasus uji otomatis

Kebutuhan mengacu pada Tabel 3.2 naskah dan daftar kebutuhan di README.

| ID | Masukan/tindakan pengguna | Keluaran yang diharapkan | Hasil aktual lokal | Status | Kebutuhan |
| --- | --- | --- | --- | --- | --- |
| BB-01 | Buka aplikasi dengan respons API tersedia. | Lima tab tampil; ringkasan penelitian menunjukkan 114 observasi per deret dan prediksi Juli 2026. | Lima tab dan kedua informasi tampil. | Lulus | F01 |
| BB-02 | Buka tab Data, pilih `Ngurah Rai-Bali`. | Status data BPS sampai `2026-07`, pilihan Bali tersedia, keterangan berubah menjadi Bali dan 115 bulan. | Semua keluaran tersebut tampil. | Lulus | E01 |
| BB-03 | Pada tab Data pilih `Muat` dan rentang tahun `2025–2026`. | Keterangan menunjukkan 19 bulan; tabel tampilan hanya memiliki kolom Muat, tanpa kolom Bongkar. | 19 bulan dan kolom Muat tampil. | Lulus | E01 |
| BB-04 | Pada Evaluasi model ganti deret `Bongkar` ke `Muat`. | MAE uji berubah sesuai deret; keterangan "Lookback terpilih" (lag) tetap ditampilkan. | MAE berubah dan keterangan "Lookback terpilih" tampil. | Lulus | F02 |
| BB-05 | Pada Diagnostik penelitian ganti deret `Bongkar` ke `Muat`. | Rata-rata galat bertanda berubah sesuai deret. | Nilai berubah. | Lulus | F04 |
| BB-06 | API BPS mengembalikan galat saat aplikasi dibuka. | Arsip penelitian 114 observasi tetap terlihat; alasan data langsung tidak tersedia ditampilkan; tombol pelatihan tidak muncul. | Ketiga perilaku sesuai harapan. | Lulus | E02 |
| BB-07 | Di Eksperimen pilih Bali, Muat, 60 bulan, lag 3, dan 25 epoch tanpa menekan tombol latih. | Ringkasan parameter berubah; pelatihan belum dimulai. | Ringkasan berubah dan fungsi pelatihan tidak dipanggil. | Lulus | E03 |
| BB-08 | Tekan `Latih model dan prediksi satu bulan` dengan data sampai Juli 2026; jalankan ulang tampilan tanpa mengganti masukan. | Prediksi Agustus 2026 ditampilkan; masukan yang sama tidak memicu pelatihan kedua. | Prediksi fixture `1.234 ton` tampil; pelatihan dipanggil sekali; tombol dinonaktifkan. | Lulus | E03, E04 |
| BB-09 | Setelah BB-08, ganti bandara eksperimen. | Prediksi dari konfigurasi lama tidak ditampilkan sebagai hasil bandara baru. | Prediksi lama hilang. | Lulus | E04 |
| BB-10 | Fungsi pelatihan mengembalikan galat. | Pesan kegagalan yang aman tampil; rincian galat internal tidak dibocorkan. | Pesan umum tampil tanpa rincian internal fixture. | Lulus | E03 |
| BB-16 | Ganti deret diagnostik dari Bongkar ke Muat. | MASE berubah, komponen dan keterangan bobot AR tetap tersedia untuk deret terpilih. | MASE berubah dan komponen tampil. | Lulus | F04 |
| BB-17 | Buka analisis walk-forward. | Hasil 42 bulan dan frekuensi lag tampil dari artefak tanpa pelatihan baru. | Hasil tampil; fungsi pelatihan tidak dipanggil saat render. | Lulus | F04 |
| BB-18 | Artefak tambahan (MASE/komponen, walk-forward, DM, kurva loss, post hoc) tidak tersedia. | Hasil resmi 114 bulan tetap terlihat dan informasi analisis belum tersedia tampil untuk setiap artefak. | Ringkasan inti dan semua informasi tampil. | Lulus | F04 |
| BB-19 | Hash laporan pada artefak analisis tambahan berbeda. | Analisis tambahan ditolak dengan pesan aman; ringkasan resmi tetap terlihat. | Pesan ketidakcocokan tampil dan observasi resmi tetap 114. | Lulus | F04 |
| BB-21 | Buka uji signifikansi Diebold-Mariano, lalu ganti deret dari Bongkar ke Muat. | Tabel 8 perbandingan (uji 18 bulan dan walk-forward 42 bulan) tampil dari artefak tanpa pelatihan; nilai berubah sesuai deret. | Tabel tampil dengan n = 18 dan 42; DM* berubah; fungsi pelatihan tidak dipanggil. | Lulus | F04 |
| BB-22 | Buka kurva loss dan sensitivitas epoch. | Grafik loss, tabel epoch 25/50/100/150/200 dengan 100 sebagai konfigurasi resmi, serta keterangan reproduksi uji resmi tampil. | Semua keluaran tampil. | Lulus | F04 |
| BB-23 | API BPS gagal; pengguna lalu mengganti pilihan deret dua kali. | Pesan kegagalan menyebut jeda coba ulang lima menit; API tidak dipanggil ulang pada setiap interaksi. | API dipanggil sekali selama tiga kali render; pesan tampil. | Lulus | E01, E02 |
| BB-24 | API memuat bulan yang baru terbit untuk sebagian bandara. | Tab Data menjelaskan bulan yang ditahan; batas data tetap bulan terakhir yang lengkap untuk kelima bandara. | Keterangan `2026-08` tampil; status tetap sampai `2026-07`. | Lulus | E02 |
| BB-25 | Buka tab Ringkasan. | Tabel ex-post Juli 2026 tampil dengan 6 baris (2 deret × NeuralProphet dan dua pembanding); aktual 10.633 dan 15.496 ton; galat NeuralProphet 8,13% dan 9,12%; tanpa pelatihan. | Tabel dan nilai sesuai; fungsi pelatihan tidak dipanggil. | Lulus | F01 |
| BB-26 | Pada Diagnostik pilih Muat dan buka uji Diebold-Mariano. | Kolom `p Holm (16 uji)` tampil; muat terhadap bulan sama tahun lalu (18 bulan, loss absolut) memiliki p < 0,05 tetapi p Holm 0,126 dan tidak signifikan setelah Holm. | Kolom dan nilai sesuai. | Lulus | F04 |
| BB-27 | Lihat rata-rata prediksi lima seed, ganti deret; lalu buka aplikasi dengan hash `posthoc.json` yang tidak cocok. | MAE rata-rata lima seed 1.085,42 ton (bongkar) dan 1.188,98 ton (muat). Artefak yang tidak cocok ditolak dengan pesan aman, kolom Holm tidak tampil, dan ringkasan inti tetap 114 bulan. | Nilai berubah sesuai deret; pesan penolakan tampil; ringkasan inti tetap. | Lulus | F04 |
| BB-28 | Buka tab Ringkasan dengan API tersedia, lalu dengan API gagal. | Keterangan sumber data penelitian (tabel BPS, Soekarno Hatta-Jakarta, Januari 2017–Juni 2026) selalu tampil. Status BPS Web API menunjukkan bulan terakhir (`2026-07`) atau alasan kegagalan; ringkasan 114 bulan tetap tampil. | Keterangan sumber dan kedua status tampil sesuai kondisi API. | Lulus | F01, E02 |
| BB-29 | Buka tab Data dengan API tersedia. | Urutan sesuai wireframe Gambar 3.10: statistik deskriptif, grafik deret, tabel data bulanan, lalu tombol unduh CSV. | Urutan elemen sesuai. | Lulus | E01 |

Kriteria lulus: keluaran yang terlihat memenuhi semua keluaran yang diharapkan dan tidak ada exception aplikasi. Pada BB-07 dan BB-08, jumlah pemanggilan pelatihan hanya dipakai untuk membuktikan bahwa aksi tombol benar-benar mengendalikan proses. Pada BB-08, angka `1.234 ton` berasal dari fixture, sehingga **bukan** prediksi model yang dinilai benar. BB-25–BB-27 ditambahkan pada 4 Desember 2026 agar tampilan baru sesuai Tabel 4.8, Subbab 4.2.4.2, dan Tabel 4.15 naskah. BB-28–BB-29 ditambahkan agar sesuai Tabel 3.8 (status sumber pada Ringkasan) dan Gambar 3.10 (urutan tab Data). Kelima baris tersebut sudah ditambahkan ke Tabel 4.16 naskah.

## Pelaksanaan ulang dan bukti

Jalankan dari akar proyek pada Windows:

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -p test_black_box.py -v
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe audit_provenance.py
```

Riwayat hasil:

| Tanggal | Kasus black-box | Seluruh proyek | Catatan |
| --- | ---: | ---: | --- |
| 1 Oktober 2026 | 10 | 26 | Versi awal. |
| 2 Oktober 2026 | 14 | 35 | Pengayaan: MASE, komponen, walk-forward. |
| 29 Oktober 2026 | 18 | 52 | DM, diagnostik pelatihan, klien API per tiga tahun, validasi masukan, isi ZIP, kecocokan dokumen. Angka ini yang dicatat pada Tabel 4.16 dan Lampiran B naskah. |
| 26 November 2026 | 18 | 55 | Tambah tiga tes post hoc (Holm dan rata-rata lima seed). |
| 4 Desember 2026 | 21 | 59 | Tambah BB-25–BB-27 dan tes dokumen `ANALISIS_POST_HOC.md`. Semua lulus dalam 29,0 detik tanpa kasus dilewati. Audit provenance cocok untuk 10 CSV, 114 bulan, laporan model, dan versi lingkungan. |
| 4 Desember 2026 | 23 | 61 | Tambah BB-28–BB-29 (status sumber pada Ringkasan, urutan tab Data). Semua lulus dalam 30,2 detik tanpa kasus dilewati; audit provenance tetap cocok. |

Pada semua pelaksanaan, kode keluar `0`. Pada Windows, Streamlit/AppTest kadang mencetak traceback saat membersihkan direktori sementara setelah ringkasan `OK`; traceback itu tidak mengubah hasil kasus uji. Pengujian yang sama dijalankan otomatis di Linux oleh GitHub Actions setiap push ke `main`.

## Pemeriksaan manual di browser daring

AppTest tidak membuktikan bahwa unduhan berhasil di browser, respons jaringan BPS yang sebenarnya, atau kapasitas CPU Streamlit Cloud. Hasil di bawah berasal dari pemeriksaan peneliti melalui browser pada **13 November 2026** di https://prediksi-kargo-domestik.streamlit.app, sesuai Tabel 4.17 naskah.

| ID | Lingkup | Keluaran yang diharapkan | Hasil pengamatan 13 November 2026 |
| --- | --- | --- | --- |
| BB-11 | Akses publik dan data BPS nyata | Aplikasi terbuka; tab Data menampilkan data BPS sampai bulan terbaru dan lima kategori bandara. | **Lulus.** Aplikasi terbuka tanpa akun; tab Data menampilkan data BPS sampai 2026-09 dan lima kategori bandara. |
| BB-12 | Pelatihan interaktif dan bulan setelah data terbaru | Prediksi untuk satu bulan setelah data terakhir tampil tanpa galat. | **Lulus.** Kualanamu-Medan, bongkar, seluruh riwayat (117 bulan), lag 6, 25 epoch menghasilkan prediksi 2026-10 sebesar 2.903 ton tanpa galat. Durasinya 12,4 detik pada pelatihan pertama dan 2,0 detik pada pengulangan. |
| BB-13 | Unduh dan periksa CSV/JSON | Berkas terunduh dan isinya cocok dengan bandara, target, bulan, dan parameter di layar. | **Lulus.** CSV (117 bulan; 115 bulan sama dengan arsip) serta JSON laporan, diagnostik, dan jejak eksperimen terunduh dan isinya sesuai. |
| BB-14 | Diagnostik pada Cloud | Galat bertanda, MASE, dan lag terpilih berubah sesuai deret. | **Lulus.** Mengganti bongkar ke muat mengubah galat bertanda (124 ke 923 ton), MASE (1,070 ke 0,741), dan lag resmi (6 ke 3). |
| BB-15 | Pelatihan berat atau pengguna serentak | Pelatihan selesai tanpa galat, antrean, atau pembatasan CPU; dua pengguna dapat dilayani. | **Lulus sebagian.** Pelatihan terberat (117 bulan, lag 12, 100 epoch) selesai dalam 6,8 detik tanpa galat setelah pustaka model termuat; dua pengguna serentak tidak diuji. |
| BB-20 | Pengayaan daring serta unduh JSON/ZIP | Semua analisis tampil; JSON dan ZIP terunduh dengan isi sesuai deret. | **Lulus.** ZIP kedua deret berhasil (HTTP 200, 12 berkas, termasuk `data_114_bulan.png` dan `uji_signifikansi.csv`); bongkar 850.000 byte dan muat 842.262 byte. Uji Diebold-Mariano dan kurva loss tampil. |

Bukti yang disimpan: tangkapan layar kelima tab (Gambar 4.2–4.8 naskah) serta berkas unduhan `data_kargo_bps_langsung.csv`, `laporan_neuralprophet.json`, `diagnostik_penelitian.json`, `analisis_tambahan.json`, `walk_forward_42_bulan.json`, dan `jejak_eksperimen_bps.json`. Isi keempat JSON hasil penelitian identik dengan artefak resmi.

**Riwayat.** Pada pemeriksaan 23 Oktober 2026 (Streamlit 1.57), BB-20 gagal sebagian karena ZIP mengembalikan HTTP 500. Saat itu kegagalan tersebut tidak dapat direproduksi secara lokal: probe sesi Streamlit mendapat HTTP 200 dan ZIP valid di Windows (1.57.0 dan 1.66.1) dan Linux (1.66.1). Pada 13 November 2026, ZIP berhasil di Cloud. Tes `test_figures_bundle_is_a_valid_zip_per_series` tetap menjaga isi ZIP.

**Belum diuji di Cloud:** tampilan baru versi 4 Desember 2026 (BB-25–BB-29). Versi itu sudah diterbitkan ke `main`, tetapi belum diperiksa di browser. Ulangi pemeriksaan tab Ringkasan, Data, dan Diagnostik di browser, lalu perbarui Gambar 4.2, 4.3, dan 4.5–4.7 naskah.

Catat per pengujian manual: tanggal/jam, URL/versi commit, browser dan perangkat, data terakhir BPS, pelaksana, hasil aktual, status, serta nama berkas bukti. Untuk BB-12, tanggal rilis BPS dapat menggeser bulan prediksi; aturan yang diuji adalah **satu bulan setelah observasi terakhir**.

## Naskah ringkas untuk laporan skripsi

**BAB 3 — metode pengujian sistem.** Pengujian fungsional aplikasi dilakukan dengan metode black-box berdasarkan hubungan masukan dan keluaran. Skenario meliputi:
- akses ringkasan penelitian dan filter data langsung BPS;
- pemilihan deret evaluasi dan diagnostik;
- pengaturan dan eksekusi pelatihan eksperimen;
- pencegahan penggunaan hasil konfigurasi lama;
- respons saat API atau pelatihan gagal.

Setiap kasus dibandingkan dengan keluaran yang diharapkan. Pengujian UI otomatis memakai fixture layanan eksternal agar skenario normal dan galat dapat diulang. Pengujian manual di browser daring memeriksa integrasi jaringan, unduhan, dan batas sumber daya.

**BAB 4 — hasil.** Dua puluh tiga kasus black-box otomatis pada versi lokal memenuhi keluaran yang diharapkan pada 4 Desember 2026. Kasus BB-25–BB-27 ditambahkan untuk ex-post Juli 2026, p terkoreksi Holm, dan rata-rata lima seed. BB-28–BB-29 ditambahkan untuk status sumber pada Ringkasan dan urutan tab Data. Pada versi daring 13 November 2026, lima pemeriksaan lulus dan satu lulus sebagian. Pengujian ini tidak mengukur ketepatan prediksi; ketepatan model dibahas dari metrik pada data uji kronologis dan backtest tambahan yang dilaporkan terpisah.
