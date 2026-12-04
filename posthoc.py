"""Membentuk artifacts/posthoc.json dan ANALISIS_POST_HOC.md dari artefak yang sudah ada; tanpa pelatihan."""

import hashlib
import json
from pathlib import Path

from cargo_forecast.posthoc import BEST_BASELINE, build_holm, build_seed_ensemble
from cargo_forecast.significance import LOSS_LABELS, PROTOCOLS
from cargo_forecast.walkforward import atomic_json
from significance import LABELS, METHODS, fmt

ROOT = Path(__file__).resolve().parent
PROTOCOL_N = {"test_18": 18, "walk_forward_42": 42}
LOSS_SHORT = {"absolute": "absolut", "squared": "kuadrat"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def yes_no(flag: bool) -> str:
    return "Ya" if flag else "Tidak"


def document_lines(posthoc: dict) -> list[str]:
    """ANALISIS_POST_HOC.md; tests/test_documents.py memastikan berkas sama dengan keluaran fungsi ini."""
    lines = ["# Analisis post hoc: koreksi Holm dan rata-rata lima seed", "",
             "Analisis ini dihitung **setelah evaluasi** dari nilai p dan prediksi yang sudah tersimpan. Tidak ada model yang dilatih, dan hasilnya tidak memilih ulang konfigurasi resmi. Seed 42 tetap hasil utama.", "",
             "## Koreksi Holm atas uji Diebold-Mariano", "",
             f"Sebanyak {posthoc['holm']['jumlah_uji']} uji = 2 deret × 2 pembanding × 2 loss × 2 periode (uji resmi 18 bulan dan walk-forward 42 bulan). "
             "Koreksi Holm mengendalikan peluang paling sedikit satu kesimpulan signifikan yang keliru (*family-wise error rate*) dan tetap sah untuk uji yang saling bergantung. "
             f"Kolom *per periode* memakai pengelompokan alternatif: {posthoc['holm']['jumlah_uji_per_protokol']} uji untuk setiap periode secara terpisah. α = 0,05.", "",
             "| Deret | Pembanding | n | Loss | p | p Holm (16 uji) | Signifikan (16 uji) | p Holm per periode (8 uji) | Signifikan (per periode) |",
             "| --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- |"]
    for row in posthoc["holm"]["uji"]:
        lines.append(f"| {LABELS[row['deret']]} | {METHODS[row['pembanding']]} | {PROTOCOL_N[row['protokol']]} | {LOSS_LABELS[row['loss']]} | "
                     f"{fmt(row['p_value'], 4)} | {fmt(row['p_holm'], 3)} | {yes_no(row['signifikan_setelah_holm'])} | "
                     f"{fmt(row['p_holm_per_protokol'], 3)} | {yes_no(row['signifikan_setelah_holm_per_protokol'])} |")
    significant = [f"{LABELS[r['deret']].lower()} terhadap {METHODS[r['pembanding']].lower()} pada {PROTOCOLS[r['protokol']].lower()} (loss {LOSS_SHORT[r['loss']]})"
                   for r in posthoc["holm"]["uji"] if r["signifikan_setelah_holm"]]
    best = [r for r in posthoc["holm"]["uji"] if r["protokol"] == "test_18" and r["pembanding"] == BEST_BASELINE[r["deret"]]]
    best_note = ("tidak terdapat bukti perbedaan pada kedua cara pengelompokan"
                 if not any(r["signifikan_setelah_holm"] or r["signifikan_setelah_holm_per_protokol"] for r in best)
                 else "terdapat perbandingan yang signifikan; lihat tabel")
    lines += ["", "Setelah koreksi 16 uji, perbandingan yang tetap signifikan: " + ("; ".join(significant) if significant else "tidak ada") + ". "
              f"Terhadap pembanding terbaik pada 18 bulan uji, {best_note}.", "",
              "## Rata-rata prediksi lima seed", "",
              "Prediksi kelima seed (lookback resmi tetap) dirata-ratakan per bulan uji, lalu dibandingkan dengan pembanding sederhana terbaik menggunakan uji Diebold-Mariano loss absolut.", "",
              "| Deret | Seed | MAE (ton) | RMSE (ton) | MAPE (%) | Pembanding terbaik | Rata-rata selisih loss (ton) | DM* | p |",
              "| --- | --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |"]
    for target, item in posthoc["rata_rata_lima_seed"].items():
        dm, metrics = item["dm_absolut_vs_pembanding_terbaik"], item["metrics"]
        lines.append(f"| {LABELS[target]} | {', '.join(str(seed) for seed in item['seeds'])} | {fmt(metrics['MAE'])} | {fmt(metrics['RMSE'])} | "
                     f"{fmt(metrics['MAPE'])} | {METHODS[item['pembanding_terbaik']]} | {fmt(dm['mean_loss_difference'])} | {fmt(dm['dm_hln'], 3)} | {fmt(dm['p_value'], 3)} |")
    for target, item in posthoc["rata_rata_lima_seed"].items():
        dm = item["dm_absolut_vs_pembanding_terbaik"]
        side = "lebih rendah" if dm["mean_loss_difference"] < 0 else "tidak lebih rendah"
        result = "tidak signifikan" if dm["p_value"] >= 0.05 else "signifikan"
        lines += ["", f"{LABELS[target]}: MAE rata-rata lima seed {side} daripada {METHODS[item['pembanding_terbaik']].lower()}; selisihnya {result} (p = {fmt(dm['p_value'], 3)})."]
    lines += ["", "Dengan demikian, analisis ini dibaca sebagai pemeriksaan kestabilan kesimpulan, bukan pengganti hasil seed 42.", "",
              "## Sumber", "",
              f"SHA-256 `artifacts/significance.json`: `{posthoc['source']['significance_sha256']}`. "
              f"SHA-256 `artifacts/diagnostics.json`: `{posthoc['source']['diagnostics_sha256']}`. "
              "Jalankan ulang dengan `python posthoc.py`; hasil lengkap ada di `artifacts/posthoc.json`.", ""]
    return lines


def main():
    sig_path, diag_path = ROOT / "artifacts/significance.json", ROOT / "artifacts/diagnostics.json"
    significance = json.loads(sig_path.read_text(encoding="utf-8"))
    diagnostics = json.loads(diag_path.read_text(encoding="utf-8"))
    result = {
        "schema_version": 1,
        "kind": "analisis_post_hoc_bukan_pengganti_hasil_resmi",
        "source": {"significance_sha256": sha(sig_path), "diagnostics_sha256": sha(diag_path)},
        "holm": {"jumlah_uji": 16, "jumlah_uji_per_protokol": 8, "alpha": 0.05, "uji": build_holm(significance)},
        "rata_rata_lima_seed": build_seed_ensemble(diagnostics),
        "catatan": "Dihitung setelah evaluasi dari prediksi dan nilai p yang tersimpan. Seed 42 tetap hasil utama.",
    }
    atomic_json(ROOT / "artifacts/posthoc.json", result)
    (ROOT / "ANALISIS_POST_HOC.md").write_text("\n".join(document_lines(result)), encoding="utf-8")
    for row in result["holm"]["uji"]:
        print(f"{row['deret']:8} {row['protokol']:16} {row['pembanding']:21} {row['loss']:9} p={row['p_value']:.4f} "
              f"holm={row['p_holm']:.4f} per_protokol={row['p_holm_per_protokol']:.4f}")
    for target, item in result["rata_rata_lima_seed"].items():
        print(target, round(item["metrics"]["MAE"], 2), "p =", round(item["dm_absolut_vs_pembanding_terbaik"]["p_value"], 3))
    print("Tersimpan: artifacts/posthoc.json, ANALISIS_POST_HOC.md")


if __name__ == "__main__":
    main()
