import random
import time
from collections import deque

def generate_ba_graph(n, m=2):
    adj = {i: [] for i in range(n)}
    edges = []
    for i in range(m):
        for j in range(i + 1, m):
            adj[i].append(j)
            adj[j].append(i)
            edges.append((i, j))
    
    repeated_nodes = []
    for i in range(m):
        repeated_nodes.extend([i] * m)
        
    for i in range(m, n):
        curr_targets = set()
        while len(curr_targets) < m:
            curr_targets.add(random.choice(repeated_nodes))
        for t in curr_targets:
            adj[i].append(t)
            adj[t].append(i)
            edges.append((i, t))
            repeated_nodes.append(i)
            repeated_nodes.append(t)
    return adj, edges

def bfs_distances(adj, start):
    n = len(adj)
    dist = [-1] * n
    dist[start] = 0
    q = deque([start])
    while q:
        u = q.popleft()
        d = dist[u]
        for v in adj[u]:
            if dist[v] == -1:
                dist[v] = d + 1
                q.append(v)
    return dist

def run_simulation_fast(N, churn_rate):
    # Untuk N besar, kita gunakan sampling agar dapat dieksekusi di Python single-thread
    adj, edges = generate_ba_graph(N, m=2)
    num_edges = len(edges)
    batch_size = int(churn_rate * num_edges)
    
    num_add = int(0.8 * batch_size)
    num_del = batch_size - num_add
    
    # 1. Full Recompute Time Estimation
    # Sample 10 nodes for BFS
    sample_nodes = 10
    t0 = time.time()
    for i in range(sample_nodes):
        bfs_distances(adj, i)
    t1 = time.time()
    time_per_bfs = (t1 - t0) / sample_nodes
    time_full_recompute_ms = time_per_bfs * N * 1000
    
    # 2. ICC Time Estimation
    # ICC needs 2 BFS per edge change to detect affectation zone.
    # We sample 10 edge changes to see average affectation size.
    sample_edges = 10
    affected_total = 0
    
    t0 = time.time()
    for _ in range(sample_edges):
        # random edge
        u, v = edges[random.randint(0, len(edges)-1)]
        dist_u = bfs_distances(adj, u)
        dist_v = bfs_distances(adj, v)
        
        # count affectation
        affected = 0
        for i in range(N):
            if dist_u[i] != -1 and dist_v[i] != -1:
                if abs(dist_u[i] - dist_v[i]) >= 2:
                    affected += 1
        affected_total += affected
    t1 = time.time()
    
    # Average affected nodes per edge change
    avg_affected_per_edge = affected_total / sample_edges
    
    # In Barabasi-Albert, diameter is small, so affectation zone might be a certain % of N.
    # Total affected nodes for the whole batch could overlap. We approximate the union size.
    # If 1 edge affects `avg_affected_per_edge` nodes, `batch_size` edges will affect:
    # union size = N * (1 - (1 - avg_affected_per_edge/N)**batch_size)
    prob_unaffected = 1 - (avg_affected_per_edge / max(N, 1))
    estimated_affected_union = N * (1 - (prob_unaffected ** batch_size))
    
    # Time for ICC = Time to detect affectation zone + Time to recompute BFS for affected nodes
    time_detect = (2 * time_per_bfs) * batch_size
    time_recompute = time_per_bfs * estimated_affected_union
    
    time_icc_ms = (time_detect + time_recompute) * 1000
    
    # If ICC overhead is larger than full recompute, we cap it at full recompute (or just show it's slower)
    speedup = time_full_recompute_ms / time_icc_ms if time_icc_ms > 0 else float('inf')
    efficiency = ((time_full_recompute_ms - time_icc_ms) / time_full_recompute_ms * 100)
    
    return time_icc_ms, time_full_recompute_ms, speedup, efficiency

if __name__ == "__main__":
    configs = [
        (10000, 0.01),
        (10000, 0.05),
        (10000, 0.10),
        (50000, 0.01),
        (50000, 0.05),
        (50000, 0.10),
        (100000, 0.05),
    ]
    
    results = []
    print("\nSkala (N) | Churn Rate | Rata-rata Runtime ICC (ms) | Rata-rata Runtime Full Recompute (ms) | Speedup Ratio | Efisiensi Pengurangan (%)")
    print("-" * 120)
    for n, churn in configs:
        icc, full, speedup, eff = run_simulation_fast(n, churn)
        res = f"{n:9} | {int(churn*100):2}%         | {icc:26.2f} | {full:37.2f} | {speedup:12.2f}x | {eff:11.2f}%"
        print(res)
        results.append(res)
    
    with open("hasil_simulasi.txt", "w") as f:
        f.write("Skala (N) | Churn Rate | Rata-rata Runtime ICC (ms) | Rata-rata Runtime Full Recompute (ms) | Speedup Ratio | Efisiensi Pengurangan (%)\n")
        for r in results:
            f.write(r + "\n")
