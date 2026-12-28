#include "../submit/207.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Edges = std::vector<std::vector<int>>;
    auto check = [&](int n, Edges edges, bool possible) {
        std::string label = "n=" + show(n) + " edges=" + show(edges);
        t.eq(Solution().canFinish(n, edges), possible, label);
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

    check(1, {{0, 0}}, false);
    Edges wide;
    for (int i = 0; i < 5000; ++i)
        wide.push_back({i / 100 + 100, i % 100});
    check(150, wide, true);

    for (int trial = 0; trial < 190; ++trial) {
        int n = t.number(1, 7);
        Edges edges;
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < n; ++j)
                if (t.number(0, 5) == 0) edges.push_back({i, j});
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
