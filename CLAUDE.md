# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

Coursework repository for **Graph 2106.6.001 ("Graf dan Otomata")** at ITATS Surabaya (dosen: Dr. Dian Puspita Hapsari, S.Kom. M.Kom.). It contains weekly assignments and a final-exam (UAS) project applying graph theory to computer-network modeling. There is no shared build system, package manifest, or test suite — each folder is a mostly self-contained deliverable. Content and comments are in Bahasa Indonesia.

## Structure

- `week 1/` — C++ assignment on pendant vertices and Minimum Spanning Tree (Prim's algorithm) over a weighted 8-node fiber-optic graph. `tugas1_graf_automata.cpp` is the combined solution (soal A–D in one file); `tugas1_soal_a.cpp` through `tugas1_soal_d.cpp` are the same four sub-problems split into separate files.
- `week 2/` — placeholder (`tugas2.py` is currently empty).
- `uas/` — Neo4j/Cypher exam solution modeling computer-network topologies as a graph:
  - `docker-compose.yml` spins up a `neo4j:latest` container (`neo4j-uas`) with the APOC and Graph Data Science (GDS) plugins enabled, ports 7474 (browser) / 7687 (bolt), auth `neo4j/password`.
  - `neo4j_jaringan_komputer.py` (`Neo4jNetworkSolver`) connects via the `neo4j` Python driver and runs five independent scenarios in sequence: STP loop detection on a switch ring, administrative-distance/OSPF shortest-path routing, betweenness centrality for SPoF analysis on a spine-leaf topology (requires GDS), Bellman-Ford distance-vector convergence, and MST-based network design cost comparison (requires GDS). Each `soal_N_*` method creates its own subgraph and is independently runnable; `clean_database()` wipes all nodes and drops GDS projections before each run.
- `uas 2/` — companion research-article deliverable on *Incremental Closeness Centrality* (ICC) for dynamic graphs, with simulation code backing the article's claims:
  - `simulasi.py` — full simulation: generates a Barabási-Albert graph, then for repeated random edge churn batches compares full-recompute closeness (sampled BFS + extrapolation) against incremental affectation-zone recompute (BFS only from nodes whose distance to the changed edge endpoints shifted by ≥2), reporting runtime, speedup, and efficiency across `(N, churn_rate)` configs.
  - `simulasi_cepat.py` — faster, estimation-based variant of the same comparison (extrapolates from a small BFS sample rather than running full simulation loops); writes results to `hasil_simulasi.txt`.
  - `pengembangan_framework_sna.md` / `artikel_cypher4.md` — the article text; the results table in `pengembangan_framework_sna.md` is derived directly from `hasil_simulasi.txt` and must stay consistent with it if the simulation is rerun.

## Working with this repo

- **C++ (week 1):** compile individual files directly, e.g. `g++ -o tugas1 tugas1_graf_automata.cpp && ./tugas1`. No build system — each `.cpp` is standalone with a `main()`.
- **Python (uas, uas 2):** no `requirements.txt`; `uas/neo4j_jaringan_komputer.py` needs the `neo4j` package (`pip install neo4j`) and a running Neo4j instance (`docker compose -f uas/docker-compose.yml up -d`) with APOC + GDS. `uas 2/*.py` scripts have no external dependencies beyond the standard library and can be run directly with `python simulasi.py` / `python simulasi_cepat.py`.
- Numeric graph parameters (node counts, edge weights, N/churn-rate configs) are typically embedded as literals in the script rather than passed as CLI args — check the `if __name__ == "__main__"` block before assuming a parameter is configurable.
- When editing simulation code in `uas 2/`, keep in mind `pengembangan_framework_sna.md` cites specific numbers from `hasil_simulasi.txt` — regenerate and update the article's table together if the simulation logic or configs change.
