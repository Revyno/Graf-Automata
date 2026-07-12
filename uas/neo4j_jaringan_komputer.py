from neo4j import GraphDatabase

class Neo4jNetworkSolver:
    """
    Solusi Implementasi Graf Jaringan Komputer menggunakan Neo4j dan Python
    Berdasarkan dokumen "Cypher Neo4J untuk Implementasi Graf Jaringan Komputer.pdf"
    """
    def __init__(self, uri, user, password):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    def clean_database(self):
        print("Membersihkan database dan GDS graph...")
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        
        # Bersihkan GDS projection graph jika ada (ignore error jika belum ada)
        cleanup_queries = [
            "CALL gds.graph.drop('soal3-graph', false) YIELD graphName",
            "CALL gds.graph.drop('mst-city', false) YIELD graphName"
        ]
        with self.driver.session() as session:
            for q in cleanup_queries:
                try:
                    session.run(q)
                except Exception:
                    pass

    def soal_1_stp_loop(self):
        print("\n=== Soal 1: Pemodelan dan Deteksi Loop (STP) ===")
        with self.driver.session() as session:
            # 1. Buat topologi Ring
            session.run("""
            CREATE (sw1:Switch {name: 'SW1'}), (sw2:Switch {name: 'SW2'}), 
                   (sw3:Switch {name: 'SW3'}), (sw4:Switch {name: 'SW4'})
            CREATE (sw1)-[:LINK {bandwidth: 1000, status: 'up'}]->(sw2)
            CREATE (sw2)-[:LINK {bandwidth: 1000, status: 'up'}]->(sw3)
            CREATE (sw3)-[:LINK {bandwidth: 1000, status: 'up'}]->(sw4)
            CREATE (sw4)-[:LINK {bandwidth: 1000, status: 'up'}]->(sw1)
            """)
            print("1. Topologi Ring Switch (SW1-SW2-SW3-SW4-SW1) berhasil dibuat.")
            
            # 2. Deteksi Siklus
            result = session.run("""
            MATCH path = (s:Switch)-[:LINK*3..4]-(s)
            RETURN DISTINCT [node in nodes(path) | node.name] AS CyclePath
            """)
            cycles = [record["CyclePath"] for record in result]
            print(f"2. Siklus (Broadcast Storm) terdeteksi: {cycles[0] if cycles else 'Tidak ada'}")
            
            # 3. Simulasikan STP (Block port)
            session.run("""
            MATCH (sw4:Switch {name:'SW4'})-[r:LINK]->(sw1:Switch {name:'SW1'})
            SET r.status = 'down'
            """)
            print("3. Memutus siklus: Mengubah status link SW4->SW1 menjadi 'down'.")
            
            # Buktikan siklus hilang
            result = session.run("""
            MATCH path = (s:Switch)-[:LINK*3..4 {status: 'up'}]-(s)
            RETURN DISTINCT [node in nodes(path) | node.name] AS CyclePath
            """)
            cycles_after = [record["CyclePath"] for record in result]
            print(f"   Siklus dengan status 'up' setelah STP: {cycles_after if cycles_after else 'Tidak ada cycle (Aman)'}")

    def soal_2_routing(self):
        print("\n=== Soal 2: Routing Terpendek (Administrative Distance & OSPF Cost) ===")
        with self.driver.session() as session:
            session.run("""
            CREATE (r1:Router {name: 'R1'}), (r2:Router {name: 'R2'}), (r3:Router {name: 'R3'})
            CREATE (r1)-[:CONNECTED_TO {bandwidth: 100, protocol: 'RIP'}]->(r3)
            CREATE (r1)-[:CONNECTED_TO {bandwidth: 1000, protocol: 'OSPF'}]->(r2)
            CREATE (r2)-[:CONNECTED_TO {bandwidth: 1000, protocol: 'OSPF'}]->(r3)
            """)
            print("1. Topologi Routing (R1, R2, R3) beserta protocol OSPF & RIP dibuat.")
            
            query = """
            MATCH path = (start:Router {name: 'R1'})-[:CONNECTED_TO*1..3]->(end:Router {name: 'R3'})
            WITH path, relationships(path) AS rels
            WITH path, rels,
              CASE rels[0].protocol
                WHEN 'STATIC' THEN 1
                WHEN 'OSPF' THEN 110
                WHEN 'RIP' THEN 120
                ELSE 255
              END AS AdminDist,
              reduce(cost=0.0, r IN rels | cost + (100.0 / r.bandwidth)) AS TotalCost
            ORDER BY AdminDist ASC, TotalCost ASC
            LIMIT 1
            RETURN [node in nodes(path) | node.name] AS BestPath, 
                   rels[0].protocol AS Protocol, 
                   AdminDist, 
                   TotalCost
            """
            result = session.run(query)
            for record in result:
                print(f"2 & 3. Single Best Path Ditemukan!")
                print(f"       Path        : {' -> '.join(record['BestPath'])}")
                print(f"       Protocol    : {record['Protocol']}")
                print(f"       Admin Dist  : {record['AdminDist']}")
                print(f"       Total Cost  : {record['TotalCost']}")

    def soal_3_centrality(self):
        print("\n=== Soal 3: Analisis Kerentanan (Betweenness Centrality) ===")
        with self.driver.session() as session:
            session.run("""
            CREATE (s1:Spine {name: 'S1'}), (s2:Spine {name: 'S2'})
            CREATE (l1:Leaf {name: 'L1'}), (l2:Leaf {name: 'L2'}), 
                   (l3:Leaf {name: 'L3'}), (l4:Leaf {name: 'L4'})
            CREATE (srv_a:Server {name: 'SRV-A'}), (srv_b:Server {name: 'SRV-B'})
            
            CREATE (l1)-[:UPLINK]->(s1), (l1)-[:UPLINK]->(s2)
            CREATE (l2)-[:UPLINK]->(s1), (l2)-[:UPLINK]->(s2)
            CREATE (l3)-[:UPLINK]->(s1), (l3)-[:UPLINK]->(s2)
            CREATE (l4)-[:UPLINK]->(s1), (l4)-[:UPLINK]->(s2)
            
            CREATE (srv_a)-[:CONNECTED]->(l1)
            CREATE (srv_b)-[:CONNECTED]->(l2)
            """)
            print("1. Topologi Data Center Spine-Leaf dibangun.")
            
            session.run("""
            CALL gds.graph.project(
              'soal3-graph',
              ['Spine', 'Leaf'],
              { UPLINK: { orientation: 'UNDIRECTED' } }
            )
            """)
            
            query = """
            CALL gds.betweenness.stream('soal3-graph')
            YIELD nodeId, score
            RETURN gds.util.asNode(nodeId).name AS SwitchName, score AS BetweennessScore
            ORDER BY score DESC
            """
            result = session.run(query)
            print("2 & 3. Skor Betweenness Centrality (Single point of failure terparah):")
            for idx, record in enumerate(result):
                print(f"       {idx+1}. {record['SwitchName']} (Skor: {record['BetweennessScore']})")

    def soal_4_bellman_ford(self):
        print("\n=== Soal 4: Simulasi Distance Vector (Bellman-Ford) ===")
        with self.driver.session() as session:
            session.run("""
            CREATE (a:DV_Router {name: 'A', distance: 0}), 
                   (b:DV_Router {name: 'B', distance: 999999}), 
                   (c:DV_Router {name: 'C', distance: 999999}), 
                   (d:DV_Router {name: 'D', distance: 999999})
            CREATE (a)-[:LINK_TO {cost: 1}]->(b)
            CREATE (b)-[:LINK_TO {cost: 2}]->(c)
            CREATE (c)-[:LINK_TO {cost: 1}]->(d)
            CREATE (a)-[:LINK_TO {cost: 5}]->(d)
            """)
            print("1. Router A, B, C, D diinisialisasi (Tujuan node 'A' memiliki distance 0).")
            
            iterasi_query = """
            MATCH (n:DV_Router)-[rel:LINK_TO]-(neighbor:DV_Router)
            WHERE n.distance < 999999
            WITH neighbor, min(n.distance + rel.cost) AS new_distance
            SET neighbor.distance =
              CASE WHEN new_distance < neighbor.distance
              THEN new_distance
              ELSE neighbor.distance
              END
            """
            
            print("2. Iterasi Bellman-Ford berjalan:")
            for i in range(1, 4):
                session.run(iterasi_query)
                res = session.run("MATCH (r:DV_Router) RETURN r.name AS Router, r.distance AS Dist ORDER BY Router")
                tabel = ", ".join([f"{r['Router']}:{r['Dist']}" for r in res])
                print(f"   Iterasi {i}: Routing Table ke A -> [{tabel}]")
                
            print("3. Penjelasan: Graf memiliki 4 node, path maksimum tanpa loop adalah N-1 (yaitu 3 hop).")
            print("   Sehingga iterasi akan stabil dan konvergen di maksimal iterasi ke-3.")

    def soal_5_mst(self):
        print("\n=== Soal 5: Optimasi Desain Jaringan (Minimum Spanning Tree) ===")
        with self.driver.session() as session:
            session.run("""
            CREATE (a:City {name:'A'}), (b:City {name:'B'}), (c:City {name:'C'}), 
                   (d:City {name:'D'}), (e:City {name:'E'}), (f:City {name:'F'})
            CREATE (a)-[:POTENTIAL_LINK {cost: toInteger(rand()*90 + 10)}]->(b)
            CREATE (b)-[:POTENTIAL_LINK {cost: toInteger(rand()*90 + 10)}]->(c)
            CREATE (c)-[:POTENTIAL_LINK {cost: toInteger(rand()*90 + 10)}]->(d)
            CREATE (d)-[:POTENTIAL_LINK {cost: toInteger(rand()*90 + 10)}]->(e)
            CREATE (e)-[:POTENTIAL_LINK {cost: toInteger(rand()*90 + 10)}]->(f)
            CREATE (f)-[:POTENTIAL_LINK {cost: toInteger(rand()*90 + 10)}]->(a)
            CREATE (a)-[:POTENTIAL_LINK {cost: toInteger(rand()*90 + 10)}]->(c)
            CREATE (b)-[:POTENTIAL_LINK {cost: toInteger(rand()*90 + 10)}]->(e)
            """)
            print("1. Graf 6 Kota dibangun dengan biaya link fiber optik secara random.")
            
            session.run("""
            CALL gds.graph.project(
              'mst-city',
              'City',
              { POTENTIAL_LINK: { orientation: 'UNDIRECTED', properties: 'cost' } }
            )
            """)
            
            query = """
            MATCH (start:City {name: 'A'})
            CALL gds.spanningTree.stream('mst-city', {
              sourceNode: id(start),
              relationshipWeightProperty: 'cost'
            })
            YIELD nodeId, parentId, weight
            WITH gds.util.asNode(nodeId) AS node, gds.util.asNode(parentId) AS parent, weight
            WHERE parent IS NOT NULL
            RETURN parent.name AS From, node.name AS To, weight AS Cost
            """
            result = session.run(query)
            
            total_mst_cost = 0
            print("2 & 3. Hasil Link yang dipilih oleh Minimum Spanning Tree (MST):")
            for record in result:
                print(f"       {record['From']} <--> {record['To']} (Biaya: {record['Cost']})")
                total_mst_cost += record['Cost']
            print(f"       Total Biaya Minimum (MST): {total_mst_cost} juta rupiah")
            
            # Coba cari path berbentuk ring
            ring_query = """
            MATCH path = (a:City {name: 'A'})-[:POTENTIAL_LINK]-(b:City {name: 'B'})-[:POTENTIAL_LINK]-(c:City {name: 'C'})-[:POTENTIAL_LINK]-(d:City {name: 'D'})-[:POTENTIAL_LINK]-(e:City {name: 'E'})-[:POTENTIAL_LINK]-(f:City {name: 'F'})-[:POTENTIAL_LINK]-(a)
            RETURN reduce(total=0, r in relationships(path) | total + r.cost) AS RingCost
            LIMIT 1
            """
            ring_res = session.run(ring_query).single()
            if ring_res:
                print(f"       Perbandingan dengan Topologi Ring A-B-C-D-E-F-A memakan biaya: {ring_res['RingCost']} juta rupiah")
                print("       (MST selalu lebih murah dibanding ring karena tidak mengandung redudansi/loop)")
            else:
                print("       (Topologi Ring komplit A-B-C-D-E-F-A tidak dapat dikalkulasi secara unik pada graf ini)")

if __name__ == "__main__":
    print("="*60)
    print("Neo4j Graph Database Solver - Jaringan Komputer")
    print("="*60)
    
    # KONFIGURASI KONEKSI NEO4J
    # Silakan sesuaikan URI, username, dan password Anda:
    URI = "neo4j://localhost:7687"
    USER = "neo4j"
    PASSWORD = "password" # Sesuaikan dengan password database lokal
    
    try:
        app = Neo4jNetworkSolver(URI, USER, PASSWORD)
        
        # Bersihkan DB dari percobaan sebelumnya
        app.clean_database()
        
        # Jalankan solusi 1 sampai 5
        app.soal_1_stp_loop()
        app.soal_2_routing()
        
        # NOTE: Soal 3 dan 5 membutuhkan plugin Graph Data Science (GDS) 
        # yang diinstall dan aktif di database Neo4j.
        app.soal_3_centrality()
        app.soal_4_bellman_ford()
        app.soal_5_mst()
        
    except Exception as e:
        print(f"\n[ERROR] Koneksi atau eksekusi Neo4j gagal: {e}")
        print("Pastikan Neo4j berjalan, dan credentials (USER/PASSWORD) sudah benar.")
        print("Pastikan juga plugin APOC dan GDS terinstall di DBMS tersebut.")
    finally:
        if 'app' in locals():
            app.close()
    
    print("\nProgram Selesai.")
