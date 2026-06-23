// ============================================================
//  TUGAS 1 - GRAF DAN AUTOMATA - SOAL C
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

void soalC(int graph[V][V]) {
    printBanner("SOAL C: MST ALGORITMA PRIM + PENDANT PADA MST");

    int parent[V];
    primMST(graph, parent);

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

    int mstGraph[V][V];
    bangunMatrixMST(parent, mstGraph, graph);
    tampilkanMatrix(mstGraph, "Adjacency Matrix MST:");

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
    soalC(graph);
    return 0;
}
