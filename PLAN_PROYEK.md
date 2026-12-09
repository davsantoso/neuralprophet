# Rancangan proyek skripsi

**Judul final:** IMPLEMENTASI *NEURALPROPHET* UNTUK PREDIKSI VOLUME BONGKAR DAN MUAT KARGO UDARA DOMESTIK

Dokumen ini menjadi acuan rancangan penelitian, implementasi model, pengembangan aplikasi web, dan penulisan laporan. Keputusan di bawah mengikuti naskah skripsi. Kronologi pengerjaan dan status pemeriksaan ada di [RIWAYAT_PROYEK.md](RIWAYAT_PROYEK.md); angka hasil ada di README dan dokumen hasil yang dirujuknya.

## 1. Keputusan yang sudah tetap

| Aspek | Keputusan |
| --- | --- |
| Fokus | Implementasi dan evaluasi NeuralProphet dengan pemilihan jumlah lag autoregresi, tanpa perbandingan dengan algoritma lain. Dua aturan prediksi sederhana (nilai bulan sebelumnya dan bulan yang sama tahun sebelumnya) hanya dipakai sebagai pembanding. |
| Data utama | Data bulanan publik BPS, Januari 2017–Juni 2026, tepat 114 observasi per deret. |
| Kategori pada tabel BPS | **Soekarno Hatta-Jakarta**, dipakai sebagai label data di batasan dan metodologi; penelitian tidak dinyatakan sebagai studi kasus atau penilaian institusi. |
| Target | Volume **bongkar** dan volume **muat** kargo udara domestik, masing-masing dalam ton/bulan. |
| Bentuk model | Dua model univariat independen; tidak saling memakai deret lain sebagai regressor. |
| Horizon | Satu bulan ke depan (`n_forecasts=1`). |
| Komponen | Tren, musiman tahunan, dan autoregresi. |
| Pemilihan konfigurasi | Jumlah lag (`n_lags`) dipilih dari hasil validasi kronologis, secara terpisah untuk bongkar dan muat. |
| Evaluasi akhir | MAE, RMSE, dan MAPE pada data uji yang tidak dipakai memilih konfigurasi. |
| Evaluasi tambahan | Pembanding sederhana, uji Diebold-Mariano (koreksi Harvey-Leybourne-Newbold) dengan koreksi Holm, lima seed, MASE, walk-forward 42 bulan, kurva loss, dan ex-post Juli 2026. Tidak satu pun dipakai memilih ulang konfigurasi. |
| Produk | Aplikasi web Streamlit lima tab sebagai media penyajian hasil, bukan sistem resmi bandara; dikembangkan dengan metode Waterfall. |

**Batas data penting:** berkas 2026 yang tersedia sudah berisi Juli. Juli 2026 dikeluarkan dari dataset penelitian agar tetap 114 bulan. Juli hanya dapat digunakan sebagai data tambahan pada fitur eksperimen dan pengecekan ex-post, terpisah dari hasil resmi skripsi.

## 2. Arah BAB I dan klaim ilmiah

### Fenomena dan urgensi

Latar belakang dimulai dari dinamika kargo udara global berdasarkan [publikasi bulanan IATA](https://www.iata.org/en/publications/economics/economics-library/?EconomicsL2=147&Ordering=DateDesc&Search=&page=1), lalu mengerucut pada data kargo udara domestik Indonesia dari [tabel publik BPS](https://www.bps.go.id/id/statistics-table/2/MjM1MSMy/bongkar-muat-barang-angkutan-udara-dalam-negeri-di-5-bandara-utama.html). Untuk fenomena nasional, gunakan baris **TOTAL** BPS; untuk deret yang dimodelkan, gunakan label kategori yang ditetapkan di bagian data. Ukuran IATA (cargo tonne-kilometers/CTK) dan ukuran BPS (ton/bulan) berbeda; keduanya dipakai sebagai konteks pada tingkat yang berbeda, bukan dibandingkan angkanya secara langsung.

Urgensi penelitian adalah kebutuhan memperkirakan volume bulan berikutnya untuk persiapan kapasitas. Kesalahan estimasi ke bawah dan ke atas sama-sama dapat memengaruhi perencanaan. Karena itu, hasil prediksi selalu disertai ukuran kesalahan hasil pengujian. Narasi tidak menyatakan bahwa institusi tertentu belum optimal atau gagal merencanakan kapasitas.

### Deskripsi awal dua deret

Data 114 bulan menghasilkan angka berikut (`python audit_data.py`):

| Deret | Rentang (ton/bulan) | Rata-rata perubahan absolut bulan ke bulan | Rata-rata perubahan absolut relatif |
| --- | ---: | ---: | ---: |
| Bongkar | 2.994–14.368 | 1.154,91 ton | 14,99% |
| Muat | 8.980–25.539 | 1.682,81 ton | 10,16% |

Angka ini bisa diletakkan di akhir paragraf pertama latar belakang untuk menjelaskan perbedaan skala dan besarnya fluktuasi relatif. Gunakan rumusan deskriptif seperti **“kedua deret menunjukkan rentang nilai dan perubahan bulanan yang berbeda”**. Hindari klaim bahwa pola musiman atau mekanisme penyebabnya pasti berbeda sebelum hasil analisis mendukungnya.

### Penelitian terdahulu

Penelitian terdahulu dibaca sebagai konteks, bukan pembanding angka langsung, karena objek dan metodenya berbeda. Contohnya, Single Moving Average dan Single Exponential Smoothing pada kargo domestik bulanan Bandara Ahmad Yani menghasilkan MAPE terbaik 44,13% (Tohjiwa dkk., 2025). Pada data kunjungan wisata, NeuralProphet lebih akurat daripada ARIMA dan SVR (Bajić dkk., 2025). Keunggulan metode bergantung pada data dan pembanding, sehingga penelitian ini selalu menyertakan aturan prediksi sederhana pada periode yang sama.

### Rumusan masalah dan tujuan (sesuai naskah)

1. Bagaimana model NeuralProphet dapat memprediksi volume bongkar dan volume muat kargo angkutan udara domestik secara terpisah untuk satu bulan ke depan menggunakan data bulanan BPS Januari 2017–Juni 2026, serta menyajikan hasilnya melalui aplikasi berbasis web?
2. Bagaimana kinerja prediksi NeuralProphet pada data pengujian untuk masing-masing variabel, setelah konfigurasi autoregresi dipilih berdasarkan data validasi, ditinjau dari MAE, RMSE, dan MAPE serta dibandingkan dengan aturan prediksi sederhana?

Tujuan penelitian mengikuti kedua rumusan tersebut: (1) menerapkan NeuralProphet dengan pemilihan lag berbasis validasi dan menyajikan data historis, prediksi, serta evaluasi melalui aplikasi web; (2) mengukur dan menganalisis kinerja pada data pengujian serta membandingkannya dengan aturan prediksi sederhana.

## 3. Sumber dan pengolahan data

**Sumber data sekunder:** unduhan CSV dari tabel statistik BPS di folder `data/`. Arsip berkas lokal ini dipakai agar eksperimen dapat direproduksi walaupun tabel web diperbarui. [Web API BPS](https://webapi.bps.go.id/documentation/) dipakai aplikasi untuk tab Data dan Eksperimen ([RENCANA_INTEGRASI_BPS_API.md](RENCANA_INTEGRASI_BPS_API.md)). Layanan itu memerlukan key dan tidak diperlukan untuk menjalankan penelitian inti.

Alur pengolahan:

1. Baca CSV tahunan 2017–2026 tanpa mengubah berkas mentah.
2. Ambil tepat satu baris berlabel **Soekarno Hatta-Jakarta** per tahun.
3. Ambil 12 kolom bulanan untuk barang yang dibongkar dan 12 kolom bulanan untuk barang yang dimuat. Abaikan total tahunan dan kategori bandara lain sebagai target.
4. Susun tabel kerja `ds,bongkar,muat`, dengan `ds` tanggal pertama setiap bulan dan nilai dalam ton.
5. Potong pada Juni 2026 dan periksa jumlah 114, kelengkapan bulan, duplikasi, nilai kosong, serta nilai tidak positif. Jika ada koreksi sumber BPS di kemudian hari, dokumentasikan versi data sebelum menjalankan ulang seluruh eksperimen.
6. Simpan dua tampilan input model: `ds,y` untuk bongkar dan `ds,y` untuk muat. Semua transformasi atau normalisasi internal NeuralProphet dipelajari dari bagian data yang sedang dilatih, bukan dari data validasi atau uji.

Data ekstrem, termasuk perubahan pada masa pandemi, tidak dihapus otomatis. Jika ada nilai yang tampak janggal, cocokkan dengan sumber BPS dan jelaskan hasil pemeriksaannya.

## 4. Eksplorasi dan analisis deskriptif

Untuk setiap deret, sajikan grafik bulanan 2017–Juni 2026, minimum, maksimum, rata-rata, serta perubahan absolut bulan ke bulan dalam ton dan persen. Tandai batas data latih, validasi, dan uji pada grafik atau tabel. Uraian hanya mendeskripsikan hal yang tampak pada data; penjelasan sebab perubahan memerlukan sumber pendukung.

Hasil bagian ini dipakai untuk memperkuat latar belakang dan membantu membaca kesalahan prediksi pada periode uji. Statistik deskriptif tidak dipakai untuk memilih lag setelah melihat hasil uji.

## 5. Rancangan eksperimen NeuralProphet

### Pembagian kronologis

| Bagian | Rentang | Jumlah | Peran |
| --- | --- | ---: | --- |
| Data latih | Januari 2017–Desember 2023 | 84 bulan | Melatih kandidat model. |
| Data validasi | Januari–Desember 2024 | 12 bulan | Memilih jumlah lag dari hasil prediksi satu langkah. |
| Data uji | Januari 2025–Juni 2026 | 18 bulan | Mengukur kinerja akhir satu kali setelah konfigurasi dipilih. |

Pembagian ini menjaga urutan waktu dan menyediakan satu siklus tahunan penuh pada data validasi, serta 18 bulan pada data uji. Keterbatasannya tetap dicatat: dataset total relatif pendek untuk model musiman dan hanya menyediakan satu blok validasi serta satu blok uji.

### Konfigurasi dan pemilihan

- Bangun **dua model NeuralProphet independen**, masing-masing dengan tren, `yearly_seasonality=True`, autoregresi, `n_forecasts=1`, dan tanpa regressor silang.
- Kandidat `n_lags`: **3, 6, dan 12 bulan**. Konfigurasi lain sama untuk setiap kandidat: seed 42, 100 epoch, dan learning rate 0,01. Catat juga versi paket yang dipakai.
- Latih kandidat hanya pada Januari 2017–Desember 2023. Prediksi setiap bulan pada 2024 memakai nilai aktual yang sudah tersedia sampai bulan sebelumnya. Pilih kandidat dengan **MAE validasi paling rendah** untuk masing-masing target; jika seri, pilih lag lebih kecil.
- Setelah pilihan ditetapkan, lakukan pelatihan ulang model terpilih pada data latih + validasi (Januari 2017–Desember 2024), lalu evaluasi pada 18 bulan uji. Tidak ada pemilihan ulang berdasarkan hasil uji.
- Untuk prediksi satu bulan setelah titik akhir data (Juli 2026), latih ulang model terpilih pada seluruh 114 bulan hingga Juni 2026. Prediksi ini disajikan terpisah dari metrik uji; nilai aktual Juli yang sudah tersedia tidak masuk ke proses pelatihannya.

### Arti prediksi satu langkah pada validasi dan uji

Pada bulan target *t*, model menggunakan tanggal *t* serta nilai aktual deret sampai *t−1* untuk komponen autoregresi. Bobot model tidak dilatih ulang tiap bulan selama blok validasi atau uji. Metode ini merepresentasikan penggunaan aplikasi ketika angka bulan sebelumnya sudah tersedia sebelum memprediksi bulan berikutnya. Nilai aktual bulan *t* atau bulan setelahnya tidak boleh dipakai sebagai input prediksi untuk *t*.

### Metrik dan keluaran

Hitung metrik pada **18 pasang aktual dan prediksi uji per deret**:

- **MAE:** rata-rata nilai absolut `|aktual − prediksi|` dalam ton.
- **RMSE:** akar rata-rata kuadrat kesalahan dalam ton; lebih peka terhadap kesalahan besar.
- **MAPE:** rata-rata `|aktual − prediksi| / aktual × 100%`. Semua nilai aktual pada dataset positif, sehingga penyebutnya valid.

Simpan juga tabel bulanan aktual dan prediksi, grafik keduanya, konfigurasi terpilih, hasil tiap kandidat validasi, dan tanggal cakupan. Angka pada laporan model disimpan dengan presisi penuh; tampilan aplikasi boleh membulatkan ton untuk kemudahan baca. Tidak ada target akurasi yang dijanjikan sebelum eksperimen berjalan.

### Kriteria keberhasilan

Pertama, model harus menghasilkan prediksi satu langkah untuk seluruh 18 bulan uji pada kedua deret. Kedua, galat model dibandingkan dengan aturan pembanding sederhana pada bulan uji yang sama. NeuralProphet dinyatakan lebih akurat hanya bila galatnya lebih kecil **dan** selisihnya signifikan menurut uji Diebold-Mariano pada α = 0,05, dengan memperhatikan koreksi Holm. Jika tidak signifikan, kinerja model dan pembanding dinyatakan belum dapat dibedakan. Tidak ada ambang MAPE karena tidak ada ambang akurasi operasional untuk objek ini. Untuk aplikasi, keberhasilan dinilai dari kelulusan kasus pengujian fungsional.

## 6. Rancangan aplikasi web

Aplikasi memakai **Python + Streamlit** dengan lima tab:

1. **Ringkasan:** cakupan 114 bulan, sumber data penelitian dan status BPS Web API, grafik dua deret dengan penanda Maret 2020, prediksi Juli 2026 dari model yang dilatih sampai Juni 2026, MAE dan MAPE uji, serta pengecekan ex-post Juli 2026.
2. **Data:** data langsung BPS untuk lima bandara utama, pilihan deret dan rentang tahun, lalu statistik deskriptif, grafik, tabel bulanan, dan unduhan CSV (urutan Gambar 3.10). Jika API gagal, arsip penelitian diberi label jelas.
3. **Evaluasi model:** tanggal pembagian data, kandidat lag beserta MAE validasi, konfigurasi terpilih, MAE/RMSE/MAPE uji, grafik dan tabel aktual versus prediksi, serta unduhan laporan eksperimen.
4. **Diagnostik penelitian:** galat bertanda, pembanding sederhana, galat terbesar, lima seed dan rata-rata prediksinya, MASE, komponen, walk-forward 42 bulan, uji Diebold-Mariano dengan p Holm, kurva loss, serta unduhan JSON dan ZIP. Semua dibaca dari artefak dengan pemeriksaan hash.
5. **Eksperimen:** pengguna memilih salah satu dari lima bandara utama, bongkar atau muat, panjang riwayat, lag, epoch, dan musiman tahunan. Data diperoleh dari API BPS tanpa unggah CSV. Satu deret dilatih per klik untuk prediksi satu bulan; hasil serta jejak parameter hanya tersimpan di sesi dan diberi label **eksperimen**, sehingga tidak mengganti hasil skripsi 114 bulan.

Pelatihan tidak dijalankan setiap kali pengunjung membuka halaman atau mengubah pilihan grafik. Hasil penelitian yang sudah dihitung disimpan sebagai artefak dan dibaca aplikasi. Eksperimen resmi yang memerlukan sepuluh pelatihan hanya dijalankan lewat CLI, bukan dari web. Respons API diperiksa dimensi, urutan bulan, kekosongan, dan nilai positif; hasil API disimpan sementara dalam cache enam jam. Aplikasi hanya menerima satu pekerjaan pelatihan pada satu waktu.

## 7. Arsitektur dan penayangan online

Alur penelitian: **CSV BPS → validasi dan tabel bulanan 114 bulan → dua eksperimen NeuralProphet → laporan hasil → aplikasi Streamlit**. Alur eksplorasi: **BPS Web API → validasi dan cache → pilihan bandara/parameter → satu pelatihan NeuralProphet → prediksi dan jejak eksperimen sesi**. Alur kedua tidak menulis ulang laporan penelitian. Diagram alurnya ada di README.

Aplikasi ditayangkan di [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) dari repositori GitHub dengan Python 3.12 dan daftar dependensi proyek. Setelah deploy, aplikasi dapat diakses lewat URL tanpa komputer lokal menyala. [Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) menidurkan aplikasi setelah 12 jam tanpa kunjungan dan memiliki batas sumber daya, sehingga fitur pelatihan ulang perlu diuji pada layanan tersebut. Jika kebutuhan akhir adalah server yang selalu aktif atau pelatihan melebihi sumber daya gratis, aplikasi yang sama dapat dipindahkan ke hosting berbayar. Rincian deployment ada di [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md).

Key API BPS dibaca dari secret platform atau variabel lingkungan. Key tidak disimpan di kode maupun repositori. Tanpa API, hasil penelitian tetap terbaca dan pelatihan dengan data terbaru dinonaktifkan.

## 8. Tahapan Waterfall dan hasil tiap tahap

Mengikuti Tabel 3.5 naskah:

| Tahap | Luaran dalam penelitian | Bukti di repositori |
| --- | --- | --- |
| Analisis kebutuhan | Pisahkan keluaran inti dua target dari eksplorasi API dan pelatihan. | Kebutuhan F01–F04, E01–E05 dan batas nonfungsional di README. |
| Perancangan | Alur data berbasis berkas, UML, antarmuka lima tab, serta kontrak artefak. | Bagian 3–7 dokumen ini; struktur `data/`, `cargo_forecast/`, `artifacts/`. |
| Implementasi dan unit | Modul Python untuk data, model, provenance, pembaca hasil, dan antarmuka Streamlit. | `cargo_forecast/*.py`, `app.py`, tes unit di `tests/`. |
| Integrasi dan sistem | Pemeriksaan kesesuaian laporan, data, dan analisis tambahan, serta kasus black-box lokal. | `audit_provenance.py`, [PENGUJIAN_BLACK_BOX.md](PENGUJIAN_BLACK_BOX.md). |
| Operasi dan pemeliharaan | Menjalankan aplikasi, memantau sumber data eksternal, memperbaiki gangguan, dan menguji ulang. | Perbaikan format permintaan BPS Web API (Oktober 2026), [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md), [RIWAYAT_PROYEK.md](RIWAYAT_PROYEK.md). |

Waterfall digunakan untuk **pengembangan aplikasi web**. Pemilihan lag berdasarkan data validasi adalah bagian dari rancangan eksperimen penelitian, bukan pergantian metode pengembangan perangkat lunak.

## 9. Susunan laporan skripsi

| Bab | Isi yang harus konsisten dengan proyek |
| --- | --- |
| BAB 1 – Pendahuluan | Fenomena IATA dan BPS, urgensi prediksi beserta ukuran kesalahannya, pembatasan masalah, dua rumusan masalah, tujuan dan manfaat, serta sistematika penulisan. |
| BAB 2 – Tinjauan Pustaka | Deret waktu dan peramalan, praproses, pembelajaran mesin dan jaringan saraf, autoregresi, NeuralProphet beserta komponennya, pembagian data menurut waktu, metrik evaluasi, pembanding sederhana, MASE, uji Diebold-Mariano, teori aplikasi web (Streamlit, API, Git, deployment), Waterfall, UML, flowchart, pengujian perangkat lunak, penelitian terdahulu, dan kerangka berpikir. |
| BAB 3 – Analisis dan Perancangan | Rekayasa kebutuhan (F01–F04, E01–E05), konfigurasi tetap NeuralProphet, tahapan Waterfall, perancangan proses (kebocoran data, pembagian 84/12/18, pelatihan ulang, prediksi Juli, analisis tambahan), arsitektur, berkas hasil, UML, rancangan antarmuka, serta skenario evaluasi S1–S9 dan pengujian fungsional. |
| BAB 4 – Implementasi dan Pengujian | Data dan lingkungan, alur model, tampilan lima tab, pemilihan lag, uji resmi 18 bulan, pembanding dan uji Diebold-Mariano dengan koreksi Holm, analisis tambahan, prediksi dan ex-post Juli 2026, hasil black-box, serta pembahasan dan keterbatasan. |
| BAB 5 – Penutup | Simpulan atas kedua rumusan masalah dan saran. Tidak menyimpulkan akurasi atau manfaat institusional yang belum didukung pengujian. |

## 10. Pemeriksaan sebelum hasil dinyatakan final

- Dataset inti tepat 114 bulan, dua target lengkap, rentang akhir Juni 2026; Juli tidak masuk data latih, validasi, uji, atau pemilihan lag.
- Tiap model hanya menerima deret targetnya sendiri; komponen tren, musiman tahunan, dan autoregresi aktif.
- Hasil validasi dihitung pada 12 bulan 2024; pilihan lag dicatat per deret.
- Hasil uji dihitung pada tepat 18 bulan yang belum digunakan untuk memilih konfigurasi, dengan input hanya dari masa lalu pada setiap prediksi.
- MAE, RMSE, MAPE dihitung dari pasangan aktual/prediksi yang sama; tabel hasil dapat diaudit ulang.
- Aplikasi menampilkan sumber, satuan ton, periode, konfigurasi, dan perbedaan antara hasil skripsi dan eksperimen pengguna.
- Respons API yang salah ditolak dengan pesan aman; pelatihan interaktif tidak mengubah artefak penelitian.
- Aplikasi terbuka melalui URL online, grafik dan tabel terbaca, serta kebutuhan memori pelatihan ulang diuji pada host yang dipilih.
- Naskah konsisten memakai frasa **“bongkar dan muat”**, termasuk sampul dan lembar pengesahan; nama kategori BPS tetap hanya pada batasan/metodologi/data.

## 11. Analisis tambahan setelah eksperimen resmi

Hasil resmi tetap dibekukan. Semua analisis di bawah dihitung dari arsip 114 bulan, tidak memilih ulang konfigurasi berdasarkan data uji, dan dibaca aplikasi dari artefak. Membuka tab Diagnostik tidak memicu pelatihan.

**Diagnostik penelitian** ([DIAGNOSTIK_PENELITIAN.md](DIAGNOSTIK_PENELITIAN.md), `artifacts/diagnostics.json`):
1. galat bertanda dan tiga bulan dengan galat terbesar;
2. pembanding bulan sebelumnya dan bulan sama tahun lalu pada 18 bulan uji yang identik;
3. pengulangan lima seed dengan lag resmi tetap.

Artefak ini menyimpan prediksi per bulan dan sidik jari laporan resmi. Hasilnya memberi konteks terhadap MAE/RMSE/MAPE NeuralProphet.

**Pengayaan** ([PENGAYAAN_PENELITIAN.md](PENGAYAAN_PENELITIAN.md)) menguraikan MASE pada 18 bulan uji, sensitivitas MAE validasi terhadap lag 3/6/12, ACF galat uji lag 1–3, serta komponen model yang dilatih sampai Desember 2024. AR bersifat linear (`ar_layers=[]`); `n_changepoints=10`, 100 epoch, dan learning rate 0,01 tetap. Grid arsitektur dan parameter tambahan tidak dijalankan, sehingga tidak ada klaim bahwa semua hyperparameter telah dioptimalkan.

Penanda Maret 2020 pada grafik mengacu pada pernyataan WHO dan hanya menjadi konteks waktu. Tidak ada dummy pandemi, penghapusan data pandemi, atau penetapan pandemi sebagai penyebab kesalahan uji 2025–2026. Lokasi changepoint adalah kandidat otomatis; bobot AR dan perubahan tren tidak dianggap bukti kausal.

**Walk-forward tersarang** memprediksi Januari 2023–Juni 2026, 42 bulan per deret:
- Origin pertama adalah Desember 2022, dengan data latih Januari 2017–Desember 2021 (60 bulan) dan data validasi Januari–Desember 2022 (12 bulan).
- Pada setiap origin berikutnya data latih bertambah, sedangkan data validasi tetap 12 bulan terakhir.
- Kandidat lag dipilih dengan MAE validasi masa lalu, model dilatih ulang sampai origin, lalu memprediksi bulan berikutnya. Seed 42 dan konfigurasi lain tetap.
- Sebanyak 336 pelatihan dijalankan offline, dan proses dapat dilanjutkan dari checkpoint. Dua deret berjalan independen.

Metrik 42 bulan dilaporkan terpisah dari uji resmi 18 bulan karena cakupan waktu dan prosedur pembaruan model berbeda. Pengulangan beberapa seed tetap mengukur variasi pada konfigurasi resmi, bukan variasi seluruh rangkaian walk-forward.

**Uji signifikansi.** Uji [Diebold-Mariano](UJI_SIGNIFIKANSI.md) dengan koreksi Harvey-Leybourne-Newbold membandingkan galat NeuralProphet dan kedua pembanding pada uji 18 bulan dan walk-forward 42 bulan, tanpa pelatihan baru. Sebelum koreksi, hanya perbandingan terhadap aturan bulan sama tahun lalu yang signifikan pada α = 0,05: pada muat di kedua protokol, dan pada bongkar hanya di walk-forward. Setelah koreksi Holm atas 16 uji, hanya muat terhadap aturan bulan sama tahun lalu pada walk-forward 42 bulan yang tetap signifikan. Terhadap aturan bulan sebelumnya dan terhadap pembanding terbaik pada 18 bulan uji, tidak ada perbedaan yang signifikan ([ANALISIS_POST_HOC.md](ANALISIS_POST_HOC.md)).

**Diagnostik pelatihan** ([DIAGNOSTIK_PELATIHAN.md](DIAGNOSTIK_PELATIHAN.md)) menyajikan kurva loss model uji resmi dan sensitivitas epoch pada data validasi 2024 saja.
