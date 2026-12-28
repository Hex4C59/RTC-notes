#include "../submit/149.hpp"
#include "../common/check.hpp"
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Points = std::vector<std::vector<int>>;
    auto check = [&](Points points, int expected) {
        auto label = show(points);
        t.eq(Solution().maxPoints(points), expected, label);
    };
    check({{1, 1}, {-1, -1}, {3, 3}, {1, 4}}, 3);
    check({{0, 0}}, 1);
    check({{1, 3}, {1, -4}, {1, 1}}, 3);
    check({{0, 0}, {2, 1}, {3, 1}}, 2);
    check({{-10000, 10000}, {10000, -10000}, {0, 0}, {0, 10000}}, 3);
    Points line;
    for (int i = 0; i < 300; ++i)
        line.push_back({i - 100, -7});
    check(line, 300);
    for (int trial = 0; trial < 280; ++trial) {
        int n = t.number(1, 16);
        std::set<std::vector<int>> distinct;
        while (static_cast<int>(distinct.size()) < n)
            distinct.insert(t.numbers(2, -9, 9));
        Points points(distinct.begin(), distinct.end());
        int best = 1;
        for (int i = 0; i < n; ++i)
            for (int j = i + 1; j < n; ++j) {
                int total = 0;
                for (auto& p : points) {
                    long long left =
                        1LL * (p[0] - points[i][0]) * (points[j][1] - points[i][1]);
                    long long right =
                        1LL * (p[1] - points[i][1]) * (points[j][0] - points[i][0]);
                    if (left == right) ++total;
                }
                best = std::max(best, total);
            }
        check(points, best);
    }
    return t.finish();
}
