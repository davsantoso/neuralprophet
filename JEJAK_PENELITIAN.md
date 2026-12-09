# Jejak penelitian dan reproduksi hasil

## Snapshot data

Sumber adalah [tabel statistik BPS tentang bongkar dan muat barang angkutan udara dalam negeri di lima bandara utama](https://www.bps.go.id/id/statistics-table/2/MjM1MSMy/bongkar-muat-barang-angkutan-udara-dalam-negeri-di-5-bandara-utama.html). Penelitian memakai baris berlabel **Soekarno Hatta-Jakarta**, satuan ton per bulan. Sepuluh CSV tahunan di `data/` disimpan sebagai snapshot eksperimen resmi. Aplikasi memanggil API BPS untuk tampilan data terkini dan eksperimen pengguna; respons itu tidak mengganti snapshot maupun laporan resmi.

Tanggal pengunduhan awal CSV tidak tercatat, sehingga tidak dinyatakan sebagai tanggal yang pasti. Sidik jari SHA-256 setiap CSV mentah dicatat di [`artifacts/provenance.json`](artifacts/provenance.json). Berkas 2026 memuat Juli, tetapi dataset penelitian dipotong pada **Juni 2026**: tepat 114 bulan dari Januari 2017. Data setelah batas ini hanya dapat digunakan dalam eksperimen pengguna yang dipisahkan dari hasil resmi.

## Rantai hasil

Sidik jari laporan resmi dan CSV mentah dihitung dari byte berkas. `.gitattributes` menonaktifkan konversi akhir baris Git untuk `artifacts/report.json` dan `data/*.csv`, sehingga checkout Windows dan Linux mempertahankan byte yang sama. Perubahan CRLF menjadi LF saja akan menghasilkan hash berbeda meskipun angka JSON sama; jangan mengatasi penolakan artefak dengan menonaktifkan pemeriksaan hash.

`audit_provenance.py` membaca ulang CSV, membentuk tabel kanonis `ds,bongkar,muat`, mencatat SHA-256 tabel 114 bulan dan `artifacts/report.json`, memeriksa 18 aktual uji per deret terhadap CSV, serta mencatat versi Python dan paket utama. Manifest juga menyimpan pembagian data, kandidat dan pilihan lag, seed, epoch, learning rate, serta horizon prediksi. Ini memungkinkan pemeriksa mendeteksi bila sumber, hasil, atau lingkungan berubah.

Artefak tambahan [`artifacts/diagnostics.json`](artifacts/diagnostics.json) mencatat SHA-256 snapshot kanonis dan laporan resmi, galat bulanan, dua aturan prediksi sederhana pada 18 bulan uji, serta lima hasil pelatihan per deret dengan seed berbeda. Lag 6 dan 3 bulan tetap mengikuti validasi resmi seed 42. `python diagnose.py` menghitungnya ulang secara offline; artefak resmi `artifacts/report.json` tidak ditulis ulang.

Jalankan dalam lingkungan Python 3.12 yang digunakan untuk eksperimen:

```powershell
python audit_provenance.py
python -m unittest discover -s tests -v
```

Jika BPS merevisi data atau eksperimen resmi sengaja dijalankan ulang, periksa perbedaannya terlebih dahulu, jalankan `python train.py`, lalu `python export_results.py` dan `python audit_provenance.py --write`. Perubahan hasil harus dijelaskan di naskah; jangan mengganti laporan lama secara diam-diam. Perbedaan versi paket dapat mengubah angka pelatihan walaupun seed tetap sama.

## Batas interpretasi

Artefak `artifacts/enrichment.json` menyimpan MASE, ACF galat uji, komponen tren/musiman/AR, bobot lag, dan lokasi kandidat changepoint. Model interpretasi dilatih sampai Desember 2024 dan wajib mereproduksi 18 prediksi resmi dalam toleransi 0,00001 ton. MASE memakai 95 selisih dari 96 bulan data latih + validasi tersebut, tanpa memasukkan nilai uji ke skala penyebut.

`artifacts/walk_forward.json` mencatat 42 origin per deret dengan validasi dalam 12 bulan yang mendahului target. Tiga kandidat lag dituning pada tiap origin, lalu model terpilih dilatih ulang sampai origin. Checkpoint di `.tmp/` tidak menjadi artefak hasil akhir. Kedua artefak tambahan memuat hash data dan laporan resmi; aplikasi menolak menampilkan analisis jika hash berbeda. `python export_enrichment.py` menghasilkan naskah, grafik PNG, dan tabel CSV dari artefak yang cocok.

`artifacts/significance.json` (uji Diebold-Mariano) dan `artifacts/training_diagnostics.json` (kurva loss dan sensitivitas epoch) juga memuat hash data dan laporan resmi. Tab Diagnostik menolaknya bila hash berbeda. `artifacts/posthoc.json` (koreksi Holm dan rata-rata lima seed) menyimpan SHA-256 byte `significance.json` dan `diagnostics.json`. Tab Diagnostik dan tes membandingkan hash itu sebelum memakai isinya. `tests/test_documents.py` memastikan `HASIL_EKSPERIMEN.md` dan `DIAGNOSTIK_PENELITIAN.md` yang di-commit sama persis dengan keluaran generatornya, sehingga angka atau kalimat perbandingan di dokumen tidak tertinggal dari artefak.

Pemeriksaan API 1 Oktober 2026: 575 nilai bandara-bulan untuk lima bandara sampai Juli 2026 identik dengan CSV arsip. Pemeriksaan API 29 Oktober 2026: seluruh 230 nilai Soekarno Hatta-Jakarta Januari 2017–Juli 2026 dari BPS Web API identik dengan snapshot CSV. Tidak ada revisi sumber pada rentang tersebut. Tanggal ini dapat dicatat sebagai tanggal verifikasi data, karena tanggal unduh CSV awal tidak tercatat.

Metrik uji berasal dari Januari 2025–Juni 2026, 18 prediksi satu bulan ke depan per deret, dengan nilai aktual bulan sebelumnya tersedia sebagai riwayat. Prediksi Juli 2026 dibuat dari data hingga Juni 2026; adanya angka aktual Juli dalam snapshot tidak menjadikannya data latih atau uji resmi. Klaim penelitian dibatasi pada kategori dan periode tersebut.
