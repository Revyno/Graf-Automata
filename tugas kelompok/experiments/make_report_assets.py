"""
make_report_assets — generator SEMUA output untuk modul Word (PRD-2).

Menjalankan eksperimen E1–E6 lalu menulis:
    outputs/tables/   tabel_1 ... tabel_7 (.csv)
    outputs/figures/  gambar_1 ... gambar_6 (.png)
    outputs/neo4j_import/  *_nodes.csv, *_edges.csv, *_stream.csv, *_load.cypher
    outputs/console_log.txt

Pemakaian:
    python experiments/make_report_assets.py --all
    python experiments/make_report_assets.py --fast     # ukuran kecil, cepat
    python experiments/make_report_assets.py --skip-gds  # lewati E6 (butuh Neo4j)
"""

from __future__ import annotations

import argparse
import io
import os
import sys
from contextlib import redirect_stdout

# pastikan root repo di path saat dijalankan sebagai skrip
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd  # noqa: E402

from datasets.generators import dynamic_stream  # noqa: E402
from datasets.loader import load_dataset  # noqa: E402
from datasets.to_neo4j_csv import export_dataset, write_load_csv_snippet  # noqa: E402
from experiments import OUTPUTS, ensure_dirs, table_path  # noqa: E402
from icc.exact import ExactCC, to_networkx_scale  # noqa: E402
from icc.incremental import IncrementalCC  # noqa: E402


# --------------------------------------------------------------------------- #
# E6 — Konsistensi Python <-> Neo4j GDS (opsional)
# --------------------------------------------------------------------------- #
def run_gds_comparison() -> pd.DataFrame:
    """Bandingkan icc.ExactCC vs gds.closeness.stream pada D3.

    Bila Neo4j/GDS tidak tersedia, tabel tetap ditulis dengan kolom GDS = N/A
    agar kontrak output PRD-2 tetap terpenuhi (dokumentasi di README §Neo4j).
    """
    G, _meta = load_dataset("twitter_retweet")
    cc_py = ExactCC(G).compute()
    cc_py_nx = to_networkx_scale(cc_py, G)  # skala (n-1)/far agar sebanding GDS

    uri = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
    user = os.environ.get("NEO4J_USER", "neo4j")
    pwd = os.environ.get("NEO4J_PASSWORD", "password")

    gds_scores = None
    note = ""
    try:
        # Kita pakai koneksi graphdatascience, tetapi mengirim RAW Cypher lewat
        # run_cypher agar tahan terhadap perbedaan versi API klien/GDS.
        from graphdatascience import GraphDataScience
        gds = GraphDataScience(uri, auth=(user, pwd))
        gds.run_cypher("MATCH (n) DETACH DELETE n")
        gds.run_cypher("UNWIND $ids AS id CREATE (:N {id:id})",
                       {"ids": [int(x) for x in G.nodes()]})
        rels = [{"s": int(u), "t": int(v)} for u, v in G.edges()]
        gds.run_cypher(
            "UNWIND $rels AS r MATCH (a:N {id:r.s}),(b:N {id:r.t}) "
            "MERGE (a)-[:LINK]->(b)", {"rels": rels})
        gds.run_cypher("CALL gds.graph.drop('d3', false)")
        gds.run_cypher(
            "CALL gds.graph.project('d3','N',{LINK:{orientation:'UNDIRECTED'}})")
        res = gds.run_cypher(
            "CALL gds.closeness.stream('d3') YIELD nodeId, score "
            "RETURN gds.util.asNode(nodeId).id AS id, score")
        gds_scores = {int(row["id"]): float(row["score"])
                      for _, row in res.iterrows()}
        gds.run_cypher("CALL gds.graph.drop('d3')")
        gds.close()
    except Exception as exc:  # noqa: BLE001
        note = f"Neo4j/GDS tidak tersedia ({type(exc).__name__}: {str(exc)[:80]}). " \
               "Jalankan `docker compose up -d neo4j` lalu ulangi untuk mengisi kolom GDS."

    rows = []
    order = sorted(G.nodes(), key=lambda x: cc_py[x], reverse=True)[:20]
    for node in order:
        gds_val = gds_scores.get(int(node)) if gds_scores else None
        selisih = (abs(cc_py_nx[node] - gds_val) if gds_val is not None else None)
        rows.append({
            "node": node,
            "cc_python": round(cc_py_nx[node], 6),
            "cc_neo4j_gds": round(gds_val, 6) if gds_val is not None else "N/A",
            "selisih": round(selisih, 6) if selisih is not None else "N/A",
        })
    df = pd.DataFrame(rows)
    path = table_path("tabel_6_perbandingan_gds.csv")
    df.to_csv(path, index=False)
    if note:
        print(f"[E6] {note} -> {path} (kolom GDS = N/A)")
    else:
        maxdiff = max(r["selisih"] for r in rows if isinstance(r["selisih"], float))
        print(f"[E6] cc_python vs GDS konsisten (max selisih {maxdiff:.2e}) -> {path}")
    return df


# --------------------------------------------------------------------------- #
# Console log — cuplikan stream terformat (PRD §9.3)
# --------------------------------------------------------------------------- #
def build_console_log() -> str:
    G, meta = load_dataset("twitter_retweet")
    inc = IncrementalCC(G.copy())
    events = dynamic_stream(G, steps=4, churn_rate=0.03, seed=1)[:10]
    buf = io.StringIO()
    print(f"=== IncrementalCC — Stream Log (dataset: {meta['name']}, "
          f"N={meta['N']}, M={meta['M']}) ===", file=buf)
    print(f"{'t':>3} {'op':>4} {'edge':>12} {'terdampak':>10} "
          f"{'dihindari':>10} {'t_incr(ms)':>11} {'t_full(ms)':>11} {'speedup':>8}",
          file=buf)
    df = inc.stream(events, measure_full=True)
    for _, r in df.iterrows():
        edge = f"({r['u']},{r['v']})"
        print(f"{r['t']:>3} {r['operasi']:>4} {edge:>12} "
              f"{r['jumlah_simpul_terdampak']:>10} {r['jumlah_SSSP_dihindari']:>10} "
              f"{r['waktu_incremental_ms']:>11.2f} {r['waktu_full_recompute_ms']:>11.2f} "
              f"{r['speedup']:>7.2f}x", file=buf)
    print("-" * 75, file=buf)
    avg_sp = df["speedup"].mean()
    avoided = 100 * df["jumlah_SSSP_dihindari"].sum() / (len(df) * meta["N"])
    print(f" Rata-rata speedup: {avg_sp:.2f}x   |   SSSP dihindari: {avoided:.1f}%",
          file=buf)
    return buf.getvalue()


# --------------------------------------------------------------------------- #
def export_neo4j_all():
    ensure_dirs()
    out = os.path.join(OUTPUTS, "neo4j_import")
    for name in ("twitter_retweet", "coauthor", "karate", "les_mis"):
        G, meta = load_dataset(name)
        events = None
        if name == "twitter_retweet":
            events = dynamic_stream(G, steps=10, churn_rate=0.03, seed=1)
        export_dataset(G, meta["name"], out_dir=out, events=events)
        write_load_csv_snippet(meta["name"], out_dir=out)
    print(f"[export] CSV Neo4j (LOAD CSV-ready) -> {out}")


# --------------------------------------------------------------------------- #
def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="jalankan semua eksperimen")
    ap.add_argument("--fast", action="store_true", help="ukuran kecil (cepat)")
    ap.add_argument("--skip-gds", action="store_true", help="lewati E6 (butuh Neo4j)")
    args = ap.parse_args(argv)

    ensure_dirs()
    log = io.StringIO()

    def tee(msg=""):
        print(msg)
        print(msg, file=log)

    tee("=" * 70)
    tee("  MAKE REPORT ASSETS — sna-icc-toolkit (PRD-1 -> PRD-2)")
    tee("=" * 70)

    from experiments import exp1_correctness, exp2_speedup, exp3_landmark, exp4_propagation

    with redirect_stdout(_Tee(sys.stdout, log)):
        # E1
        n_scen = 30 if args.fast else 100
        exp1_correctness.run(n_scenarios=n_scen)
        # E2 + E4
        if args.fast:
            exp2_speedup.run_speedup(n=800, events=12)
            exp2_speedup.run_filter_efficiency(n=800, n_inserts=40)
            exp2_speedup.run_cc_evolution(n=300, n_events=30)
        else:
            exp2_speedup.run()
        # E3
        exp3_landmark.run(sizes=(1000, 2000) if args.fast else (2000, 5000))
        # E5 (+ tabel_7, gambar_1)
        exp4_propagation.run(trials=30 if args.fast else 60)
        # E6
        if not args.skip_gds:
            run_gds_comparison()
        else:
            tee("[E6] dilewati (--skip-gds).")

    # console_log.txt
    console = build_console_log()
    tee("")
    tee(console)
    export_neo4j_all()

    console_path = os.path.join(OUTPUTS, "console_log.txt")
    with open(console_path, "w", encoding="utf-8") as f:
        f.write(console + "\n\n")
        f.write(log.getvalue())
    tee(f"\n[done] console log -> {console_path}")
    tee(f"[done] semua aset ada di: {OUTPUTS}")


class _Tee:
    """Tulis stdout ke terminal DAN buffer log sekaligus."""
    def __init__(self, *streams):
        self.streams = streams

    def write(self, data):
        for s in self.streams:
            s.write(data)

    def flush(self):
        for s in self.streams:
            s.flush()


if __name__ == "__main__":
    main()
