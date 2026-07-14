"""
datasets.to_neo4j_csv — ekspor dataset ke CSV format baku (LOAD CSV ready).

Menulis tiga file per dataset ke direktori tujuan (default
``outputs/neo4j_import/``):

  * ``<dataset>_nodes.csv``  : id,name,label,followers,role,community
  * ``<dataset>_edges.csv``  : source,target,type,weight,timestamp
  * ``<dataset>_stream.csv`` : t,operation,source,target   (khusus graf dinamis)

CSV ini langsung dapat dipakai pada modul Word (PRD-2) via ``LOAD CSV``.
"""

from __future__ import annotations

import csv
import os

import networkx as nx


def export_nodes(G: nx.Graph, path: str) -> None:
    fields = ["id", "name", "label", "followers", "role", "community"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(fields)
        for node in G.nodes():
            d = G.nodes[node]
            w.writerow([
                node,
                d.get("name", f"n{node}"),
                d.get("label", "Node"),
                d.get("followers", ""),
                d.get("role", "node"),
                d.get("community", "na"),
            ])


def export_edges(G: nx.Graph, path: str) -> None:
    fields = ["source", "target", "type", "weight", "timestamp"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(fields)
        for u, v in G.edges():
            d = G.edges[u, v]
            w.writerow([
                u, v,
                d.get("type", "LINK"),
                d.get("weight", 1),
                d.get("timestamp", ""),
            ])


def export_stream(events: list[tuple], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["t", "operation", "source", "target"])
        for (t, op, u, v) in events:
            w.writerow([t, op, u, v])


def export_dataset(G: nx.Graph, name: str, out_dir: str = "outputs/neo4j_import",
                   events: list[tuple] | None = None) -> dict:
    """Tulis nodes.csv + edges.csv (+ stream.csv bila events diberikan)."""
    os.makedirs(out_dir, exist_ok=True)
    nodes_p = os.path.join(out_dir, f"{name}_nodes.csv")
    edges_p = os.path.join(out_dir, f"{name}_edges.csv")
    export_nodes(G, nodes_p)
    export_edges(G, edges_p)
    written = {"nodes": nodes_p, "edges": edges_p}
    if events is not None:
        stream_p = os.path.join(out_dir, f"{name}_stream.csv")
        export_stream(events, stream_p)
        written["stream"] = stream_p
    return written


LOAD_CSV_SNIPPET = """// Contoh LOAD CSV untuk modul Word (PRD-2)
LOAD CSV WITH HEADERS FROM 'file:///{name}_nodes.csv' AS row
MERGE (p:Person {{id: toInteger(row.id)}})
SET p.name = row.name, p.followers = toInteger(row.followers),
    p.role = row.role, p.community = row.community;

LOAD CSV WITH HEADERS FROM 'file:///{name}_edges.csv' AS row
MATCH (a {{id: toInteger(row.source)}}), (b {{id: toInteger(row.target)}})
MERGE (a)-[r:REL {{type: row.type}}]->(b)
SET r.weight = toInteger(row.weight), r.timestamp = row.timestamp;
"""


def write_load_csv_snippet(name: str, out_dir: str = "outputs/neo4j_import") -> str:
    os.makedirs(out_dir, exist_ok=True)
    p = os.path.join(out_dir, f"{name}_load.cypher")
    with open(p, "w", encoding="utf-8") as f:
        f.write(LOAD_CSV_SNIPPET.format(name=name))
    return p
