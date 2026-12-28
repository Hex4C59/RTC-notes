#include "../submit/210.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Edges = std::vector<std::vector<int>>;
    auto check = [&](int n, Edges edges, bool possible) {
        std::string label = "n=" + show(n) + " edges=" + show(edges);

        auto saved = edges;
        auto order = Solution().findOrder(n, edges);
        if (!possible) {
            t.require(order.empty(), label + " has a cycle");
            return;
        }
        t.eq(static_cast<int>(order.size()), n, label);
        std::vector<int> position(n, -1);
        for (int i = 0; i < n; ++i) {
            int id = order[i];
            t.require(id >= 0 && id < n && position[id] == -1,
                      label + " course missing or duplicated");
            position[id] = i;
        }
        for (const auto& edge : saved)
            t.require(position[edge[1]] < position[edge[0]],
                      label + " violated " + show(edge));
    };
    check(1, {}, true);
    check(2, {{1, 0}}, true);
    check(2, {{0, 1}, {1, 0}}, false);
    check(3, {{1, 0}, {2, 1}, {1, 2}}, false);
    check(4, {{2, 0}, {2, 1}, {3, 2}}, true);
    check(5, {{1, 0}, {3, 2}, {2, 3}}, false);
    Edges chain;
    for (int i = 1; i < 2000; ++i)
        chain.push_back({i, i - 1});
    check(2000, chain, true);
    chain.push_back({0, 1999});
    check(2000, chain, false);

    Edges dense;
    for (int i = 0; i < 160; ++i)
        for (int j = 0; j < 160; ++j)
            if (i != j) dense.push_back({i, j});
    check(160, dense, false);

    for (int trial = 0; trial < 190; ++trial) {
        int n = t.number(1, 7);
        Edges edges;
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j)
                if (i != j && t.number(0, 5) == 0) edges.push_back({i, j});
        std::vector<int> position(n);
        for (int i = 0; i < n; ++i)
            position[i] = i;
        bool possible = false;
        do {
            bool ok = true;
            for (const auto& edge : edges) {
                if (position[edge[0]] <= position[edge[1]]) {
                    ok = false;
                    break;
                }
            }
            if (ok) {
                possible = true;
                break;
            }
        } while (std::next_permutation(position.begin(), position.end()));
        check(n, edges, possible);
    }
    return t.finish();
}
