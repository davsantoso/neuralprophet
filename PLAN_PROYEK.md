# Rencana lengkap proyek skripsi

**Judul final:** IMPLEMENTASI *NEURALPROPHET* UNTUK PREDIKSI VOLUME BONGKAR DAN MUAT KARGO UDARA DOMESTIK

Dokumen ini menjadi acuan penelitian, implementasi model, pengembangan aplikasi web, dan penulisan laporan. Keputusan inti di bawah mengikuti ringkasan skripsi yang diberikan. Hal yang belum selesai ditandai pada bagian **Status proyek**.

## 1. Keputusan yang sudah tetap

| Aspek | Keputusan |
| --- | --- |
| Fokus | Implementasi dan evaluasi NeuralProphet dengan pemilihan jumlah lag autoregresi, tanpa perbandingan dengan algoritma lain. Dua aturan prediksi sederhana (nilai bulan sebelumnya dan bulan yang sama tahun sebelumnya) hanya dipakai sebagai tolok ukur. |
| Data utama | Data bulanan publik BPS, Januari 2017–Juni 2026, tepat 114 observasi per deret. |
| Kategori pada tabel BPS | **Soekarno Hatta-Jakarta**, dipakai sebagai label data di batasan dan metodologi; penelitian tidak dinyatakan sebagai studi kasus atau penilaian institusi. |
| Target | Volume **bongkar** dan volume **muat** kargo udara domestik, masing-masing dalam ton/bulan. |
| Bentuk model | Dua model univariat independen; tidak saling memakai deret lain sebagai regressor. |
| Horizon | Satu bulan ke depan (`n_forecasts=1`). |
| Komponen | Tren, musiman tahunan, dan autoregresi. |
| Pemilihan konfigurasi | Lookback (`n_lags`) dipilih dari hasil validasi kronologis, secara terpisah untuk bongkar dan muat. |
| Evaluasi akhir | MAE, RMSE, dan MAPE pada data uji yang tidak dipakai memilih konfigurasi. |
| Evaluasi tambahan | Pembanding sederhana, uji Diebold-Mariano (koreksi Harvey-Leybourne-Newbold) dengan koreksi Holm, lima seed, MASE, walk-forward 42 bulan, kurva loss, dan ex-post Juli 2026. Tidak satu pun dipakai memilih ulang konfigurasi. |
| Produk | Aplikasi web Streamlit lima tab sebagai media penyajian hasil, bukan sistem resmi bandara; dikembangkan dengan metode Waterfall. |

**Batas data penting:** berkas 2026 yang tersedia sudah berisi Juli. Juli 2026 dikeluarkan dari dataset penelitian agar tetap 114 bulan. Juli hanya dapat digunakan sebagai data tambahan pada fitur eksperimen, terpisah dari hasil resmi skripsi.

## 2. Arah BAB I dan klaim ilmiah

### Fenomena dan urgensi

Latar belakang dimulai dari dinamika kargo udara global berdasarkan [publikasi bulanan IATA](https://www.iata.org/en/publications/economics/economics-library/?EconomicsL2=147&Ordering=DateDesc&Search=&page=1), lalu mengerucut pada data kargo udara domestik Indonesia dari [tabel publik BPS](https://www.bps.go.id/id/statistics-table/2/MjM1MSMy/bongkar-muat-barang-angkutan-udara-dalam-negeri-di-5-bandara-utama.html). Untuk fenomena nasional, gunakan baris **TOTAL** BPS; untuk deret yang dimodelkan, gunakan label kategori yang ditetapkan di bagian data. Ukuran IATA (cargo tonne-kilometers/CTK) dan ukuran BPS (ton/bulan) berbeda; keduanya dipakai sebagai konteks pada tingkat yang berbeda, bukan dibandingkan angkanya secara langsung.

Urgensi penelitian adalah kebutuhan memperkirakan volume bulan berikutnya untuk persiapan kapasitas. Kesalahan estimasi ke bawah dan ke atas sama-sama dapat memengaruhi perencanaan. Karena itu, hasil prediksi selalu disertai ukuran kesalahan hasil pengujian. Narasi tidak menyatakan bahwa institusi tertentu belum optimal atau gagal merencanakan kapasitas.

### Deskripsi awal dua deret

Data 114 bulan telah menghasilkan angka berikut (`python audit_data.py`):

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

**Sumber data sekunder:** unduhan CSV dari tabel statistik BPS yang sudah ada dalam folder `data/`. Snapshot berkas lokal dipakai agar eksperimen dapat direproduksi walaupun tabel web diperbarui. [Web API BPS](https://webapi.bps.go.id/documentation/) dapat dipertimbangkan sebagai fitur pembaruan pada masa depan; layanan itu memerlukan key/token dan tidak diperlukan untuk menjalankan penelitian inti.

Alur pengolahan:

1. Baca CSV tahunan 2017–2026 tanpa mengubah berkas mentah.
2. Ambil tepat satu baris berlabel **Soekarno Hatta-Jakarta** per tahun.
3. Ambil 12 kolom bulanan untuk barang yang dibongkar dan 12 kolom bulanan untuk barang yang dimuat. Abaikan total tahunan dan kategori bandara lain sebagai target.
4. Susun tabel kerja `ds,bongkar,muat`, dengan `ds` tanggal pertama setiap bulan dan nilai dalam ton.
5. Potong pada Juni 2026 dan periksa jumlah 114, kelengkapan bulan, duplikasi, nilai kosong, serta nilai tidak positif. Jika ada koreksi sumber BPS di kemudian hari, dokumentasikan versi data sebelum menjalankan ulang seluruh eksperimen.
6. Simpan dua tampilan input model: `ds,y` untuk bongkar dan `ds,y` untuk muat. Semua transformasi atau normalisasi internal NeuralProphet dipelajari dari bagian data yang sedang dilatih, bukan dari bagian validasi atau uji.

Data ekstrem, termasuk perubahan pada masa pandemi, tidak dihapus otomatis. Jika ada nilai yang tampak janggal, cocokkan dengan sumber BPS dan jelaskan hasil pemeriksaannya.

## 4. Eksplorasi dan analisis deskriptif

Untuk setiap deret, sajikan grafik bulanan 2017–Juni 2026, minimum, maksimum, rata-rata, serta perubahan absolut bulan ke bulan dalam ton dan persen. Tandai batas train, validasi, dan uji pada grafik atau tabel. Uraian hanya mendeskripsikan hal yang tampak pada data; penjelasan sebab perubahan memerlukan sumber pendukung.

Hasil bagian ini dipakai untuk memperkuat latar belakang dan membantu membaca kesalahan prediksi pada periode uji. Statistik deskriptif tidak dipakai untuk memilih lookback setelah melihat hasil uji.

## 5. Rancangan eksperimen NeuralProphet

### Pembagian kronologis

| Bagian | Rentang | Jumlah | Peran |
| --- | --- | ---: | --- |
| Train | Januari 2017–Desember 2023 | 84 bulan | Melatih kandidat model. |
| Validasi | Januari–Desember 2024 | 12 bulan | Memilih lookback dari hasil prediksi satu langkah. |
| Uji | Januari 2025–Juni 2026 | 18 bulan | Mengukur kinerja akhir satu kali setelah konfigurasi dipilih. |

Pembagian ini menjaga urutan waktu dan menyediakan satu siklus tahunan penuh pada validasi, serta 18 bulan pada uji. Keterbatasannya tetap dicatat: dataset total relatif pendek untuk model musiman dan hanya menyediakan satu blok validasi serta satu blok uji.

### Konfigurasi dan pemilihan

- Bangun **dua model NeuralProphet independen**, masing-masing dengan tren, `yearly_seasonality=True`, autoregresi, `n_forecasts=1`, dan tanpa regressor silang.
- Kandidat `n_lags`: **3, 6, dan 12 bulan**. Gunakan konfigurasi lain yang sama untuk setiap kandidat: seed 42, 100 epoch, dan learning rate 0,01. Catat juga versi paket yang dipakai.
- Latih kandidat hanya pada Januari 2017–Desember 2023. Prediksi setiap bulan pada 2024 memakai nilai aktual yang sudah tersedia sampai bulan sebelumnya. Pilih kandidat dengan **MAE validasi paling rendah** untuk masing-masing target; jika seri, pilih lookback lebih kecil.
- Setelah pilihan ditetapkan, latih ulang model terpilih pada train + validasi (Januari 2017–Desember 2024), lalu evaluasi pada 18 bulan uji. Tidak ada pemilihan ulang berdasarkan hasil uji.
- Untuk prediksi satu bulan setelah titik akhir data (Juli 2026), latih ulang model terpilih pada seluruh 114 bulan hingga Juni 2026. Prediksi dari posisi Juni tersebut disajikan terpisah dari metrik uji; nilai aktual Juli yang sudah tersedia tidak masuk ke proses pelatihannya.

### Arti prediksi satu langkah pada validasi dan uji

Pada bulan target *t*, model menggunakan tanggal *t* serta nilai aktual deret sampai *t−1* untuk komponen autoregresi. Bobot model tidak dilatih ulang tiap bulan selama blok validasi atau uji. Metode ini merepresentasikan penggunaan aplikasi ketika angka bulan sebelumnya sudah tersedia sebelum memprediksi bulan berikutnya. Tidak boleh memakai nilai aktual bulan *t* atau bulan setelahnya sebagai input prediksi untuk *t*.

### Metrik dan keluaran

Hitung metrik pada **18 pasang aktual dan prediksi uji per deret**:

- **MAE:** rata-rata nilai absolut `|aktual − prediksi|` dalam ton.
- **RMSE:** akar rata-rata kuadrat kesalahan dalam ton; lebih peka terhadap kesalahan besar.
- **MAPE:** rata-rata `|aktual − prediksi| / aktual × 100%`. Semua nilai aktual pada dataset saat ini positif, sehingga penyebutnya valid.

Simpan juga tabel bulanan aktual dan prediksi, grafik keduanya, konfigurasi terpilih, hasil tiap kandidat validasi, dan tanggal cakupan. Angka pada laporan model disimpan dengan presisi penuh; tampilan aplikasi boleh membulatkan ton untuk kemudahan baca. Tidak ada target akurasi yang dijanjikan sebelum eksperimen berjalan.

### Kriteria keberhasilan

Pertama, model harus menghasilkan prediksi satu langkah untuk seluruh 18 bulan uji pada kedua deret. Kedua, galat model dibandingkan dengan aturan pembanding sederhana pada bulan uji yang sama. NeuralProphet dinyatakan lebih akurat hanya bila galatnya lebih kecil **dan** selisihnya signifikan menurut uji Diebold-Mariano pada α = 0,05, dengan memperhatikan koreksi Holm. Jika tidak signifikan, kinerja model dan pembanding dinyatakan belum dapat dibedakan. Tidak ada ambang MAPE karena tidak ada ambang akurasi operasional untuk objek ini. Untuk aplikasi, keberhasilan dinilai dari kelulusan kasus pengujian fungsional.

## 6. Rancangan aplikasi web

Aplikasi memakai **Python + Streamlit** dengan lima tab:

1. **Ringkasan:** cakupan 114 bulan, sumber data penelitian dan status BPS Web API, grafik dua deret dengan penanda Maret 2020, prediksi Juli 2026 dari model yang dilatih sampai Juni 2026, MAE dan MAPE uji, serta pengecekan ex-post Juli 2026.
2. **Data:** data langsung BPS untuk lima bandara utama, pilihan deret dan rentang tahun, lalu statistik deskriptif, grafik, tabel bulanan, dan unduhan CSV (urutan Gambar 3.10). Jika API gagal, arsip penelitian diberi label jelas.
3. **Evaluasi model:** tanggal split, kandidat lookback beserta MAE validasi, konfigurasi terpilih, MAE/RMSE/MAPE uji, grafik dan tabel aktual versus prediksi, serta unduhan laporan eksperimen.
4. **Diagnostik penelitian:** galat bertanda, pembanding sederhana, galat terbesar, lima seed dan rata-rata prediksinya, MASE, komponen, walk-forward 42 bulan, uji Diebold-Mariano dengan p Holm, kurva loss, serta unduhan JSON dan ZIP. Semua dibaca dari artefak dengan pemeriksaan hash.
5. **Eksperimen:** pengguna memilih salah satu dari lima bandara utama, bongkar atau muat, panjang riwayat, lookback, epoch, dan musiman tahunan. Data diperoleh dari API BPS tanpa unggah CSV. Satu deret dilatih per klik untuk prediksi satu bulan; hasil serta jejak parameter hanya tersimpan di sesi dan diberi label **eksperimen**, sehingga tidak mengganti hasil skripsi 114 bulan.

Pelatihan tidak dijalankan setiap kali pengunjung membuka halaman atau mengubah pilihan grafik. Hasil penelitian yang sudah dihitung disimpan sebagai artefak dan dibaca aplikasi. Eksperimen resmi yang memerlukan sepuluh pelatihan hanya dijalankan lewat CLI, bukan dari web. Respons API diperiksa dimensi, urutan bulan, kekosongan, dan nilai positif; hasil API disimpan sementara dalam cache enam jam. Aplikasi hanya menerima satu pekerjaan pelatihan pada satu waktu.

## 7. Arsitektur dan penayangan online

Alur penelitian: **CSV BPS → validasi dan tabel bulanan 114 bulan → dua eksperimen NeuralProphet → laporan hasil → aplikasi Streamlit**. Alur eksplorasi: **BPS Web API → validasi dan cache → pilihan bandara/parameter → satu pelatihan NeuralProphet → prediksi dan jejak eksperimen sesi**. Alur kedua tidak menulis ulang laporan penelitian.

Target awal adalah [Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy) dari repositori GitHub dengan Python 3.12 dan daftar dependensi proyek. Setelah deploy, aplikasi dapat diakses lewat URL tanpa komputer lokal menyala. [Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) menidurkan aplikasi setelah 12 jam tanpa kunjungan dan memiliki batas sumber daya; fitur pelatihan ulang harus diuji pada layanan tersebut. Jika kebutuhan akhir benar-benar server aktif tanpa jeda atau pelatihan melebihi sumber daya gratis, pindahkan aplikasi yang sama ke hosting berbayar yang sesuai.

Kunci API BPS dibaca dari secret platform atau variabel lingkungan. Kunci tidak disimpan di kode maupun repositori. Tanpa API, hasil penelitian tetap terbaca dan pelatihan data terbaru dinonaktifkan.

## 8. Tahapan Waterfall dan hasil tiap tahap

Mengikuti Tabel 3.5 naskah:

| Tahap | Luaran dalam penelitian | Bukti di repositori |
| --- | --- | --- |
| Analisis kebutuhan | Pisahkan keluaran inti dua target dari eksplorasi API dan pelatihan. | Kebutuhan F01–F04, E01–E05 dan batas nonfungsional di README. |
| Perancangan | Alur data berbasis berkas, UML, antarmuka lima tab, serta kontrak artefak. | Bagian 3–7 dokumen ini; struktur `data/`, `cargo_forecast/`, `artifacts/`. |
| Implementasi dan unit | Modul Python untuk data, model, provenance, pembaca hasil, dan antarmuka Streamlit. | `cargo_forecast/*.py`, `app.py`, tes unit di `tests/`. |
| Integrasi dan sistem | Pemeriksaan kesesuaian report/data/analisis tambahan dan kasus black-box lokal. | `audit_provenance.py`, [PENGUJIAN_BLACK_BOX.md](PENGUJIAN_BLACK_BOX.md). |
| Operasi dan pemeliharaan | Menjalankan aplikasi, memantau sumber data eksternal, memperbaiki gangguan, dan menguji ulang. | Perbaikan format permintaan BPS Web API (Oktober 2026), [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md). |

Waterfall digunakan untuk **pengembangan aplikasi web**. Pemilihan lookback berdasarkan validasi adalah bagian dari rancangan eksperimen penelitian, bukan pergantian metode pengembangan perangkat lunak.

## 9. Susunan laporan skripsi

| Bab | Isi yang harus konsisten dengan proyek |
| --- | --- |
| BAB 1 – Pendahuluan | Fenomena IATA dan BPS, urgensi prediksi beserta ukuran kesalahannya, pembatasan masalah, dua rumusan masalah, tujuan dan manfaat, serta sistematika penulisan. |
| BAB 2 – Tinjauan Pustaka | Deret waktu dan peramalan, praproses, pembelajaran mesin dan jaringan saraf, autoregresi, NeuralProphet beserta komponennya, pembagian data menurut waktu, metrik evaluasi, pembanding sederhana, MASE, uji Diebold-Mariano, teori aplikasi web (Streamlit, API, Git, deployment), Waterfall, UML, flowchart, pengujian perangkat lunak, penelitian terdahulu, dan kerangka berpikir. |
| BAB 3 – Analisis dan Perancangan | Rekayasa kebutuhan (F01–F04, E01–E05), konfigurasi tetap NeuralProphet, tahapan Waterfall, perancangan proses (kebocoran data, split 84/12/18, pelatihan ulang, prediksi Juli, analisis tambahan), arsitektur, berkas hasil, UML, rancangan antarmuka, serta skenario evaluasi S1–S9 dan pengujian fungsional. |
| BAB 4 – Implementasi dan Pengujian | Data dan lingkungan, alur model, tampilan lima tab, pemilihan lag, uji resmi 18 bulan, pembanding dan uji Diebold-Mariano dengan koreksi Holm, analisis tambahan, prediksi dan ex-post Juli 2026, hasil black-box, serta pembahasan dan keterbatasan. |
| BAB 5 – Penutup | Simpulan atas kedua rumusan masalah dan saran. Tidak menyimpulkan akurasi atau manfaat institusional yang belum didukung pengujian. |

## 10. Urutan pekerjaan sampai selesai

1. **Kunci dataset dan rancangan:** simpan versi 114 bulan, hasil pemeriksaan data, definisi metrik, serta konfigurasi yang akan diuji. Bagian ini pada dasarnya sudah siap dan perlu ditinjau sebelum eksperimen final.
2. **Siapkan lingkungan model yang kompatibel:** Python 3.12, dependensi terpasang, lalu catat versi paket yang benar-benar digunakan. Jangan mengisi tabel hasil dengan angka sementara.
3. **Jalankan eksperimen resmi:** pilih lookback pada validasi, latih ulang, hitung 18 hasil uji per deret, dan hasilkan prediksi Juli 2026 beserta artefak laporan yang dapat diperiksa.
4. **Verifikasi hasil:** periksa jumlah baris, rumus metrik, tidak adanya kebocoran waktu, kewajaran prediksi, serta reproduksibilitas dengan seed dan data yang sama. Perbaiki implementasi jika pemeriksaan menemukan masalah, lalu jalankan ulang seluruh hasil yang terdampak.
5. **Selesaikan dan uji aplikasi:** tampilkan hasil resmi dari artefak, uji respons API valid/tidak valid, jalankan pelatihan interaktif, serta periksa bahwa hasil skripsi tidak berubah.
6. **Deploy dan uji daring:** unggah versi yang sudah diverifikasi ke repositori GitHub, deploy ke Streamlit Community Cloud, uji akses URL dan penggunaan sumber daya. Pilih host lain jika syarat selalu aktif atau pelatihan ulang tidak terpenuhi.
7. **Tulis dan cocokkan BAB I–V:** masukkan hanya angka hasil eksperimen terverifikasi, selaraskan tabel/grafik aplikasi dengan naskah, periksa sitasi, istilah, judul, serta simpulan akhir.

## 11. Pemeriksaan sebelum hasil dinyatakan final

- Dataset inti tepat 114 bulan, dua target lengkap, rentang akhir Juni 2026; Juli tidak masuk train, validasi, uji, atau pemilihan lookback.
- Tiap model hanya menerima deret targetnya sendiri; komponen tren, musiman tahunan, dan autoregresi aktif.
- Hasil validasi dihitung pada 12 bulan 2024; pilihan lookback dicatat per deret.
- Hasil uji dihitung pada tepat 18 bulan yang belum digunakan untuk memilih konfigurasi, dengan input hanya dari masa lalu pada setiap prediksi.
- MAE, RMSE, MAPE dihitung dari pasangan aktual/prediksi yang sama; tabel hasil dapat diaudit ulang.
- Aplikasi menampilkan sumber, satuan ton, periode, konfigurasi, dan perbedaan antara hasil skripsi dan eksperimen pengguna.
- Respons API yang salah ditolak dengan pesan aman; pelatihan interaktif tidak mengubah artefak penelitian.
- Aplikasi terbuka melalui URL online, grafik dan tabel terbaca, serta kebutuhan memori pelatihan ulang diuji pada host yang dipilih.
- Naskah konsisten memakai frasa **“bongkar dan muat”**, termasuk sampul dan lembar pengesahan; nama kategori BPS tetap hanya pada batasan/metodologi/data.

## 12. Status proyek saat rencana ini ditulis

**Sudah disiapkan dan diuji secara lokal:** pembaca CSV penelitian, parser Web API BPS, statistik deskriptif, dua eksperimen resmi NeuralProphet, laporan `artifacts/report.json`, serta aplikasi Streamlit. API mengembalikan 575 baris untuk lima bandara sampai Juli 2026; seluruh 575 baris dan dua deretnya cocok dengan CSV arsip saat diperiksa pada 1 Oktober 2026. Uji otomatis mencakup data, parser, UI, metrik, batas prediksi, dan pelatihan ulang. Pelatihan nyata satu deret Ngurah Rai-Bali dari API juga berhasil.

**Sudah diunggah:** kode, data sumber, dan hasil eksperimen tersedia di [repositori GitHub](https://github.com/davsantoso/neuralprophet) pada branch `main`. Lingkungan lokal Python 3.12 dan dependensi sudah tersedia. Hasil metrik dan prediksi yang sudah dihitung tercantum di [HASIL_EKSPERIMEN.md](HASIL_EKSPERIMEN.md).

**Sudah dideploy:** aplikasi berada di [prediksi-kargo-domestik.streamlit.app](https://prediksi-kargo-domestik.streamlit.app/). Pemeriksaan lokal, perbaikan pembatasan pekerjaan CPU, serta jejak data dan laporan dicatat di [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md) dan [JEJAK_PENELITIAN.md](JEJAK_PENELITIAN.md).

**Sudah diverifikasi daring:** permintaan anonim dengan sesi cookie mencapai halaman aplikasi dengan HTTP 200 di URL publik. Pengguna mengonfirmasi data API tampil dan satu pelatihan ringan Ngurah Rai-Bali menghasilkan prediksi Agustus 2026 di browser publik. **Belum terukur di Cloud:** pilihan pelatihan paling berat, durasi server secara rinci, serta Cloud logs saat peringatan CPU. Rinciannya ada di [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md).

**Pembaruan 29 Oktober 2026:** hasil audit menyeluruh telah ditindaklanjuti.

- BPS Web API kini menolak format rentang tahun lama dengan HTTP 400. Aturan barunya: maksimal tiga tahun per permintaan, rentang memakai `:`. Klien API diperbaiki dan diperiksa langsung: 580 baris sampai Agustus 2026, dan seluruh nilai Soekarno Hatta 2017-01–2026-07 masih identik dengan arsip CSV.
- Uji Diebold-Mariano dan diagnostik pelatihan kini tampil di tab Diagnostik.
- Linux memakai torch CPU, dan dependensi Cloud dikunci ke lock file.
- CI GitHub Actions ditambahkan.

Hasil resmi tidak berubah.

**Pemeriksaan daring 13 November 2026 (Tabel 4.17 naskah):** BB-11–BB-14 dan BB-20 lulus, sedangkan BB-15 lulus sebagian karena dua pengguna serentak tidak diuji. Tab Data menampilkan data BPS sampai 2026-09. Unduhan ZIP kedua deret berhasil, sehingga kegagalan HTTP 500 pada 23 Oktober tidak terulang. Rinciannya ada di [PENGUJIAN_BLACK_BOX.md](PENGUJIAN_BLACK_BOX.md).

**Pembaruan 26 November 2026:** analisis post hoc ditambahkan (koreksi Holm atas 16 uji DM dan rata-rata prediksi lima seed).

**Pembaruan 4 Desember 2026:** proyek diselaraskan dengan naskah skripsi revisi. Perubahannya:
- koreksi Holm per periode (8 uji) dan [ANALISIS_POST_HOC.md](ANALISIS_POST_HOC.md);
- tampilan ex-post Juli 2026 di tab Ringkasan;
- p Holm di tabel DM dan rata-rata lima seed di tab Diagnostik;
- status sumber pada tab Ringkasan (Tabel 3.8) dan urutan tab Data sesuai wireframe (Gambar 3.10);
- kasus black-box BB-25–BB-29.

Pengguna menyatakan GitHub Actions dan build Cloud hijau. Versi 4 Desember belum diterbitkan ke `main` di GitHub, sehingga tampilannya belum diuji di Cloud. Tangkapan layar Gambar 4.2, 4.3, dan 4.5–4.7 naskah perlu diperbarui setelah versi ini tayang.

## 13. Analisis tambahan setelah eksperimen resmi

Tahap pengayaan berikutnya dijelaskan di bagian 14.

Tab **Diagnostik penelitian** dan [DIAGNOSTIK_PENELITIAN.md](DIAGNOSTIK_PENELITIAN.md) menambahkan: (1) galat bertanda dan tiga bulan dengan galat terbesar; (2) tolok ukur bulan sebelumnya dan bulan sama tahun lalu pada 18 bulan uji yang identik; (3) uji lima seed dengan lookback resmi tetap. Semua dihitung dari snapshot 114 bulan. Hasil ini memberi konteks terhadap MAE/RMSE/MAPE NeuralProphet dan tidak dipakai memilih ulang konfigurasi berdasarkan data uji. Artefak `artifacts/diagnostics.json` menyimpan prediksi per bulan dan sidik jari laporan resmi.

## 14. Pengayaan analisis

Hasil resmi tetap dibekukan. [PENGAYAAN_PENELITIAN.md](PENGAYAAN_PENELITIAN.md) menguraikan MASE pada 18 bulan uji, sensitivitas MAE validasi terhadap lag 3/6/12, ACF galat uji lag 1–3, serta komponen model yang dilatih sampai Desember 2024. AR bersifat linear (`ar_layers=[]`); `n_changepoints=10`, 100 epoch, dan learning rate 0,01 tetap. Grid arsitektur dan parameter tambahan tidak dijalankan; tidak ada klaim bahwa semua hyperparameter telah dioptimalkan.

Penanda Maret 2020 pada grafik mengacu pada pernyataan WHO dan hanya menjadi konteks waktu. Tidak ada dummy pandemi, penghapusan data pandemi, atau penetapan pandemi sebagai penyebab kesalahan uji 2025–2026. Lokasi changepoint adalah kandidat otomatis; bobot AR dan perubahan tren tidak dianggap bukti kausal.

Backtest nested walk-forward tambahan memprediksi Januari 2023–Juni 2026, 42 bulan per deret. Origin pertama Desember 2022: train dalam Januari 2017–Desember 2021 (60 bulan), validasi dalam Januari–Desember 2022 (12 bulan). Pada setiap origin berikutnya train bertambah; validasi tetap 12 bulan terakhir. Kandidat lag dipilih dengan MAE validasi masa lalu, model dilatih ulang sampai origin, lalu memprediksi bulan berikutnya. Seed 42 dan konfigurasi lain tetap. Sebanyak 336 fit dijalankan offline dan hasil dapat dilanjutkan dari checkpoint. Dua deret berjalan independen.

Uji [Diebold-Mariano](UJI_SIGNIFIKANSI.md) dengan koreksi Harvey-Leybourne-Newbold membandingkan galat NeuralProphet dan kedua tolok ukur pada uji 18 bulan dan walk-forward 42 bulan, tanpa pelatihan baru. Sebelum koreksi, hanya perbandingan terhadap aturan bulan sama tahun lalu yang signifikan pada α = 0,05: pada muat di kedua protokol, dan pada bongkar hanya di walk-forward. Setelah koreksi Holm atas 16 uji, hanya muat terhadap aturan bulan sama tahun lalu pada walk-forward 42 bulan yang tetap signifikan. Terhadap aturan bulan sebelumnya dan terhadap pembanding terbaik pada 18 bulan uji, tidak ada perbedaan yang signifikan ([ANALISIS_POST_HOC.md](ANALISIS_POST_HOC.md)). [Diagnostik pelatihan](DIAGNOSTIK_PELATIHAN.md) menyajikan kurva loss model uji resmi dan sensitivitas epoch pada validasi 2024 saja. Keduanya analisis tambahan yang tidak memilih ulang konfigurasi.

Metrik 42 bulan dilaporkan terpisah dari uji resmi 18 bulan karena cakupan waktu dan prosedur pembaruan model berbeda. Uji beberapa seed tetap mengukur variasi pada konfigurasi resmi, bukan variasi seluruh rangkaian walk-forward. Aplikasi hanya membaca artefak tambahan, sehingga membuka tab Diagnostik tidak memicu pelatihan.

