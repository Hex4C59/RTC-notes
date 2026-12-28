#include "../submit/547.hpp"
#include "../common/check.hpp"
#include <queue>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid roads, int expected) {
        auto label = show(roads);
        t.eq(Solution().findCircleNum(roads), expected, label);
    };
    check({{1}}, 1);
    check({{1, 1, 0, 0, 0},
           {1, 1, 1, 0, 0},
           {0, 1, 1, 0, 0},
           {0, 0, 0, 1, 1},
           {0, 0, 0, 1, 1}},
          2);
    check({{1, 0, 0}, {0, 1, 0}, {0, 0, 1}}, 3);
    check(Grid(3, std::vector<int>(3, 1)), 1);
    check({{1, 0, 0, 1}, {0, 1, 1, 0}, {0, 1, 1, 1}, {1, 0, 1, 1}}, 1);
    check(Grid(200, std::vector<int>(200, 1)), 1);
    Grid isolated(200, std::vector<int>(200));
    for (int i = 0; i < 200; ++i)
        isolated[i][i] = 1;
    check(isolated, 200);
    for (int trial = 0; trial < 300; ++trial) {
        int n = t.number(1, 32);
        Grid roads(n, std::vector<int>(n));
        for (int i = 0; i < n; ++i) {
            roads[i][i] = 1;
            for (int j = i + 1; j < n; ++j)
                roads[i][j] = roads[j][i] = t.number(0, 6) == 0;
        }
        std::vector<bool> reached(n);
        int groups = 0;
        for (int first = 0; first < n; ++first)
            if (!reached[first]) {
                ++groups;
                std::queue<int> q;
                q.push(first);
                reached[first] = true;
                while (!q.empty()) {
                    int x = q.front();
                    q.pop();
                    for (int y = 0; y < n; ++y)
                        if (roads[x][y] && !reached[y]) {
                            q.push(y);
                            reached[y] = true;
                        }
                }
            }
        check(roads, groups);
    }
    return t.finish();
}
