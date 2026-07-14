"""
icc.cli — antarmuka baris perintah.

Contoh:
    python -m icc.cli exact         --dataset twitter_retweet
    python -m icc.cli incremental   --dataset dynamic_5000 --steps 20 --churn 0.05
    python -m icc.cli approx        --dataset ba_5000 --ratio 0.05
    python -m icc.cli export-neo4j  --dataset twitter_retweet --out outputs/neo4j_import
    python -m icc.cli datasets
"""

from __future__ import annotations

import argparse
import sys

import networkx as nx

from datasets.generators import dynamic_stream
from datasets.loader import list_datasets, load_dataset
from datasets.to_neo4j_csv import export_dataset, write_load_csv_snippet
from icc.approx import LandmarkCC
from icc.exact import ExactCC
from icc.incremental import IncrementalCC


def _top(cc: dict, k: int = 10):
    return sorted(cc.items(), key=lambda kv: kv[1], reverse=True)[:k]


def cmd_exact(args):
    G, meta = load_dataset(args.dataset)
    print(f"[exact] dataset={meta['name']} N={meta['N']} M={meta['M']}")
    cc = ExactCC(G).compute()
    print("Top-10 closeness:")
    for i, (node, val) in enumerate(_top(cc), 1):
        name = G.nodes[node].get("name", node)
        print(f"  {i:2d}. node={node} ({name})  cc={val:.6f}")


def cmd_incremental(args):
    G, meta = load_dataset(args.dataset)
    print(f"[incremental] dataset={meta['name']} N={meta['N']} M={meta['M']}")
    inc = IncrementalCC(G.copy(), use_identical=not args.no_identical,
                        use_bcd=args.bcd)
    if args.stream:
        events = _read_stream(args.stream)
    else:
        events = dynamic_stream(G, steps=args.steps, churn_rate=args.churn)
    df = inc.stream(events, measure_full=not args.no_full)
    print(df.to_string(index=False))
    if not args.no_full and "speedup" in df and df["speedup"].notna().any():
        print(f"\nRata-rata speedup: {df['speedup'].mean():.2f}x")
        avoided = df["jumlah_SSSP_dihindari"].sum()
        total = len(events) * meta["N"]
        print(f"SSSP dihindari  : {100 * avoided / total:.1f}%")


def cmd_approx(args):
    G, meta = load_dataset(args.dataset)
    print(f"[approx] dataset={meta['name']} N={meta['N']} M={meta['M']} ratio={args.ratio}")
    lm = LandmarkCC(G, ratio=args.ratio)
    cc_hat = lm.compute()
    print(f"Jumlah landmark: {len(lm.landmarks_)}")
    print("Top-10 (estimasi):")
    for i, (node, val) in enumerate(_top(cc_hat), 1):
        print(f"  {i:2d}. node={node}  cc_hat={val:.6f}")


def cmd_export_neo4j(args):
    G, meta = load_dataset(args.dataset)
    events = None
    if meta["kind"] == "dinamis" or args.with_stream:
        events = dynamic_stream(G, steps=args.steps, churn_rate=args.churn)
    written = export_dataset(G, meta["name"], out_dir=args.out, events=events)
    snippet = write_load_csv_snippet(meta["name"], out_dir=args.out)
    print(f"[export-neo4j] dataset={meta['name']}")
    for k, p in written.items():
        print(f"  {k:6s} -> {p}")
    print(f"  cypher -> {snippet}")


def cmd_datasets(args):
    print("Dataset tersedia:")
    for name in list_datasets():
        print(f"  - {name}")


def _read_stream(path: str):
    import csv
    events = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            events.append((int(row["t"]), row["operation"],
                           int(row["source"]), int(row["target"])))
    return events


def build_parser():
    p = argparse.ArgumentParser(prog="icc.cli",
                                description="Incremental Closeness Centrality toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("exact", help="Hitung CC eksak (baseline)")
    pe.add_argument("--dataset", required=True)
    pe.set_defaults(func=cmd_exact)

    pi = sub.add_parser("incremental", help="Streaming incremental CC")
    pi.add_argument("--dataset", required=True)
    pi.add_argument("--stream", help="CSV stream (t,operation,source,target)")
    pi.add_argument("--steps", type=int, default=10)
    pi.add_argument("--churn", type=float, default=0.05)
    pi.add_argument("--no-identical", action="store_true")
    pi.add_argument("--bcd", action="store_true")
    pi.add_argument("--no-full", action="store_true",
                    help="jangan ukur full recompute (lebih cepat)")
    pi.set_defaults(func=cmd_incremental)

    pa = sub.add_parser("approx", help="Landmark approximation")
    pa.add_argument("--dataset", required=True)
    pa.add_argument("--ratio", type=float, default=0.05)
    pa.set_defaults(func=cmd_approx)

    px = sub.add_parser("export-neo4j", help="Ekspor CSV LOAD CSV-ready")
    px.add_argument("--dataset", required=True)
    px.add_argument("--out", default="outputs/neo4j_import")
    px.add_argument("--with-stream", action="store_true")
    px.add_argument("--steps", type=int, default=30)
    px.add_argument("--churn", type=float, default=0.05)
    px.set_defaults(func=cmd_export_neo4j)

    pd = sub.add_parser("datasets", help="Daftar dataset")
    pd.set_defaults(func=cmd_datasets)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main(sys.argv[1:])
