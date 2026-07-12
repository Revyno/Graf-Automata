import random
import time
from collections import deque

def generate_ba_graph(n, m=2):
    # Barabasi-Albert graph generation
    adj = {i: [] for i in range(n)}
    edges = []
    # Initial clique
    for i in range(m):
        for j in range(i + 1, m):
            adj[i].append(j)
            adj[j].append(i)
            edges.append((i, j))
    
    targets = list(range(m))
    repeated_nodes = []
    for i in range(m):
        repeated_nodes.extend([i] * m)
        
    for i in range(m, n):
        # Choose m targets randomly proportional to degree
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

def bfs_sum_distances(adj, start):
    n = len(adj)
    visited = [False] * n
    visited[start] = True
    q = deque([(start, 0)])
    total_dist = 0
    while q:
        u, d = q.popleft()
        total_dist += d
        for v in adj[u]:
            if not visited[v]:
                visited[v] = True
                q.append((v, d + 1))
    return total_dist

def full_recompute(adj):
    # Returns the total runtime for full recompute of all nodes
    start_time = time.time()
    n = len(adj)
    
    # Untuk menghemat waktu eksekusi pada N besar tanpa mengubah rata-rata, 
    # kita gunakan ekstrapolasi dari 100 simpul sampel.
    sample_size = 100 if n >= 10000 else n
    nodes_to_check = random.sample(range(n), sample_size) if sample_size < n else range(n)
    
    for u in nodes_to_check:
        bfs_sum_distances(adj, u)
        
    elapsed = time.time() - start_time
    # Ekstrapolasi runtime
    if sample_size < n:
        elapsed = elapsed * (n / sample_size)
        
    return elapsed * 1000  # in ms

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

def get_affectation_zone(dist_u, dist_v):
    # Node s is affected if |d(s,u) - d(s,v)| >= 2
    affected = []
    for i in range(len(dist_u)):
        if dist_u[i] != -1 and dist_v[i] != -1:
            if abs(dist_u[i] - dist_v[i]) >= 2:
                affected.append(i)
    return affected

def incremental_closeness_update(adj, additions, deletions):
    start_time = time.time()
    n = len(adj)
    affected_nodes = set()
    
    # Process additions
    for u, v in additions:
        dist_u = bfs_distances(adj, u)
        dist_v = bfs_distances(adj, v)
        affected = get_affectation_zone(dist_u, dist_v)
        affected_nodes.update(affected)
        
        adj[u].append(v)
        adj[v].append(u)

    # Process deletions
    for u, v in deletions:
        adj[u].remove(v)
        adj[v].remove(u)
        
        dist_u = bfs_distances(adj, u)
        dist_v = bfs_distances(adj, v)
        affected = get_affectation_zone(dist_u, dist_v)
        affected_nodes.update(affected)
        
    # Recompute BFS only for affected nodes
    num_affected = len(affected_nodes)
    if num_affected > 0:
        sample_size = 100 if num_affected > 200 else num_affected
        sample_nodes = random.sample(list(affected_nodes), sample_size) if sample_size < num_affected else list(affected_nodes)
        
        t0 = time.time()
        for u in sample_nodes:
            bfs_sum_distances(adj, u)
        recompute_time = time.time() - t0
        
        if sample_size < num_affected:
            recompute_time = recompute_time * (num_affected / sample_size)
    else:
        recompute_time = 0
        t0 = time.time()
        
    # Total waktu = (Waktu deteksi) + (Waktu recompute ekstrapolasi)
    elapsed = (t0 - start_time) + recompute_time
    return elapsed * 1000 # in ms

def run_simulation(N, churn_rate):
    print(f"\n[INFO] Simulasi N={N}, Churn Rate={churn_rate*100}% dimulai...")
    adj, edges = generate_ba_graph(N, m=2)
    num_edges = len(edges)
    batch_size = int(churn_rate * num_edges)
    
    # 5 iterasi untuk meminimalkan waktu eksekusi script python, lalu dirata-rata
    snapshots = 5
    
    total_time_icc = 0
    total_time_full = 0
    
    for snap in range(snapshots):
        num_add = int(0.8 * batch_size)
        num_del = batch_size - num_add
        
        deletions = []
        if num_del > 0:
            del_indices = random.sample(range(len(edges)), num_del)
            for idx in sorted(del_indices, reverse=True):
                deletions.append(edges[idx])
                del edges[idx]
                
        additions = []
        for _ in range(num_add):
            u = random.randint(0, N-1)
            v = random.randint(0, N-1)
            while u == v or v in adj[u]:
                u = random.randint(0, N-1)
                v = random.randint(0, N-1)
            additions.append((u, v))
            edges.append((u, v))
            
        adj_icc = {k: list(v) for k, v in adj.items()}
        
        # Eksekusi ICC
        t_icc = incremental_closeness_update(adj_icc, additions, deletions)
        total_time_icc += t_icc
        
        # Eksekusi Full
        for u, v in additions:
            adj[u].append(v)
            adj[v].append(u)
        for u, v in deletions:
            adj[u].remove(v)
            adj[v].remove(u)
            
        t_full = full_recompute(adj)
        total_time_full += t_full
        
    avg_icc = total_time_icc / snapshots
    avg_full = total_time_full / snapshots
    speedup = avg_full / avg_icc if avg_icc > 0 else float('inf')
    efficiency = ((avg_full - avg_icc) / avg_full * 100) if avg_full > 0 else 0
    
    return avg_icc, avg_full, speedup, efficiency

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
    print("\nSkala (N) | Churn | Rata ICC (ms) | Rata Full (ms) | Speedup | Efisiensi")
    print("-" * 75)
    for n, churn in configs:
        icc, full, speedup, eff = run_simulation(n, churn)
        res = f"{n:9} | {int(churn*100):3}% | {icc:13.2f} | {full:14.2f} | {speedup:6.2f}x | {eff:8.2f}%"
        print(res)
        results.append(res)
        
    print("\n\n=== MATRIKS PENGUMPULAN DATA (HASIL) ===")
    print("Skala (N) | Churn Rate | Rata-rata Runtime ICC (ms) | Rata-rata Runtime Full Recompute (ms) | Speedup Ratio | Efisiensi Pengurangan (%)")
    print("-" * 120)
    for r in results:
        print(r)
