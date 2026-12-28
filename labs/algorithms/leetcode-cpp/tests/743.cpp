#include "../submit/743.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Edges = std::vector<std::vector<int>>;
    auto check = [&](Edges edges, int n, int k, int expected) {
        auto label = show(edges) + " n=" + show(n) + " k=" + show(k);
        t.eq(Solution().networkDelayTime(edges, n, k), expected, label);
    };
    check({{1, 2, 8}, {1, 3, 2}, {3, 2, 1}, {2, 4, 3}, {3, 4, 9}}, 4, 1, 6);
    check({{1, 2, 8}, {1, 3, 2}, {3, 2, 1}}, 3, 1, 3);
    check({{1, 2, 1}}, 2, 2, -1);
    check({{1, 2, 0}, {2, 1, 0}}, 2, 1, 0);
    check({{1, 2, 4}, {1, 3, 5}}, 3, 1, 5);
    Edges chain;
    for (int i = 1; i < 100; ++i)
        chain.push_back({i, i + 1, 100});
    check(chain, 100, 1, 9900);
    Edges dense;
    for (int x = 1; x <= 100 && dense.size() < 6000; ++x)
        for (int y = 1; y <= 100 && dense.size() < 6000; ++y)
            if (x != y) dense.push_back({x, y, 1});
    check(dense, 100, 1, 1);
    for (int trial = 0; trial < 450; ++trial) {
        int n = t.number(2, 11), start = t.number(1, n);
        const int limit = 1000000;
        std::vector<std::vector<int>> dist(n + 1, std::vector<int>(n + 1, limit));
        Edges edges;
        for (int i = 1; i <= n; ++i) {
            dist[i][i] = 0;
            for (int j = 1; j <= n; ++j)
                if (i != j && t.number(0, 3) == 0) {
                    dist[i][j] = t.number(0, 100);
                    edges.push_back({i, j, dist[i][j]});
                }
        }
        if (edges.empty()) {
            edges.push_back({1, 2, 0});
            dist[1][2] = 0;
        }
        for (int via = 1; via <= n; ++via)
            for (int i = 1; i <= n; ++i)
                for (int j = 1; j <= n; ++j)
                    dist[i][j] = std::min(dist[i][j], dist[i][via] + dist[via][j]);
        int finish = 0;
        for (int j = 1; j <= n; ++j)
            finish = std::max(finish, dist[start][j]);
        check(edges, n, start, finish == limit ? -1 : finish);
    }
    return t.finish();
}
