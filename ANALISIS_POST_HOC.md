# Analisis post hoc: koreksi Holm dan rata-rata lima seed

Analisis ini dihitung **setelah evaluasi** dari nilai p dan prediksi yang sudah tersimpan. Tidak ada model yang dilatih, dan hasilnya tidak memilih ulang konfigurasi resmi. Seed 42 tetap hasil utama.

## Koreksi Holm atas uji Diebold-Mariano

Sebanyak 16 uji = 2 deret × 2 pembanding × 2 loss × 2 periode (uji resmi 18 bulan dan walk-forward 42 bulan). Koreksi Holm mengendalikan peluang paling sedikit satu kesimpulan signifikan yang keliru (*family-wise error rate*) dan tetap sah untuk uji yang saling bergantung. Kolom *per periode* memakai pengelompokan alternatif: 8 uji untuk setiap periode secara terpisah. α = 0,05.

| Deret | Pembanding | n | Loss | p | p Holm (16 uji) | Signifikan (16 uji) | p Holm per periode (8 uji) | Signifikan (per periode) |
| --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- |
| Bongkar | Bulan sebelumnya | 18 | Absolut (selaras MAE) | 0,3892 | 1,000 | Tidak | 1,000 | Tidak |
| Bongkar | Bulan sebelumnya | 18 | Kuadrat (selaras RMSE) | 0,4202 | 1,000 | Tidak | 1,000 | Tidak |
| Bongkar | Bulan sama tahun lalu | 18 | Absolut (selaras MAE) | 0,6759 | 1,000 | Tidak | 1,000 | Tidak |
| Bongkar | Bulan sama tahun lalu | 18 | Kuadrat (selaras RMSE) | 0,8163 | 1,000 | Tidak | 1,000 | Tidak |
| Bongkar | Bulan sebelumnya | 42 | Absolut (selaras MAE) | 0,4099 | 1,000 | Tidak | 1,000 | Tidak |
| Bongkar | Bulan sebelumnya | 42 | Kuadrat (selaras RMSE) | 0,5064 | 1,000 | Tidak | 1,000 | Tidak |
| Bongkar | Bulan sama tahun lalu | 42 | Absolut (selaras MAE) | 0,0041 | 0,057 | Tidak | 0,025 | Ya |
| Bongkar | Bulan sama tahun lalu | 42 | Kuadrat (selaras RMSE) | 0,0288 | 0,317 | Tidak | 0,144 | Tidak |
| Muat | Bulan sebelumnya | 18 | Absolut (selaras MAE) | 0,7774 | 1,000 | Tidak | 1,000 | Tidak |
| Muat | Bulan sebelumnya | 18 | Kuadrat (selaras RMSE) | 0,9477 | 1,000 | Tidak | 1,000 | Tidak |
| Muat | Bulan sama tahun lalu | 18 | Absolut (selaras MAE) | 0,0097 | 0,126 | Tidak | 0,077 | Tidak |
| Muat | Bulan sama tahun lalu | 18 | Kuadrat (selaras RMSE) | 0,0119 | 0,142 | Tidak | 0,083 | Tidak |
| Muat | Bulan sebelumnya | 42 | Absolut (selaras MAE) | 0,3683 | 1,000 | Tidak | 1,000 | Tidak |
| Muat | Bulan sebelumnya | 42 | Kuadrat (selaras RMSE) | 0,7659 | 1,000 | Tidak | 1,000 | Tidak |
| Muat | Bulan sama tahun lalu | 42 | Absolut (selaras MAE) | 0,0001 | 0,001 | Ya | 0,001 | Ya |
| Muat | Bulan sama tahun lalu | 42 | Kuadrat (selaras RMSE) | 0,0002 | 0,003 | Ya | 0,002 | Ya |

Setelah koreksi 16 uji, perbandingan yang tetap signifikan: muat terhadap bulan sama tahun lalu pada walk-forward 42 bulan (loss absolut); muat terhadap bulan sama tahun lalu pada walk-forward 42 bulan (loss kuadrat). Terhadap pembanding terbaik pada 18 bulan uji, tidak terdapat bukti perbedaan pada kedua cara pengelompokan.

## Rata-rata prediksi lima seed

Prediksi kelima seed (lookback resmi tetap) dirata-ratakan per bulan uji, lalu dibandingkan dengan pembanding sederhana terbaik menggunakan uji Diebold-Mariano loss absolut.

| Deret | Seed | MAE (ton) | RMSE (ton) | MAPE (%) | Pembanding terbaik | Rata-rata selisih loss (ton) | DM* | p |
| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| Bongkar | 7, 21, 42, 123, 2026 | 1.085,42 | 1.402,44 | 12,75 | Bulan sama tahun lalu | -16,47 | -0,076 | 0,940 |
| Muat | 7, 21, 42, 123, 2026 | 1.188,98 | 1.414,47 | 6,68 | Bulan sebelumnya | -41,08 | -0,150 | 0,882 |

Bongkar: MAE rata-rata lima seed lebih rendah daripada bulan sama tahun lalu; selisihnya tidak signifikan (p = 0,940).

Muat: MAE rata-rata lima seed lebih rendah daripada bulan sebelumnya; selisihnya tidak signifikan (p = 0,882).

Dengan demikian, analisis ini dibaca sebagai pemeriksaan kestabilan kesimpulan, bukan pengganti hasil seed 42.

## Sumber

SHA-256 `artifacts/significance.json`: `1f417bf285db0b05d0f34aa2cc8b9a37c0107389985d8ddc7dd9a7c81ee8859e`. SHA-256 `artifacts/diagnostics.json`: `1f2eddc0042226faa6e2227cc4978fae1d290e7b2ce67fefdab8e140d1996d94`. Jalankan ulang dengan `python posthoc.py`; hasil lengkap ada di `artifacts/posthoc.json`.
