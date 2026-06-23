// ============================================================
//  TUGAS 1 - GRAF DAN AUTOMATA
//  Matakuliah : Graph 2106.6.001 - ITATS Surabaya
//  Dosen      : Dr. Dian Puspita Hapsari, S.Kom. M.Kom.
//
//  Topik: Analisis Pendant dalam Graf Berbobot &
//         Aplikasi Minimum Spanning Tree (MST)
//
//  Graf berbobot G dengan 8 simpul (jaringan kabel fiber optik):
//  Edge (u,v) : bobot (jarak antar node dalam km)
//   (0,1):4  (0,2):3  (1,3):5  (1,4):6  (2,5):7
//   (2,6):8  (3,7):2  (4,7):9  (5,7):1  (6,7):3
//
//  Soal:
//   a) Identifikasi simpul pendant berdasarkan derajatnya
//   b) Program C++ untuk menemukan pendant dalam graf berbobot
//   c) Bangun MST dengan algoritma Prim & identifikasi pendant MST
//   d) Analisis hubungan pendant graf asli vs pendant MST
// ============================================================

#include <iostream>
#include <vector>
#include <climits>
#include <iomanip>
#include <string>

using namespace std;

// ============================================================
//  KONSTANTA & STRUKTUR DATA
// ============================================================
const int V   = 8;          // jumlah simpul
const int INF = INT_MAX;     // nilai tak hingga untuk Prim

// ============================================================
//  UTILITAS: BANNER & SEPARATOR
// ============================================================
void printSeparator(char c = '=', int len = 65) {
    cout << string(len, c) << endl;
}

void printBanner(const string& title) {
    printSeparator();
    int pad = (65 - (int)title.size()) / 2;
    if (pad < 0) pad = 0;
    cout << string(pad, ' ') << title << endl;
    printSeparator();
}

// ============================================================
//  UTILITAS: HITUNG DERAJAT TIAP SIMPUL
//  Derajat = jumlah sisi yang bersisian dengan simpul tersebut
// ============================================================
vector<int> hitungDerajat(int graph[V][V]) {
    vector<int> derajat(V, 0);
    for (int i = 0; i < V; i++)
        for (int j = 0; j < V; j++)
            if (graph[i][j] != 0)
                derajat[i]++;
    return derajat;
}

// ============================================================
//  UTILITAS: TAMPILKAN ADJACENCY MATRIX
// ============================================================
void tampilkanMatrix(int graph[V][V], const string& judul) {
    cout << "\n" << judul << endl;
    printSeparator('-', 45);
    cout << "     ";
    for (int i = 0; i < V; i++)
        cout << setw(4) << i;
    cout << endl;
    printSeparator('-', 45);
    for (int i = 0; i < V; i++) {
        cout << "  " << i << " |";
        for (int j = 0; j < V; j++) {
            if (graph[i][j] == 0) cout << setw(4) << ".";
            else                  cout << setw(4) << graph[i][j];
        }
        cout << endl;
    }
}

// ============================================================
//  VISUALISASI GRAF ASLI (ASCII ART)
//  Simpul 7 adalah satu hub yang dihubungkan oleh 3,4,5,6
// ============================================================
void tampilkanVisualisasiGraf() {
    cout << "\n VISUALISASI GRAF JARINGAN FIBER OPTIK" << endl;
    printSeparator('-', 65);
    cout << R"(
                  [0]
                 /   \
               4/     \3
               /       \
            [1]         [2]
            / \         / \
          5/   \6     7/   \8
          /     \     /     \
       [3]      [4] [5]      [6]
         \        \   \      /
        2 \      9 \  1\    /3
           \        \   \  /
            +--------+---[7]      <- satu simpul 7 (hub), derajat 4

   Edge & bobot:
   (0-1):4  (0-2):3  (1-3):5  (1-4):6
   (2-5):7  (2-6):8  (3-7):2  (4-7):9
   (5-7):1  (6-7):3
)" << endl;
}

// ============================================================
//  SOAL A : IDENTIFIKASI SIMPUL PENDANT PADA GRAF ASLI
//  Referensi: "A vertex is pendant iff it has degree one"
//   d(v) = 0 -> Isolated (simpul terpencil)
//   d(v) = 1 -> Pendant  (simpul anting-anting)
//   d(v) >= 2 -> Non-Pendant
// ============================================================
void soalA(int graph[V][V]) {
    printBanner("SOAL A: IDENTIFIKASI SIMPUL PENDANT PADA GRAF");

    tampilkanVisualisasiGraf();
    tampilkanMatrix(graph, "Adjacency Matrix (Bobot Edge):");

    vector<int> derajat = hitungDerajat(graph);

    cout << "\n DERAJAT TIAP SIMPUL:" << endl;
    printSeparator('-', 50);
    cout << " " << left << setw(10) << "Simpul"
         << setw(12) << "Derajat"
         << setw(20) << "Kategori" << endl;
    printSeparator('-', 50);

    vector<int> pendantAsli;
    for (int i = 0; i < V; i++) {
        string kategori;
        if (derajat[i] == 0)      kategori = "Terpencil (Isolated)";
        else if (derajat[i] == 1) { kategori = "PENDANT"; pendantAsli.push_back(i); }
        else                      kategori = "Non-Pendant";

        cout << " " << setw(10) << i
             << setw(12) << derajat[i]
             << kategori << endl;
    }

    cout << "\n SIMPUL PENDANT PADA GRAF ASLI: ";
    if (pendantAsli.empty())
        cout << "(tidak ada - semua simpul berderajat >= 2)" << endl;
    else {
        for (int p : pendantAsli) cout << p << " ";
        cout << endl;
    }

    // Verifikasi Lemma Jabat Tangan (Handshaking Theorem): Sigma d(v) = 2|E|
    int totalDerajat = 0, totalEdge = 0;
    for (int i = 0; i < V; i++) totalDerajat += derajat[i];
    for (int i = 0; i < V; i++)
        for (int j = i + 1; j < V; j++)
            if (graph[i][j] != 0) totalEdge++;

    cout << "\n VERIFIKASI LEMMA JABAT TANGAN (Handshaking Theorem):" << endl;
    printSeparator('-', 50);
    cout << " Jumlah total derajat = " << totalDerajat << endl;
    cout << " Jumlah edge |E|      = " << totalEdge << endl;
    cout << " 2 x |E|              = " << 2 * totalEdge << endl;
    cout << " Status: "
         << (totalDerajat == 2 * totalEdge ? "TERBUKTI BENAR" : "ERROR") << endl;
}

// ============================================================
//  SOAL B : FUNGSI PENCARIAN PENDANT DALAM GRAF BERBOBOT
//  Langkah:
//   1. Hitung derajat tiap simpul dari adjacency matrix
//   2. Simpul berderajat 1 -> PENDANT
//   3. Simpul berderajat 0 -> ISOLATED
// ============================================================
void soalB(int graph[V][V]) {
    printBanner("SOAL B: FUNGSI PENCARIAN PENDANT GRAF BERBOBOT");

    cout << "\n Algoritma pencarian pendant:" << endl;
    cout << "  1. Hitung derajat tiap simpul dari adjacency matrix" << endl;
    cout << "  2. Simpul dengan derajat = 1 adalah PENDANT" << endl;
    cout << "  3. Simpul dengan derajat = 0 adalah ISOLATED\n" << endl;

    printSeparator('-', 65);
    cout << " " << left
         << setw(10) << "Simpul"
         << setw(12) << "Derajat"
         << setw(15) << "Pendant?"
         << "Tetangga (Bobot)" << endl;
    printSeparator('-', 65);

    vector<int> pendantList;
    for (int i = 0; i < V; i++) {
        int deg = 0;
        vector<pair<int,int>> tetangga;
        for (int j = 0; j < V; j++) {
            if (graph[i][j] != 0) {
                deg++;
                tetangga.push_back({j, graph[i][j]});
            }
        }
        bool isPendant = (deg == 1);
        if (isPendant) pendantList.push_back(i);

        cout << " " << setw(10) << i
             << setw(12) << deg
             << setw(15) << (isPendant ? "YA (Pendant)" : "Tidak");
        for (auto& nb : tetangga)
            cout << "[" << nb.first << ":w=" << nb.second << "] ";
        cout << endl;
    }

    cout << "\n HASIL: Simpul Pendant = { ";
    if (pendantList.empty()) cout << "(kosong) ";
    for (int p : pendantList) cout << p << " ";
    cout << "}" << endl;
    cout << " Jumlah simpul pendant: " << pendantList.size() << endl;
}

// ============================================================
//  SOAL C : MST DENGAN ALGORITMA PRIM + PENDANT PADA MST
//  Referensi: "Graf terhubung tanpa siklus disebut pohon"
//  MST = pohon rentang minimum.
//
//  Hasil Prim mulai dari simpul 0:
//   parent[] = [-1, 0, 0, 1, 1, 7, 7, 3]
//   Edge MST : 0-1(4), 0-2(3), 1-3(5), 1-4(6), 3-7(2), 7-5(1), 7-6(3)
//   Total bobot = 24
//   Pendant MST = {2, 4, 5, 6}
// ============================================================

// Pilih simpul dengan key minimum yang belum masuk MST
int minKey(int key[], bool mstSet[]) {
    int minVal = INF, minIndex = -1;
    for (int v = 0; v < V; v++) {
        if (!mstSet[v] && key[v] < minVal) {
            minVal = key[v];
            minIndex = v;
        }
    }
    return minIndex;
}

// Algoritma Prim: menghasilkan array parent[] pembentuk MST
void primMST(int graph[V][V], int parent[]) {
    int key[V];
    bool mstSet[V];

    for (int i = 0; i < V; i++) {
        key[i] = INF;
        mstSet[i] = false;
        parent[i] = -1;
    }
    key[0] = 0;   // mulai dari simpul 0

    for (int count = 0; count < V - 1; count++) {
        int u = minKey(key, mstSet);
        mstSet[u] = true;
        for (int v = 0; v < V; v++) {
            if (graph[u][v] && !mstSet[v] && graph[u][v] < key[v]) {
                parent[v] = u;
                key[v] = graph[u][v];
            }
        }
    }
}

// Bangun adjacency matrix MST dari array parent[]
void bangunMatrixMST(int parent[], int mstGraph[V][V], int originalGraph[V][V]) {
    for (int i = 0; i < V; i++)
        for (int j = 0; j < V; j++)
            mstGraph[i][j] = 0;

    for (int i = 1; i < V; i++) {
        if (parent[i] != -1) {
            int bobot = originalGraph[parent[i]][i];
            mstGraph[parent[i]][i] = bobot;
            mstGraph[i][parent[i]] = bobot;
        }
    }
}

void soalC(int graph[V][V]) {
    printBanner("SOAL C: MST ALGORITMA PRIM + PENDANT PADA MST");

    int parent[V];
    primMST(graph, parent);

    // Tampilkan edge-edge MST beserta total bobot
    int totalBobot = 0;
    cout << "\n " << left << setw(12) << "Edge"
         << setw(10) << "Bobot" << "Keterangan" << endl;
    printSeparator('-', 55);
    for (int i = 1; i < V; i++) {
        if (parent[i] != -1) {
            int bobot = graph[parent[i]][i];
            totalBobot += bobot;
            cout << " " << setw(12) << (to_string(parent[i]) + "-" + to_string(i))
                 << setw(10) << bobot;
            if (bobot <= 3) cout << "<-- bobot kecil (prioritas MST)";
            cout << endl;
        }
    }
    printSeparator('-', 55);
    cout << " Total Bobot MST: " << totalBobot << endl;

    // Bangun & tampilkan matrix MST
    int mstGraph[V][V];
    bangunMatrixMST(parent, mstGraph, graph);
    tampilkanMatrix(mstGraph, "Adjacency Matrix MST:");

    // Identifikasi pendant pada MST (leaf node = derajat 1)
    cout << "\n IDENTIFIKASI PENDANT PADA MST:" << endl;
    printSeparator('-', 60);
    cout << " " << left << setw(10) << "Simpul"
         << setw(14) << "Derajat MST" << "Status" << endl;
    printSeparator('-', 60);

    vector<int> pendantMST;
    vector<int> derajatMST = hitungDerajat(mstGraph);
    for (int i = 0; i < V; i++) {
        string status;
        if (derajatMST[i] == 1) {
            status = "PENDANT (leaf / terminal node)";
            pendantMST.push_back(i);
        } else if (derajatMST[i] == 0) {
            status = "Isolated";
        } else {
            status = "Internal node (d=" + to_string(derajatMST[i]) + ")";
        }
        cout << " " << setw(10) << i
             << setw(14) << derajatMST[i] << status << endl;
    }

    cout << "\n Simpul Pendant pada MST: { ";
    for (int p : pendantMST) cout << p << " ";
    cout << "}" << endl;
    cout << " Jumlah pendant di MST: " << pendantMST.size() << endl;

    // Verifikasi MST adalah pohon: jumlah edge = n - 1
    int edgeMST = 0;
    for (int i = 0; i < V; i++)
        for (int j = i + 1; j < V; j++)
            if (mstGraph[i][j] != 0) edgeMST++;

    cout << "\n VERIFIKASI MST ADALAH POHON:" << endl;
    cout << " Jumlah simpul (n) = " << V << endl;
    cout << " Jumlah edge MST   = " << edgeMST << " (harus = n-1 = " << V - 1 << ")" << endl;
    cout << " Status: "
         << (edgeMST == V - 1 ? "VALID POHON RENTANG" : "ERROR") << endl;
}

// ============================================================
//  SOAL D : ANALISIS HUBUNGAN PENDANT GRAF ASLI vs MST
// ============================================================
void soalD(int graph[V][V]) {
    printBanner("SOAL D: ANALISIS PENDANT GRAF ASLI vs MST");

    // Pendant graf asli
    vector<int> degAsli = hitungDerajat(graph);
    vector<int> pendantAsli;
    for (int i = 0; i < V; i++)
        if (degAsli[i] == 1) pendantAsli.push_back(i);

    // Pendant MST
    int parent[V];
    primMST(graph, parent);
    int mstGraph[V][V];
    bangunMatrixMST(parent, mstGraph, graph);
    vector<int> degMST = hitungDerajat(mstGraph);
    vector<int> pendantMST;
    for (int i = 0; i < V; i++)
        if (degMST[i] == 1) pendantMST.push_back(i);

    cout << "\n PERBANDINGAN DERAJAT SIMPUL: Graf Asli vs MST" << endl;
    printSeparator('-', 70);
    cout << " " << left
         << setw(10) << "Simpul"
         << setw(14) << "Derajat Asli"
         << setw(14) << "Derajat MST"
         << "Perubahan Status" << endl;
    printSeparator('-', 70);

    for (int i = 0; i < V; i++) {
        string statusAsli = (degAsli[i] == 1) ? "Pendant" :
                            (degAsli[i] == 0) ? "Isolated" : "Non-Pendant";
        string statusMST  = (degMST[i] == 1) ? "Pendant" :
                            (degMST[i] == 0) ? "Isolated" : "Non-Pendant";
        string perubahan = (statusAsli == statusMST)
                           ? ("Tetap " + statusMST)
                           : (statusAsli + " -> " + statusMST);

        cout << " " << setw(10) << i
             << setw(14) << degAsli[i]
             << setw(14) << degMST[i]
             << perubahan << endl;
    }

    cout << "\n RINGKASAN:" << endl;
    printSeparator('-', 55);
    cout << " Pendant pada Graf Asli : { ";
    if (pendantAsli.empty()) cout << "kosong (tidak ada) ";
    for (int p : pendantAsli) cout << p << " ";
    cout << "} (" << pendantAsli.size() << " simpul)" << endl;

    cout << " Pendant pada MST       : { ";
    for (int p : pendantMST) cout << p << " ";
    cout << "} (" << pendantMST.size() << " simpul)" << endl;

    // Total bobot graf asli vs MST
    int bobotAsli = 0, bobotMST = 0;
    for (int i = 0; i < V; i++)
        for (int j = i + 1; j < V; j++) {
            if (graph[i][j] != 0)    bobotAsli += graph[i][j];
            if (mstGraph[i][j] != 0) bobotMST  += mstGraph[i][j];
        }

    cout << "\n" << string(65, '=') << endl;
    cout << " KESIMPULAN ANALISIS (Soal D):" << endl;
    cout << string(65, '=') << endl;
    cout << R"(
 1. PENDANT GRAF ASLI vs MST
    - Graf asli TIDAK memiliki pendant (semua simpul derajat >= 2),
      karena jaringan saling terhubung dengan redundansi.
    - MST memiliki 4 pendant: {2, 4, 5, 6}. Keempatnya menjadi
      leaf node karena Prim hanya memilih jalur termurah.
    - Simpul non-pendant di MST {0,1,3,7}; simpul 7 adalah
      central node (derajat 3) sebagai pusat distribusi.

 2. PERAN PENDANT DALAM OPTIMASI JARINGAN
    - Pendant di MST = endpoint jaringan optimal, hanya butuh
      1 koneksi kabel. Cocok sebagai lokasi terminal/cabang.
    - Simpul derajat tinggi (mis. simpul 7) menjadi central node
      yang menghubungkan cabang-cabang utama.

 3. IMPLIKASI PRAKTIS (efisiensi vs ketahanan)
)";
    cout << "    - Total bobot graf asli = " << bobotAsli
         << " km, total bobot MST = " << bobotMST << " km." << endl;
    cout << R"(    - MST lebih EFISIEN biaya, namun pendant rawan terisolasi
      jika satu edge putus -> perlu edge cadangan (redundansi).
    - Simpul non-pendant adalah titik kritis yang membutuhkan
      perlindungan ekstra karena melayani banyak jalur.

 KESIMPULAN: Gunakan MST sebagai backbone (hemat biaya), lalu
 tambahkan koneksi cadangan pada simpul pendant {2,4,5,6} untuk
 meningkatkan ketahanan jaringan.
)" << endl;
}

// ============================================================
//  MAIN PROGRAM
// ============================================================
int main() {
    cout << "\n";
    printSeparator('*');
    cout << "        TUGAS 1 - GRAF DAN AUTOMATA" << endl;
    cout << "   Matakuliah: Graph 2106.6.001 - ITATS Surabaya" << endl;
    cout << "   Dosen: Dr. Dian Puspita Hapsari, S.Kom. M.Kom." << endl;
    printSeparator('*');

    // Inisialisasi Graf Berbobot (adjacency matrix simetris)
    // Edge: (0,1):4 (0,2):3 (1,3):5 (1,4):6 (2,5):7
    //       (2,6):8 (3,7):2 (4,7):9 (5,7):1 (6,7):3
    int graph[V][V] = {
        //  0  1  2  3  4  5  6  7
        {  0, 4, 3, 0, 0, 0, 0, 0 }, // 0
        {  4, 0, 0, 5, 6, 0, 0, 0 }, // 1
        {  3, 0, 0, 0, 0, 7, 8, 0 }, // 2
        {  0, 5, 0, 0, 0, 0, 0, 2 }, // 3
        {  0, 6, 0, 0, 0, 0, 0, 9 }, // 4
        {  0, 0, 7, 0, 0, 0, 0, 1 }, // 5
        {  0, 0, 8, 0, 0, 0, 0, 3 }, // 6
        {  0, 0, 0, 2, 9, 1, 3, 0 }  // 7
    };

    soalA(graph);
    cout << "\n";
    soalB(graph);
    cout << "\n";
    soalC(graph);
    cout << "\n";
    soalD(graph);

    printSeparator('*');
    cout << "                    PROGRAM SELESAI" << endl;
    printSeparator('*');
    cout << endl;

    return 0;
}
