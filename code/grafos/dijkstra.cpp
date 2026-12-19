// Title: Dijkstra
// Desc: Encontra o menor caminho de uma origem para todos os vértices em grafos com pesos não-negativos.
// Time: $O((V + E) \log V)$
// Space: $O(V + E)$

#include <bits/stdc++.h>
using namespace std;

using ll = long long;
constexpr ll INF = 4e18;

// adj[u] contém pares {v, peso}
vector<ll> dijkstra(int src, const vector<vector<pair<int, ll>>>& adj) {
    int n = (int)adj.size();
    vector<ll> dist(n, INF);
    priority_queue<pair<ll, int>, vector<pair<ll, int>>, greater<>> pq;

    dist[src] = 0;
    pq.push({0, src});

    while (!pq.empty()) {
        auto [d, u] = pq.top();
        pq.pop();
        if (d > dist[u]) continue;

        for (auto [v, w] : adj[u]) {
            if (dist[u] + w < dist[v]) {
                dist[v] = dist[u] + w;
                pq.push({dist[v], v});
            }
        }
    }
    return dist;
}
