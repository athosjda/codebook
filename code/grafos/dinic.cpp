// Title: Fluxo Máximo (Dinic)
// Desc: Calcula o fluxo máximo em uma rede direcionada usando grafo de níveis e fluxo bloqueante.
// Time: $O(E V^2)$ geral; $O(E \sqrt{V})$ em redes unitárias/bipartidas
// Space: $O(V + E)$

#include <bits/stdc++.h>
using namespace std;

using ll = long long;
constexpr ll INF = 4e18;

struct Dinic {
    struct Edge {
        int to, rev;
        ll cap;
    };

    int n;
    vector<vector<Edge>> adj;
    vector<int> level, ptr;

    explicit Dinic(int n_) : n(n_), adj(n_), level(n_), ptr(n_) {}

    void add_edge(int u, int v, ll cap) {
        adj[u].push_back({v, (int)adj[v].size(), cap});
        adj[v].push_back({u, (int)adj[u].size() - 1, 0});
    }

    bool bfs(int s, int t) {
        fill(level.begin(), level.end(), -1);
        queue<int> q;
        level[s] = 0;
        q.push(s);
        while (!q.empty()) {
            int u = q.front();
            q.pop();
            for (const auto& e : adj[u]) {
                if (e.cap > 0 && level[e.to] == -1) {
                    level[e.to] = level[u] + 1;
                    q.push(e.to);
                }
            }
        }
        return level[t] != -1;
    }

    ll dfs(int u, int t, ll pushed) {
        if (pushed == 0 || u == t) return pushed;
        for (int& cid = ptr[u]; cid < (int)adj[u].size(); ++cid) {
            auto& e = adj[u][cid];
            if (e.cap <= 0 || level[e.to] != level[u] + 1) continue;
            ll tr = dfs(e.to, t, min(pushed, e.cap));
            if (tr == 0) continue;
            e.cap -= tr;
            adj[e.to][e.rev].cap += tr;
            return tr;
        }
        return 0;
    }

    ll max_flow(int s, int t) {
        ll flow = 0;
        while (bfs(s, t)) {
            fill(ptr.begin(), ptr.end(), 0);
            while (ll pushed = dfs(s, t, INF)) {
                flow += pushed;
            }
        }
        return flow;
    }
};
