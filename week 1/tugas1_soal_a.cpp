// ============================================================
//  TUGAS 1 - GRAF DAN AUTOMATA - SOAL A
// ============================================================

#include <iostream>
#include <vector>
#include <climits>
#include <iomanip>
#include <string>

using namespace std;

const int V   = 8;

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
    soalA(graph);
    return 0;
}
