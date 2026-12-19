// Title: Crivo Linear (SPF)
// Desc: Encontra todos os primos até N em tempo linear e calcula o menor fator primo (SPF) para fatoração rápida.
// Time: $O(N)$ pré-processamento, $O(\log X)$ fatoração
// Space: $O(N)$

#include <bits/stdc++.h>
using namespace std;

struct Sieve {
    int n;
    vector<int> spf;    // spf[x] = menor fator primo de x
    vector<int> primes;

    explicit Sieve(int n_) : n(n_), spf(n_ + 1, 0) {
        for (int i = 2; i <= n; ++i) {
            if (spf[i] == 0) {
                spf[i] = i;
                primes.push_back(i);
            }
            for (int p : primes) {
                if (p > spf[i] || 1LL * i * p > n) break;
                spf[i * p] = p;
            }
        }
    }

    bool is_prime(int x) const { return x >= 2 && spf[x] == x; }

    vector<pair<int, int>> factorize(int x) const {
        vector<pair<int, int>> factors;
        while (x > 1) {
            int p = spf[x], cnt = 0;
            while (x % p == 0) {
                x /= p;
                ++cnt;
            }
            factors.push_back({p, cnt});
        }
        return factors;
    }
};
