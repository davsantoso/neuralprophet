# Riwayat proyek

Dokumen ini mencatat apa yang dikerjakan, diperiksa, dan ditemukan, diurutkan menurut tanggal. Rancangan penelitian ada di [PLAN_PROYEK.md](PLAN_PROYEK.md), dan cara deploy beserta status terkini ada di [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md). Rincian setiap kasus black-box ada di [PENGUJIAN_BLACK_BOX.md](PENGUJIAN_BLACK_BOX.md).

Hasil resmi penelitian (`artifacts/report.json`) tidak pernah berubah sejak eksperimen resmi dijalankan. Setiap entri di bawah hanya menambah fitur, analisis tambahan, atau pemeriksaan.

## Ringkasan

| Tanggal (2026) | Peristiwa | Kasus black-box / seluruh tes |
| --- | --- | ---: |
| 1 Oktober | Integrasi BPS Web API, tab Eksperimen, dan pemeriksaan daring pertama | 10 / 26 |
| Awal Oktober | Diagnostik penelitian: pembanding sederhana dan lima seed | – / 16 |
| 2 Oktober | Pengayaan: MASE, komponen, walk-forward 42 bulan | 14 / 35 |
| 16 Oktober | Perbaikan penolakan hash artefak akibat konversi akhir baris | 14 / 35 |
| 23 Oktober | Pemeriksaan browser daring: ZIP gagal dengan HTTP 500 | – |
| 29 Oktober | Tindak lanjut audit: format API BPS baru, uji Diebold-Mariano, CI | 18 / 52 |
| 13 November | Pemeriksaan browser daring (Tabel 4.17 naskah) | – |
| 26 November | Analisis post hoc: koreksi Holm dan rata-rata lima seed | 18 / 55 |
| 4 Desember | Penyelarasan dengan naskah skripsi revisi | 23 / 61 |

## Urutan pekerjaan yang direncanakan

Urutan ini disusun sebelum eksperimen resmi dan seluruhnya sudah dijalankan:

1. **Kunci dataset dan rancangan:** simpan versi 114 bulan, hasil pemeriksaan data, definisi metrik, serta konfigurasi yang akan diuji.
2. **Siapkan lingkungan model:** Python 3.12, dependensi terpasang, lalu catat versi paket yang benar-benar dipakai. Tabel hasil tidak diisi angka sementara.
3. **Jalankan eksperimen resmi:** pilih lag pada data validasi, latih ulang, hitung 18 hasil uji per deret, lalu buat prediksi Juli 2026 beserta artefak laporannya.
4. **Verifikasi hasil:** periksa jumlah baris, rumus metrik, tidak adanya kebocoran waktu, kewajaran prediksi, serta reproduksibilitas dengan seed dan data yang sama. Jika ada masalah, perbaiki implementasi lalu jalankan ulang semua hasil yang terdampak.
5. **Selesaikan dan uji aplikasi:** tampilkan hasil resmi dari artefak, uji respons API valid dan tidak valid, jalankan pelatihan interaktif, dan pastikan hasil skripsi tidak berubah.
6. **Deploy dan uji daring:** unggah versi terverifikasi ke GitHub, deploy ke Streamlit Community Cloud, lalu uji akses URL dan penggunaan sumber daya.
7. **Tulis dan cocokkan BAB I–V:** masukkan hanya angka hasil eksperimen terverifikasi, selaraskan tabel dan grafik aplikasi dengan naskah, lalu periksa sitasi, istilah, judul, dan simpulan.

## 1 Oktober 2026 — integrasi BPS Web API

Integrasi API, tampilan lima bandara, pelatihan dengan parameter pilihan, jejak eksperimen, dan pengujian lokal diimplementasikan pada commit `489152c`. Cara kerja integrasi ini dijelaskan di [RENCANA_INTEGRASI_BPS_API.md](RENCANA_INTEGRASI_BPS_API.md).

**Pemeriksaan lokal:**

| Alur | Hasil |
| --- | --- |
| Key lokal | `.streamlit/secrets.toml` dibetulkan menjadi TOML valid berisi key saja; berkas tetap diabaikan Git. |
| BPS Web API `var/2351`, tahun 2017–2026 | Respons OK: 575 baris = 5 bandara × 115 bulan sampai Juli 2026, dengan dua nilai kargo per baris. Label dan ID berasal dari metadata API. |
| Kesesuaian dengan arsip | Seluruh 575 kombinasi bandara-bulan dan kedua nilainya sama dengan 10 CSV lokal (0 perbedaan). Contoh: Soekarno Hatta Juni 2026 bongkar 9.612 dan muat 14.855 ton; Ngurah Rai-Bali Juli 2026 bongkar 1.521 dan muat 874 ton. |
| Tiga belas pengujian otomatis | Lulus pada Python 3.12, termasuk parser, pesan kesalahan tanpa key, pilihan Bali di UI, arsip tetap terlihat saat API gagal, hasil penelitian yang dibekukan, dan pelatihan ulang. |
| Pelatihan eksplorasi nyata | Data API Ngurah Rai-Bali, 60 bulan, bongkar, lag 3, 25 epoch, musiman tahunan aktif: prediksi Agustus 2026 bernilai hingga; pelatihan lokal 2,94 detik. |
| Hasil penelitian resmi | `artifacts/report.json` dan snapshot 114 bulan tidak berubah. |

Pada sandbox Windows, AppTest kadang menampilkan traceback pembersihan direktori sementara saat proses Python keluar, walaupun pengujian selesai dengan exit code 0. Ini berkaitan dengan izin direktori sementara sandbox lokal.

**Pemeriksaan daring:**
- Commit `489152c` diunggah ke `main`. Permintaan anonim dengan sesi cookie mengikuti pengalihan Streamlit dan berakhir pada HTTP 200. HTTP 200 hanya membuktikan halaman dasar dapat dijangkau, bukan bahwa widget dan data API berhasil dirender.
- Aksi widget di Cloud belum dapat diotomatisasi dari lingkungan pengembangan: browser computer use tidak tersedia, dan koneksi WebSocket Streamlit tidak dapat dibentuk dari jalur jaringan tersebut.
- Pengguna menyatakan `BPS_API_KEY` sudah disimpan di **Settings → Secrets**. Pengguna lalu membuka URL publik dan melaporkan status hijau data API sampai Juli 2026 serta pilihan Ngurah Rai-Bali di tab Data.
- Pengguna menjalankan eksperimen Ngurah Rai-Bali → Bongkar → 60 bulan → lag 3 → 25 epoch, dan prediksi Agustus 2026 muncul. Ini memverifikasi alur baca data dan satu pelatihan ringan dari sisi pengunjung.
- Saat itu belum diuji dari browser: unduhan CSV/JSON, seluruh kombinasi bandara dan parameter, dan 100 epoch pada CPU Cloud.
- Pengguna pernah melaporkan banner CPU throttle pada versi sebelumnya. Banner saja tidak menunjukkan penyebab, dan log Cloud saat kejadian tidak tersedia.

## Awal Oktober 2026 — diagnostik penelitian (tanggal pasti tidak tercatat)

- Sepuluh pelatihan offline (lima seed × dua deret) selesai pada Python 3.12. Seed 42 mereproduksi seluruh 18 prediksi uji resmi per deret dengan selisih maksimum **0 ton**.
- Pembanding bulan sebelumnya dan bulan sama tahun lalu dihitung hanya dari nilai yang mendahului tiap bulan uji.
- SHA-256 data di `artifacts/diagnostics.json` cocok dengan `artifacts/provenance.json`, dan `artifacts/report.json` tidak berubah.
- Enam belas pengujian otomatis lulus, termasuk pembatasan data latih seed sampai Desember 2024. Tab Diagnostik dengan lima bagian lulus AppTest saat API gagal.

## 2 Oktober 2026 — pengayaan penelitian

- Ditambahkan MASE, ACF galat uji, komponen tren/musiman/AR, bobot lag, kandidat changepoint, dan grafik sensitivitas lag. Kedua model interpretasi mereproduksi seluruh prediksi resmi dengan selisih maksimum 0 ton.
- Walk-forward tersarang selesai untuk 42 bulan per deret (Januari 2023–Juni 2026), dengan tiga kandidat lag dan pelatihan ulang di setiap origin. Setiap origin memakai 12 bulan validasi yang sudah berlalu; 336 pelatihan dijalankan offline. Checkpoint dan pemilihan lag berdasarkan masa lalu diuji otomatis.
- Seluruh **35 tes** lulus pada Python 3.12.13, termasuk **14 kasus black-box**. Audit provenance tetap cocok.
- Sepuluh PNG dan enam CSV penelitian diekspor dari artefak yang sudah diverifikasi.

## 16 Oktober 2026 — perbaikan hash artefak

Pengguna melaporkan tab Diagnostik di Cloud menolak artefak karena hash laporan tidak cocok.

- **Penyebab:** `core.autocrlf=true` mengubah laporan CRLF lokal menjadi LF di Git, sehingga SHA-256 di deployment berbeda walaupun isi JSON sama.
- **Perbaikan:** aturan `.gitattributes` kini mempertahankan byte laporan resmi dan CSV mentah. Laporan ditambahkan ulang dengan byte asli yang cocok dengan ketiga artefak tambahan dan manifest. Tidak ada pelatihan ulang atau perubahan angka.
- **Pemeriksaan:** salinan bersih dibuat dari Git index dengan `core.autocrlf=false`, tanpa secret lokal. Ketiga hash sumber cocok, isi JSON laporan sama dengan versi sebelumnya, dan 35 pengujian lulus. Pengujian antarmuka kini memakai key dummy untuk fixture agar tidak bergantung pada secret lokal.
- **Batas:** pemeriksaan ini memakai Python Windows dengan konfigurasi akhir baris seperti deployment. Ini bukan pengujian di browser Cloud atau runtime Linux.

## 23 Oktober 2026 — pemeriksaan browser daring

Pemeriksaan ini dicatat pada Tabel 4.17 naskah (Streamlit 1.57).

- Tab Data menampilkan data BPS sampai 2026-08.
- Unduhan ZIP grafik/tabel gagal dengan HTTP 500 untuk kedua deret, sedangkan semua unduhan CSV dan JSON berhasil. BB-20 dinyatakan gagal sebagian.

## 29 Oktober 2026 — tindak lanjut audit

**Format permintaan BPS Web API berubah.**
- Permintaan lama `th/117,126` kini ditolak BPS dengan HTTP 400. Aturan barunya: rentang memakai `:` dan daftar memakai `;`, dengan paling banyak tiga tahun per permintaan.
- Karena data masih tampil pada 23 Oktober, perubahan aturan BPS terjadi di antara 23 dan 29 Oktober. Selama itu tab Data dan Eksperimen versi daring kemungkinan jatuh ke arsip.
- Klien kini meminta `117:119`, `120:122`, `123:125`, dan `126`, lalu menggabungkannya.
- Pemeriksaan langsung dengan key lokal: 580 baris, 5 bandara, data sampai Agustus 2026, pembaruan BPS 2026-10-01. Seluruh 230 nilai Soekarno Hatta 2017-01–2026-07 identik dengan CSV arsip.
- Aplikasi dirender dengan API asli tanpa exception, dan kelima expander analisis tambahan tampil.

**Fitur dan deployment:**
- Uji Diebold-Mariano dan diagnostik pelatihan ditampilkan di tab Diagnostik.
- `requirements.txt` mengunci semua dependensi turunan ke `requirements-lock.txt` (`-c`).
- Di Linux x86_64, `torch` dipasang dari wheel CPU (`2.14.0+cpu`). Sebelumnya Cloud ikut menarik 18 paket CUDA/NVIDIA. Resolusi `uv` untuk Linux menghasilkan 72 paket tanpa CUDA, identik dengan lock file kecuali `colorama` (khusus Windows). Resolusi Windows identik dengan lock file, dan `.venv` lokal tidak berubah.
- Jika API gagal, aplikasi menunggu lima menit sebelum mencoba lagi.
- Pelatihan eksperimen menghapus folder `lightning_logs` miliknya setelah selesai.
- Devcontainer memakai Python 3.12 dan proteksi XSRF bawaan Streamlit.
- CI GitHub Actions ditambahkan.

**Hasil pengujian:**
- Windows: 49 tes lulus dan audit provenance cocok. Setelah tes validasi masukan dan tes isi ZIP ditambahkan, jumlahnya menjadi 52 dan semuanya lulus (18 kasus black-box). Angka ini yang dicatat pada Tabel 4.16 dan Lampiran B naskah.
- Simulasi CI di Ubuntu (WSL), Python 3.12, paket dari `requirements.txt`: 48 dari 49 tes lulus pada percobaan pertama. Tes yang gagal membandingkan p-value Diebold-Mariano secara persis, padahal pustaka matematika Linux berbeda di digit ke-16. Tes itu kini memakai toleransi relatif 1e-12 dan lulus di Linux.
- `test_provenance` lulus di Linux dengan `CI=true`. Hash CSV dan laporan cocok byte per byte pada checkout Linux; hanya versi Python/torch yang berbeda dari lingkungan penelitian.

**Penelusuran ZIP HTTP 500.** Probe membuka sesi Streamlit lewat WebSocket seperti browser, lalu mengunduh setiap URL media tombol:

| Lingkungan | Streamlit | Hasil ZIP |
| --- | --- | --- |
| Windows, lokal | 1.57.0 (versi lock 23 Oktober) | 200, 850.027 byte, ZIP valid berisi 12 berkas |
| Windows, lokal | 1.66.1 | 200, 850.027 byte |
| Linux (WSL Ubuntu), lokal | 1.66.1 | 200, 850.027 byte |

Endpoint media Streamlit mengembalikan 404, bukan 500, untuk berkas yang tidak ditemukan. Berkas unduhan juga mendapat masa tenggang satu siklus sebelum dihapus. Jadi HTTP 500 tidak berasal dari jalur kode yang dapat direproduksi. Dugaan terkuat adalah lapisan Cloud (proxy di depan aplikasi) atau kondisi sesaat di server Cloud. Probe langsung ke Cloud tidak dapat membentuk WebSocket dari luar browser karena proxy menolak handshake. Tidak ada perbaikan kode yang diklaim; tes isi ZIP ditambahkan sebagai pengaman.

## 13 November 2026 — pemeriksaan browser daring

Pemeriksaan ini dicatat pada Tabel 4.17 naskah.
- BB-11–BB-14 dan BB-20 lulus. BB-15 lulus sebagian karena dua pengguna serentak tidak diuji.
- Tab Data menampilkan data BPS sampai 2026-09, dengan parameter tahun per permintaan `117:119`, `120:122`, `123:125`, dan `126`.
- Satu pelatihan Kualanamu-Medan (117 bulan) berhasil dalam 12,4 detik (BB-12). Pelatihan terberat (117 bulan, lag 12, 100 epoch) selesai dalam 6,8 detik tanpa galat.
- ZIP kedua deret berhasil (HTTP 200, 12 berkas; bongkar 850.000 byte, muat 842.262 byte). HTTP 500 dari 23 Oktober tidak terulang, dan penyebabnya tetap tidak diketahui.

## 26 November 2026 — analisis post hoc

Ditambahkan koreksi Holm atas 16 uji Diebold-Mariano dan rata-rata prediksi lima seed. Tiga tes post hoc ditambahkan: 18 kasus black-box, 55 tes.

## 4 Desember 2026 — penyelarasan dengan naskah revisi

Perubahan:
- koreksi Holm per periode (8 uji) di `artifacts/posthoc.json`, serta [ANALISIS_POST_HOC.md](ANALISIS_POST_HOC.md) yang dibentuk dari artefak;
- tab Ringkasan menampilkan sumber data penelitian, status BPS Web API (Tabel 3.8 naskah), dan pengecekan ex-post Juli 2026;
- tab Data menampilkan statistik deskriptif sebelum grafik, sesuai wireframe Gambar 3.10;
- tab Diagnostik menampilkan p terkoreksi Holm pada tabel Diebold-Mariano dan rata-rata prediksi lima seed;
- kasus black-box BB-25–BB-29.

Hasil resmi, `report.json`, dan artefak lain tidak berubah. Pemeriksaan lokal:
- setelah BB-25–BB-27 dan tes dokumen `ANALISIS_POST_HOC.md`: 21 kasus black-box, 59 tes, lulus dalam 29,0 detik;
- setelah BB-28–BB-29: 23 kasus black-box, 61 tes, lulus dalam 30,2 detik tanpa kasus dilewati;
- audit provenance cocok untuk 10 CSV, 114 bulan, laporan model, dan versi lingkungan.

Pengguna menyatakan GitHub Actions `Tes` hijau dan log build Cloud tanpa paket `nvidia-*`. Peneliti melihatnya langsung di GitHub dan Streamlit Cloud; log tidak disimpan di repositori ini.

## Setelah 4 Desember 2026 — versi revisi tayang di Cloud

Versi 4 Desember diunggah ke `main`. Setelah itu Cloud menampilkan `TypeError` pada pemanggilan `render_research_extensions` (`app.py`, argumen `holm`). Kode di repositori sudah benar dan semua tes lulus. Penyebabnya, proses Cloud masih memakai modul `cargo_forecast/research_ui.py` versi lama yang sudah dimuat sebelum pembaruan. Penanganannya adalah **Manage app → Reboot app**.

Tampilan BB-25–BB-29 di browser Cloud belum diperiksa dan dicatat. Tangkapan layar Gambar 4.2, 4.3, dan 4.5–4.7 naskah perlu diperbarui setelah pemeriksaan itu.
