# Deployment dan status aplikasi daring

Dokumen ini menjelaskan cara aplikasi ditayangkan, cara memeriksanya, dan status pemeriksaan terakhir. Catatan bertanggal dari setiap pemeriksaan ada di [RIWAYAT_PROYEK.md](RIWAYAT_PROYEK.md).

## Konfigurasi deployment

| Komponen | Nilai |
| --- | --- |
| URL | https://prediksi-kargo-domestik.streamlit.app/ |
| Platform | Streamlit Community Cloud |
| Sumber | Repositori GitHub `davsantoso/neuralprophet`, branch `main`, entrypoint `app.py` |
| Python | 3.12 |
| Dependensi | `requirements.txt`, yang mengunci semua dependensi turunan ke `requirements-lock.txt` lewat baris `-c` |
| PyTorch | Di Linux x86_64 memakai wheel CPU resmi PyTorch (`torch 2.14.0+cpu`), sehingga Cloud tidak menarik paket CUDA/NVIDIA. Platform lain memakai `torch==2.14.0` dari PyPI. |
| Secret | `BPS_API_KEY` di **Settings → Secrets**, berisi key saja (bukan URL endpoint) |

Cloud memasang ulang aplikasi setiap kali ada push ke `main`. GitHub Actions ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)) menjalankan seluruh tes di Linux dan Python 3.12 pada setiap push ke `main` dan setiap pull request.

## Langkah menerbitkan perubahan

1. Jalankan pemeriksaan lokal dari akar proyek:
   ```powershell
   .venv\Scripts\python.exe -m unittest discover -s tests -v
   .venv\Scripts\python.exe audit_provenance.py
   ```
2. Commit lalu push ke `main`.
3. Pastikan GitHub Actions `Tes` hijau dan log build Cloud tidak memuat paket `nvidia-*`.
4. Buka URL publik dan periksa kelima tab. Kasus manual yang perlu diulang ada di bagian "Pemeriksaan manual di browser daring" pada [PENGUJIAN_BLACK_BOX.md](PENGUJIAN_BLACK_BOX.md).
5. Jika Cloud menampilkan `TypeError` atau `ImportError` yang tidak muncul pada tes lokal, buka **Manage app → Reboot app**. Proses Cloud bisa masih memakai modul `cargo_forecast` versi lama setelah pembaruan.

Catat untuk setiap pemeriksaan manual: tanggal dan jam, URL atau versi commit, browser dan perangkat, bulan terakhir data BPS, pelaksana, hasil aktual, status, dan nama berkas bukti.

## Hal yang perlu diketahui tentang Community Cloud

- Aplikasi tidak bergantung pada laptop lokal setelah deploy.
- [Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) menidurkan aplikasi yang tidak dikunjungi selama 12 jam. Pengunjung berikutnya dapat membangunkannya.
- Aplikasi yang melewati batas CPU atau memori dapat diperlambat. Pelatihan NeuralProphet memerlukan sumber daya lebih besar daripada membaca hasil tersimpan. Karena itu, aplikasi hanya menjalankan satu pekerjaan pelatihan untuk semua pengunjung, dengan satu thread CPU.
- Banner CPU throttle saja tidak menunjukkan penyebab. Jika muncul, catat durasi pelatihan dan periksa Cloud logs saat itu.
- Jika satu pelatihan ringan tetap terkena pembatasan, pindahkan pekerjaan pelatihan ke layanan komputasi terpisah, sementara tampilan data dan hasil penelitian tetap di Streamlit. Jika aplikasi harus selalu aktif tanpa jeda, pindahkan ke hosting berbayar.
- Tanpa key atau saat API gagal, hasil penelitian tetap terbaca dan pelatihan dengan data terbaru dinonaktifkan.

## Status saat ini

| Aspek | Status | Pemeriksaan terakhir |
| --- | --- | --- |
| Akses publik tanpa akun | Lulus (BB-11) | 13 November 2026 |
| Data BPS langsung, lima bandara | Lulus; data sampai 2026-09 (BB-11) | 13 November 2026 |
| Pelatihan interaktif satu bulan setelah data terakhir | Lulus (BB-12) | 13 November 2026 |
| Unduhan CSV/JSON | Lulus (BB-13) | 13 November 2026 |
| Diagnostik dan unduhan ZIP | Lulus (BB-14, BB-20) | 13 November 2026 |
| Pelatihan terberat (117 bulan, lag 12, 100 epoch) | Selesai dalam 6,8 detik tanpa galat | 13 November 2026 |
| Dua pengguna serentak | Belum diuji (BB-15 lulus sebagian) | – |
| GitHub Actions dan build Cloud | Hijau menurut pengguna | 4 Desember 2026 |
| Tampilan versi 4 Desember (BB-25–BB-29) | Sudah di `main`; belum diperiksa dan dicatat di browser Cloud | – |

Setelah tampilan versi 4 Desember diperiksa, perbarui tabel di atas dan tangkapan layar Gambar 4.2, 4.3, dan 4.5–4.7 naskah.

Penyebab kegagalan ZIP HTTP 500 pada 23 Oktober 2026 tidak diketahui. Kegagalan itu tidak dapat direproduksi secara lokal dan tidak terulang pada 13 November 2026; rinciannya ada di [RIWAYAT_PROYEK.md](RIWAYAT_PROYEK.md).
