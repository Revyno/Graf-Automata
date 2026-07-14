"""
icc.incremental — IncrementalCC (deliverable utama).

Strategi update saat edge (u, v) berubah:

1. **Level-Based Work Filtering** (Teorema 2.1): tentukan affectation zone
   ``A = { s : |d(s,u) − d(s,v)| > 1 }`` lewat 2 BFS. Hanya simpul di A yang
   berpotensi berubah cc-nya — sisanya *dijamin* tetap (di-skip).
2. **Identical-Vertices dedup** (opsional, default ON): dalam A, simpul dengan
   tetangga identik punya cc identik → cukup 1 SSSP per kelas, sisanya disalin.
3. **BCD narrowing** (opsional, default OFF): batasi A ke biconnected component
   yang memuat (u, v); dokumentasi/riset — lihat ``icc.bcd``.

Kebenaran: karena Teorema 2.1 menjamin simpul di luar A tidak berubah, dan
simpul identik memang bernilai sama, hasil ``IncrementalCC`` **persis** sama
dengan ``ExactCC`` yang dihitung ulang dari nol (divalidasi pada tests & E1).

Fallback (PRD §12): bila |A| > ``fallback_ratio`` · N, lakukan full recompute
(mencegah kasus graf padat / komponen pecah menjadi lebih lambat dari baseline).
"""

from __future__ import annotations

import time
from typing import Any

import networkx as nx
import numpy as np
import pandas as pd

from .bcd import component_of_edge
from .exact import ExactCC
from .filters import _affected_from_dists, find_identical_vertices
from .graph import FastGraph


class IncrementalCC:
    def __init__(
        self,
        G: nx.Graph,
        use_identical: bool = True,
        use_bcd: bool = False,
        fallback_ratio: float = 0.5,
    ):
        self.fg = FastGraph(G)
        self.use_identical = use_identical
        self.use_bcd = use_bcd
        self.fallback_ratio = fallback_ratio
        # bootstrap t = 0
        cc, far = ExactCC(G).compute_with_far()
        self.cc: dict[Any, float] = cc
        self.far: dict[Any, float] = far
        # statistik terakhir
        self.last_updated = 0
        self.last_skipped = self.fg.n

    # ------------------------------------------------------------------ #
    @property
    def G(self) -> nx.Graph:
        return self.fg.G

    def scores(self) -> dict:
        return dict(self.cc)

    # ------------------------------------------------------------------ #
    # Recompute cc untuk himpunan simpul tertentu pada graf saat ini
    # ------------------------------------------------------------------ #
    def _recompute_set(self, affected: set) -> int:
        """SSSP ulang untuk simpul di ``affected`` (dengan dedup identical).

        Return jumlah SSSP yang benar-benar dijalankan.
        """
        fg = self.fg
        n = fg.n
        if not affected:
            return 0

        # dedup identical: 1 SSSP per kelas, salin ke anggota lain di affected
        rep_of: dict = {}
        members: dict = {}
        if self.use_identical:
            for cls in find_identical_vertices(fg.G):
                r = next(iter(cls))
                for node in cls:
                    rep_of[node] = r
                    members.setdefault(r, set()).add(node)

        computed = 0
        done: set = set()
        for s in affected:
            if s in done:
                continue
            r = rep_of.get(s, s)
            dist = fg.bfs(r)
            f, _ = fg.far_from_dist(dist)
            cc_val = (n / f) if f > 0 else 0.0
            computed += 1
            # tetapkan untuk representative & seluruh anggota kelas yang ada di affected
            group = members.get(r, {r})
            for m in group:
                self.far[m] = f
                self.cc[m] = cc_val
                done.add(m)
            self.far[r] = f
            self.cc[r] = cc_val
            done.add(r)
            done.add(s)
            if s not in group and s != r:
                # s bukan bagian kelas r (tak identik) → hitung sendiri
                dist_s = fg.bfs(s)
                fs, _ = fg.far_from_dist(dist_s)
                self.cc[s] = (n / fs) if fs > 0 else 0.0
                self.far[s] = fs
                computed += 1
        return computed

    def _full_recompute(self) -> int:
        cc, far = ExactCC(self.fg.G).compute_with_far()
        self.cc, self.far = cc, far
        return self.fg.n

    # ------------------------------------------------------------------ #
    # Insert / delete
    # ------------------------------------------------------------------ #
    def insert_edge(self, u, v) -> dict:
        """Tambah edge (u, v) lalu update cc secara incremental."""
        fg = self.fg
        if fg.G.has_edge(u, v):
            return {"updated": 0, "skipped": fg.n, "sssp": 0, "fallback": False}

        # simpul baru? pastikan cc/far punya entri
        for w in (u, v):
            if w not in self.cc:
                self.cc[w] = 0.0
                self.far[w] = 0

        # 1) filter pada kondisi TANPA edge (graf sekarang)
        du, dv = fg.bfs(u), fg.bfs(v)
        affected = _affected_from_dists(fg, du, dv)
        affected.update({u, v})

        # 2) tambahkan edge → graf baru
        fg.add_edge(u, v)

        # fallback bila zona terlalu besar
        n = fg.n
        if len(affected) > self.fallback_ratio * n:
            sssp = self._full_recompute()
            self.last_updated, self.last_skipped = n, 0
            return {"updated": n, "skipped": 0, "sssp": sssp, "fallback": True}

        if self.use_bcd:
            affected &= (component_of_edge(fg.G, u, v) | {u, v})

        sssp = self._recompute_set(affected)
        self.last_updated = len(affected)
        self.last_skipped = n - len(affected)
        return {"updated": len(affected), "skipped": n - len(affected),
                "sssp": sssp, "fallback": False}

    def delete_edge(self, u, v) -> dict:
        """Hapus edge (u, v) lalu update cc secara incremental."""
        fg = self.fg
        if not fg.G.has_edge(u, v):
            return {"updated": 0, "skipped": fg.n, "sssp": 0, "fallback": False}

        # 1) hapus dulu → filter pada kondisi TANPA edge (graf sesudah hapus)
        fg.remove_edge(u, v)
        du, dv = fg.bfs(u), fg.bfs(v)
        affected = _affected_from_dists(fg, du, dv)
        affected.update({u, v})

        n = fg.n
        if len(affected) > self.fallback_ratio * n:
            sssp = self._full_recompute()
            self.last_updated, self.last_skipped = n, 0
            return {"updated": n, "skipped": 0, "sssp": sssp, "fallback": True}

        if self.use_bcd:
            affected &= (component_of_edge(fg.G, u, v) | {u, v})

        sssp = self._recompute_set(affected)
        self.last_updated = len(affected)
        self.last_skipped = n - len(affected)
        return {"updated": len(affected), "skipped": n - len(affected),
                "sssp": sssp, "fallback": False}

    # ------------------------------------------------------------------ #
    # Streaming
    # ------------------------------------------------------------------ #
    def stream(self, events: list[tuple], measure_full: bool = True) -> pd.DataFrame:
        """Proses daftar event dan hasilkan log per-event.

        events = [(t, 'add'|'del', u, v), ...]

        Kolom log: t, operasi, u, v, jumlah_simpul_terdampak,
        jumlah_SSSP_dihindari, waktu_incremental_ms, waktu_full_recompute_ms, speedup.
        """
        rows = []
        for ev in events:
            t, op, u, v = ev
            n = self.fg.n

            t0 = time.perf_counter()
            if op == "add":
                res = self.insert_edge(u, v)
            else:
                res = self.delete_edge(u, v)
            t_incr = (time.perf_counter() - t0) * 1000.0

            t_full = float("nan")
            if measure_full:
                t1 = time.perf_counter()
                ExactCC(self.fg.G).compute()
                t_full = (time.perf_counter() - t1) * 1000.0

            speedup = (t_full / t_incr) if (measure_full and t_incr > 0) else float("nan")
            avoided = n - res["sssp"]
            rows.append({
                "t": t,
                "operasi": op,
                "u": u,
                "v": v,
                "jumlah_simpul_terdampak": res["updated"],
                "jumlah_SSSP_dihindari": avoided,
                "waktu_incremental_ms": round(t_incr, 3),
                "waktu_full_recompute_ms": round(t_full, 3) if measure_full else None,
                "speedup": round(speedup, 3) if measure_full else None,
                "fallback": res["fallback"],
            })
        return pd.DataFrame(rows)
