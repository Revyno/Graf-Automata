"""
icc — Incremental Closeness Centrality toolkit.

Package Python yang mengimplementasikan ulang tiga teknik dari paper
Sarıyüce, Saule, Kaya & Çatalyürek (*Incremental closeness centrality in
distributed memory*, Parallel Computing 47, 2015):

  * Level-Based Work Filtering  (``icc.filters``)
  * Special-Vertex Utilization / BCD  (``icc.bcd``)
  * Identical Vertices  (``icc.filters``)

Dibangun di atas NetworkX sebagai ground truth. Lihat README untuk cara pakai.
"""

from .approx import LandmarkCC
from .exact import ExactCC, to_networkx_scale
from .incremental import IncrementalCC

__all__ = ["ExactCC", "IncrementalCC", "LandmarkCC", "to_networkx_scale"]
__version__ = "1.0.0"
