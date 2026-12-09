# Integrasi BPS Web API dan eksperimen interaktif

Dokumen ini menjelaskan cara aplikasi mengambil data langsung dari BPS Web API dan cara tab Eksperimen melatih model dari data tersebut. Nama berkas dipertahankan karena dirujuk naskah; isinya kini menggambarkan implementasi yang berjalan. Kronologi pembuatan dan pemeriksaannya ada di [RIWAYAT_PROYEK.md](RIWAYAT_PROYEK.md).

## Batas yang tidak berubah

Data API hanya dipakai di tab **Data** dan **Eksperimen**. Eksperimen resmi skripsi tetap memakai arsip CSV Januari 2017–Juni 2026 (114 bulan) kategori Soekarno Hatta-Jakarta, pembagian 84/12/18, lag terpilih dari data validasi, metrik uji MAE/RMSE/MAPE, dan `artifacts/report.json`. Data API yang lebih baru atau sudah direvisi tidak menimpa angka tersebut. Hasil untuk bandara lain dan konfigurasi pilihan pengguna diberi label **eksperimen**, bukan hasil penelitian.

## Alur data

```mermaid
flowchart LR
    K["BPS_API_KEY<br/>(Secrets / variabel lingkungan)"] --> F["fetch_bps_cargo<br/>empat permintaan per tiga tahun"]
    F --> M["merge_bps_payloads<br/>metadata harus identik"]
    M --> P["parse_bps_response<br/>validasi dan normalisasi"]
    P --> C["cache enam jam<br/>(st.cache_data)"]
    C --> D["Tab Data"]
    C --> E["Tab Eksperimen<br/>satu pelatihan per klik"]
    P -- gagal --> A["Arsip penelitian berlabel<br/>coba lagi setelah lima menit"]
```

Kode berada di [`cargo_forecast/bps_api.py`](cargo_forecast/bps_api.py) (klien dan parser) dan [`app.py`](app.py) (cache, tampilan, dan pelatihan).

## Permintaan ke BPS

- **Endpoint:** `https://webapi.bps.go.id/v1/api/list/model/data/lang/ind/domain/0000/var/2351/th/{tahun}/key/{KEY}`. Menurut [dokumentasi BPS](https://webapi.bps.go.id/documentation/), `model/data` mengembalikan metadata `var`, `turvar`, `vervar`, `tahun`, `turtahun`, dan `datacontent`. `domain/0000` adalah domain pusat, dan ID tahun 117 berarti 2017.
- **Format tahun:** sejak akhir Oktober 2026, BPS hanya menerima paling banyak tiga tahun per permintaan, dengan `:` untuk rentang dan `;` untuk daftar. Aplikasi meminta `117:119`, `120:122`, `123:125`, lalu `126` (2026). Daftar ini dibentuk otomatis sampai tahun berjalan. Keempat respons digabung setelah metadata `var`, `turvar`, `vervar`, dan `turtahun` dipastikan identik.
- **Ketahanan:** setiap permintaan memakai timeout 25 detik, ukuran respons paling besar 2 MB, dan paling banyak tiga percobaan untuk galat jaringan, HTTP 429, dan HTTP 5xx. HTTP 401/403 langsung dilaporkan sebagai akses ditolak.
- **Keamanan key:** key dibaca dari variabel lingkungan `BPS_API_KEY` atau Streamlit Secrets, dan harus alfanumerik. URL yang memuat key tidak pernah ditulis ke pesan galat, log, antarmuka, atau berkas unduhan. Jejak eksperimen hanya menyimpan URL tanpa key.

## Validasi respons

Parser menolak respons dengan pesan yang aman bila:
- status bukan `OK`, variabel bukan 2351 (angkutan udara), atau satuan bukan ton;
- label jenis kargo "dibongkar" dan "dimuat" tidak ditemukan tepat satu kali;
- kategori bandara bernama tidak berjumlah lima (`TOTAL` dan `Bandara Lainnya` dikeluarkan);
- label bulan tidak lengkap, tahun di luar rentang, nilai bukan angka atau tidak positif, pasangan bongkar/muat tidak lengkap, atau ada bulan duplikat;
- deret salah satu bandara bolong di tengah.

Nama bandara diambil dari metadata API, bukan dari daftar yang diketik ulang. Hasil normalisasi berbentuk tabel `ds,bandara,bongkar,muat` dalam ton per bulan.

Bulan yang baru terbit untuk sebagian bandara tidak membuat respons ditolak. Bulan itu ditahan, disebutkan di tab Data, dan batas data tetap bulan terakhir yang lengkap untuk kelima bandara.

## Cache dan kegagalan

- Respons yang valid disimpan selama enam jam. Mengganti bandara, deret, atau rentang tahun tidak memanggil BPS ulang.
- Jika API gagal, kegagalan itu disimpan untuk semua pengunjung. Aplikasi baru mencoba lagi paling cepat lima menit kemudian, sehingga setiap klik tidak tertahan oleh percobaan ulang yang lambat.
- Saat API gagal, tab Ringkasan dan Data menampilkan alasannya. Tab Data menampilkan arsip penelitian dengan label yang jelas, dan tombol pelatihan di tab Eksperimen tidak tersedia. Dengan begitu, arsip tidak dikira data terkini.

## Tab Data

Pengguna memilih salah satu dari lima bandara utama, deret bongkar atau muat, dan rentang tahun. Urutan tampilan mengikuti wireframe Gambar 3.10 naskah: statistik deskriptif, grafik deret, tabel data bulanan, lalu tombol unduh CSV. Waktu pengambilan, bulan terakhir tersedia, dan parameter tahun per permintaan ditampilkan.

## Tab Eksperimen

| Pilihan | Nilai |
| --- | --- |
| Bandara | Lima bandara utama dari metadata API |
| Target | Bongkar atau muat |
| "Riwayat pelatihan" | Semua data, 84 bulan terakhir, atau 60 bulan terakhir |
| "Lookback (bulan)" (lag) | 3, 6, atau 12 |
| "Epoch" | 25, 50, atau 100 |
| "Musiman tahunan" | Aktif atau nonaktif |

Nilai tetap: learning rate 0,01, seed 42, tren aktif, model univariat, dan horizon satu bulan (`n_forecasts=1`). Pengguna tidak perlu mengunggah CSV. Nilai bawaan adalah pilihan aplikasi, bukan konfigurasi yang diklaim optimal untuk semua bandara.

Aturan pelatihan:
- Data eksperimen minimal 60 bulan lengkap.
- Pelatihan hanya berjalan saat tombol **Latih model dan prediksi satu bulan** ditekan. Mengubah pilihan saja tidak memulai pelatihan.
- Satu pekerjaan pelatihan untuk seluruh aplikasi, satu bandara dan satu target per klik, dengan satu thread CPU. Jika pelatihan lain sedang berjalan, pengguna diminta mencoba lagi.
- Kombinasi bandara, target, data (SHA-256), dan parameter yang sama tidak dilatih ulang dalam satu sesi; tombolnya dinonaktifkan.
- Hasil dari konfigurasi lain tidak ditampilkan sebagai hasil konfigurasi yang sedang dipilih.
- Model tidak disimpan setelah prediksi. Folder `lightning_logs` miliknya dihapus setelah pelatihan selesai.
- Jika pelatihan gagal, pesan umum ditampilkan tanpa rincian galat internal.

Eksperimen satu kali pelatihan **tidak menghasilkan MAE, RMSE, atau MAPE uji baru**, dan antarmuka menyatakannya. Metrik pada tab Evaluasi model hanya berlaku untuk dua deret penelitian Soekarno Hatta-Jakarta.

## Jejak setiap hasil eksperimen

Setiap hasil dapat diunduh sebagai `jejak_eksperimen_bps.json`. Isinya: jenis hasil, URL sumber tanpa key, parameter tahun API, waktu pengambilan API, tanggal pembaruan BPS, waktu hasil, bandara, target, satuan, bulan awal dan akhir, jumlah observasi, SHA-256 data, parameter, versi `neuralprophet`/`torch`/`streamlit`, durasi pelatihan, serta bulan dan nilai prediksi. Hasil hanya disimpan di sesi pengguna, paling banyak 10 hasil, dan tidak memerlukan database. Data dan hasil penelitian resmi tidak berubah.

## Pengujian

- **Parser dan klien** ([`tests/test_bps_api.py`](tests/test_bps_api.py)): pemetaan bandara, target, dan bulan dari respons contoh; penolakan bulan atau target yang hilang; bulan parsial yang ditahan; deret bolong sebelum bulan terakhir; batas tiga tahun per permintaan; penggabungan respons dan penolakan metadata yang bertentangan; serta key yang tidak muncul di pesan galat.
- **Kesesuaian sumber:** nilai API dibandingkan dengan arsip CSV. Pada 1 Oktober 2026, 575 nilai bandara-bulan untuk kelima bandara sampai Juli 2026 identik. Pada 29 Oktober 2026, 230 nilai Soekarno Hatta-Jakarta Januari 2017–Juli 2026 identik. Jika kelak BPS merevisi nilai, selisihnya dicatat sebagai revisi sumber; API tidak dipaksa mengikuti arsip.
- **Alur pengguna:** kasus black-box E01–E05 di [PENGUJIAN_BLACK_BOX.md](PENGUJIAN_BLACK_BOX.md).
- **Daring:** BB-11–BB-15 di browser Cloud; status terakhir ada di [PENGUJIAN_DEPLOYMENT.md](PENGUJIAN_DEPLOYMENT.md).

## Kemungkinan pengembangan

- Learning rate dapat dijadikan pilihan lanjutan setelah kestabilannya diuji.
- Pengujian historis per konfigurasi pengguna (dengan metrik uji sendiri) adalah pekerjaan dan biaya komputasi terpisah.
- Jika pelatihan tidak layak di Community Cloud, pekerjaan pelatihan dapat dipindahkan ke layanan komputasi terpisah, sementara tampilan data dan hasil penelitian tetap di Streamlit.
