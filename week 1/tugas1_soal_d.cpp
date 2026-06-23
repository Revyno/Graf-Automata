// ============================================================
//  TUGAS 1 - GRAF DAN AUTOMATA - SOAL D
// ============================================================

#include <iostream>
#include <vector>
#include <climits>
#include <iomanip>
#include <string>

using namespace std;

const int V   = 8;
const int INF = INT_MAX;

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

vector<int> hitungDerajat(int graph[V][V]) {
    vector<int> derajat(V, 0);
    for (int i = 0; i < V; i++)
        for (int j = 0; j < V; j++)
            if (graph[i][j] != 0)
                derajat[i]++;
    return derajat;
}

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

void primMST(int graph[V][V], int parent[]) {
    int key[V];
    bool mstSet[V];

    for (int i = 0; i < V; i++) {
        key[i] = INF;
        mstSet[i] = false;
        parent[i] = -1;
    }
    key[0] = 0;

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

void soalD(int graph[V][V]) {
    printBanner("SOAL D: ANALISIS PENDANT GRAF ASLI vs MST");

    vector<int> degAsli = hitungDerajat(graph);
    vector<int> pendantAsli;
    for (int i = 0; i < V; i++)
        if (degAsli[i] == 1) pendantAsli.push_back(i);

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

int main() {
    int graph[V][V] = {
        {  0, 4, 3, 0, 0, 0, 0, 0 },
        {  4, 0, 0, 5, 6, 0, 0, 0 },
        {  3, 0, 0, 0, 0, 7, 8, 0 },
        {  0, 5, 0, 0, 0, 0, 0, 2 },
        {  0, 6, 0, 0, 0, 0, 0, 9 },
        {  0, 0, 7, 0, 0, 0, 0, 1 },
        {  0, 0, 8, 0, 0, 0, 0, 3 },
        {  0, 0, 0, 2, 9, 1, 3, 0 }
    };
    soalD(graph);
    return 0;
}
