// Title: Segment Tree (Iterativa)
// Desc: Árvore de segmentos compacta para atualização pontual e consulta associativa em intervalo [l, r).
// Time: $O(N)$ build, $O(\log N)$ update e query
// Space: $O(N)$

#include <bits/stdc++.h>
using namespace std;

template <typename T, typename Merge = plus<T>>
struct SegTree {
    int n;
    T id;
    Merge merge;
    vector<T> tree;

    SegTree(int n_, T id_ = T{}, Merge merge_ = Merge{})
        : n(n_), id(id_), merge(merge_), tree(2 * n_, id_) {}

    void build(const vector<T>& a) {
        for (int i = 0; i < n; ++i) tree[n + i] = a[i];
        for (int i = n - 1; i > 0; --i) {
            tree[i] = merge(tree[i << 1], tree[i << 1 | 1]);
        }
    }

    // Define a[pos] = val (0-indexed)
    void update(int pos, T val) {
        for (tree[pos += n] = val; pos > 1; pos >>= 1) {
            tree[pos >> 1] = merge(tree[pos & ~1], tree[pos | 1]);
        }
    }

    // Consulta no intervalo semiaberto [l, r)
    T query(int l, int r) const {
        T res_l = id, res_r = id;
        for (l += n, r += n; l < r; l >>= 1, r >>= 1) {
            if (l & 1) res_l = merge(res_l, tree[l++]);
            if (r & 1) res_r = merge(tree[--r], res_r);
        }
        return merge(res_l, res_r);
    }
};
