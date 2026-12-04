"""Analisis post hoc dari artefak yang sudah dibekukan: koreksi Holm, rata-rata lima seed, dan ex-post Juli 2026.

Tidak ada model yang dilatih di sini, dan hasilnya tidak dipakai untuk memilih ulang
konfigurasi resmi. Holm dan lima seed dibaca dari artifacts/significance.json dan
artifacts/diagnostics.json; ex-post dari artifacts/report.json dan CSV sampai Juli 2026.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

from .data import THESIS_CUTOFF
from .modeling import _metrics
from .significance import BASELINES, LOSSES, PROTOCOLS, diebold_mariano

TARGETS = ("bongkar", "muat")
JULY = pd.Timestamp("2026-07-01")
BEST_BASELINE = {"bongkar": "same_month_last_year", "muat": "last_month"}


def holm_adjust(p_values: list[float]) -> list[float]:
    """Nilai p terkoreksi Holm (step-down), urutan keluaran sama dengan masukan."""
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, index in enumerate(order):
        running = max(running, min(1.0, (m - rank) * p_values[index]))
        adjusted[index] = running
    return adjusted


def build_holm(significance: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for target in TARGETS:
        for protocol in PROTOCOLS:
            for baseline in BASELINES:
                for loss in LOSSES:
                    item = significance["series"][target][protocol]["comparisons"][baseline][loss]
                    rows.append({"deret": target, "protokol": protocol, "pembanding": baseline, "loss": loss,
                                 "p_value": item["p_value"]})
    for row, adjusted in zip(rows, holm_adjust([row["p_value"] for row in rows]), strict=True):
        row["p_holm"] = adjusted
        row["signifikan_setelah_holm"] = adjusted < 0.05
    # Pengelompokan alternatif (Subbab 4.2.3): 8 uji per protokol, bukan 16 sekaligus.
    for protocol in PROTOCOLS:
        group = [row for row in rows if row["protokol"] == protocol]
        for row, adjusted in zip(group, holm_adjust([row["p_value"] for row in group]), strict=True):
            row["p_holm_per_protokol"] = adjusted
            row["signifikan_setelah_holm_per_protokol"] = adjusted < 0.05
    return rows


def build_ex_post(report: dict[str, Any], data_through_july: pd.DataFrame) -> list[dict[str, Any]]:
    """Satu titik ex-post: prediksi Juli 2026 (batas Juni) dan dua aturan pembanding vs aktual Juli."""
    indexed = data_through_july.set_index("ds")
    rows = []
    for target in TARGETS:
        if report["series"][target]["next_month"]["ds"] != f"{JULY:%Y-%m}":
            raise ValueError("Prediksi bulan berikutnya pada laporan bukan Juli 2026.")
        observed = float(indexed.loc[JULY, target])
        for method, forecast in (("neuralprophet", report["series"][target]["next_month"]["prediksi"]),
                                 ("last_month", float(indexed.loc[THESIS_CUTOFF, target])),
                                 ("same_month_last_year", float(indexed.loc[JULY - pd.DateOffset(months=12), target]))):
            rows.append({"deret": target, "metode": method, "aktual": observed, "prediksi": forecast,
                         "galat": forecast - observed, "galat_absolut_persen": abs(forecast - observed) / observed * 100})
    return rows


def build_seed_ensemble(diagnostics: dict[str, Any]) -> dict[str, Any]:
    result = {}
    for target in TARGETS:
        series = diagnostics["series"][target]
        runs = series["seed_runs"]
        months = [row["ds"] for row in runs[0]["predictions"]]
        for run in runs:
            if [row["ds"] for row in run["predictions"]] != months:
                raise ValueError("Bulan prediksi antarseed tidak sama.")
        ensemble = [sum(run["predictions"][i]["prediksi"] for run in runs) / len(runs) for i in range(len(months))]
        monthly = series["monthly"]
        if [row["ds"] for row in monthly] != months:
            raise ValueError("Bulan diagnostik dan prediksi seed tidak sama.")
        actual = [float(row["actual"]) for row in monthly]
        baseline = BEST_BASELINE[target]
        metrics = _metrics(pd.DataFrame({"aktual": actual, "prediksi": ensemble}))
        result[target] = {
            "seeds": [run["seed"] for run in runs],
            "metrics": metrics,
            "pembanding_terbaik": baseline,
            "dm_absolut_vs_pembanding_terbaik": diebold_mariano(actual, ensemble, [float(row[baseline]) for row in monthly],
                                                               loss="absolute"),
            "prediksi": [{"ds": ds, "aktual": a, "prediksi_rata_rata": p} for ds, a, p in zip(months, actual, ensemble, strict=True)],
        }
    return result
