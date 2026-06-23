// ============================================================
//  TUGAS 1 - GRAF DAN AUTOMATA - SOAL B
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
    soalB(graph);
    return 0;
}
