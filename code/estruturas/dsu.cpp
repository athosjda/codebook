// Title: Union-Find (DSU)
// Desc: Conjuntos disjuntos com compressão de caminho e união por tamanho.
// Time: $O(\alpha(N))$ amortizado por operação
// Space: $O(N)$

#include <bits/stdc++.h>
using namespace std;

struct DSU {
    vector<int> parent, sz;

    explicit DSU(int n) : parent(n), sz(n, 1) {
        iota(parent.begin(), parent.end(), 0);
    }

    int find(int v) {
        return parent[v] == v ? v : parent[v] = find(parent[v]);
    }

    bool unite(int a, int b) {
        a = find(a);
        b = find(b);
        if (a == b) return false;
        if (sz[a] < sz[b]) swap(a, b);
        parent[b] = a;
        sz[a] += sz[b];
        return true;
    }

    int size(int v) { return sz[find(v)]; }
};
