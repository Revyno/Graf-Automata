"""
Paket eksperimen E1–E6. Menyediakan util path & konfigurasi matplotlib bersama.

Struktur output (kontrak ke PRD-2, lihat PRD §9):
    outputs/tables/*.csv
    outputs/figures/*.png
    outputs/neo4j_import/*.csv
    outputs/console_log.txt
"""

from __future__ import annotations

import os
import sys

# pastikan root repo ada di sys.path agar `import icc` / `import datasets` jalan
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import matplotlib  # noqa: E402

matplotlib.use("Agg")  # backend non-interaktif untuk render PNG di server/Docker

OUTPUTS = os.path.join(_ROOT, "outputs")
TABLES = os.path.join(OUTPUTS, "tables")
FIGURES = os.path.join(OUTPUTS, "figures")
NEO4J = os.path.join(OUTPUTS, "neo4j_import")


def ensure_dirs() -> None:
    for d in (OUTPUTS, TABLES, FIGURES, NEO4J):
        os.makedirs(d, exist_ok=True)


def table_path(name: str) -> str:
    ensure_dirs()
    return os.path.join(TABLES, name)


def figure_path(name: str) -> str:
    ensure_dirs()
    return os.path.join(FIGURES, name)


def savefig(fig, name: str) -> str:
    """Simpan figure PNG 300 dpi, lebar aman untuk kolom Word (≤15 cm)."""
    path = figure_path(name)
    fig.savefig(path, dpi=300, bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig)
    return path
