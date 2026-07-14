"""
icc.metrics — metrik validasi & perbandingan.

Semua fungsi menerima dua dict {node: nilai} (atau array sejajar) dan
menyelaraskan berdasarkan key yang sama sebelum menghitung.
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def _align(a, b):
    """Selaraskan dua dict/array menjadi dua np.array paralel."""
    if isinstance(a, dict) and isinstance(b, dict):
        keys = [k for k in a.keys() if k in b]
        return (np.array([a[k] for k in keys], dtype=float),
                np.array([b[k] for k in keys], dtype=float))
    return np.asarray(a, dtype=float), np.asarray(b, dtype=float)


def pearson(a, b) -> float:
    x, y = _align(a, b)
    if len(x) < 2 or np.std(x) == 0 or np.std(y) == 0:
        return float("nan")
    return float(stats.pearsonr(x, y).statistic)


def spearman(a, b) -> float:
    x, y = _align(a, b)
    if len(x) < 2:
        return float("nan")
    return float(stats.spearmanr(x, y).statistic)


def mape(a, b) -> float:
    """Mean Absolute Percentage Error (%) — a = estimasi, b = nilai acuan."""
    x, y = _align(a, b)
    mask = y != 0
    if not mask.any():
        return float("nan")
    return float(np.mean(np.abs((x[mask] - y[mask]) / y[mask])) * 100.0)


def max_abs_diff(a, b) -> float:
    x, y = _align(a, b)
    if len(x) == 0:
        return 0.0
    return float(np.max(np.abs(x - y)))


def speedup(t_full, t_incr) -> float:
    return float(t_full / t_incr) if t_incr > 0 else float("nan")


def topk_overlap(a, b, k: int = 10) -> float:
    """Kecocokan (Jaccard-style) top-k antara dua ranking. Range [0, 1]."""
    def topk(d):
        return set(sorted(d, key=lambda x: d[x], reverse=True)[:k])
    ta, tb = topk(a), topk(b)
    if not ta and not tb:
        return 1.0
    return len(ta & tb) / len(ta | tb)


def wilcoxon(a, b):
    """Uji Wilcoxon signed-rank berpasangan. Return (statistic, pvalue)."""
    x, y = _align(a, b)
    diff = x - y
    if np.count_nonzero(diff) < 1:
        return float("nan"), float("nan")
    res = stats.wilcoxon(x, y)
    return float(res.statistic), float(res.pvalue)


def mannwhitney(a, b):
    """Uji Mann–Whitney U (dua sampel independen). Return (statistic, pvalue)."""
    x = np.asarray(a, dtype=float)
    y = np.asarray(b, dtype=float)
    res = stats.mannwhitneyu(x, y, alternative="greater")
    return float(res.statistic), float(res.pvalue)
