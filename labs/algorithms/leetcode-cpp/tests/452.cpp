#include "../submit/452.hpp"
#include "../common/check.hpp"
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Ranges = std::vector<std::vector<int>>;
    auto check = [&](Ranges a) {
        auto label = show(a);
        int n = static_cast<int>(a.size()), best = n;
        for (int mask = 1; mask < (1 << n); ++mask) {
            int count = 0;
            for (int j = 0; j < n; ++j)
                if (mask & (1 << j)) ++count;
            bool ok = true;
            for (const auto& target : a) {
                bool hit = false;
                for (int j = 0; j < n; ++j)
                    if ((mask & (1 << j)) && a[j][1] >= target[0] && a[j][1] <= target[1])
                        hit = true;
                if (!hit) {
                    ok = false;
                    break;
                }
            }
            if (ok) best = std::min(best, count);
        }
        t.eq(Solution().findMinArrowShots(a), best, label);
    };
    check({{5, 8}, {1, 3}, {3, 6}, {7, 9}});
    check({{1, 2}});
    check({{1, 2}, {2, 3}});
    check({{1, 4}, {3, 5}, {5, 7}});
    check({{INT_MIN, INT_MIN + 1}, {INT_MAX - 1, INT_MAX}});
    check({{1, 10}, {2, 3}, {5, 6}});
    Ranges many(100000, {INT_MIN, INT_MAX});
    t.eq(Solution().findMinArrowShots(many), 1, "equal");
    for (int trial = 0; trial < 260; ++trial) {
        Ranges a;
        int n = t.number(1, 8);
        for (int i = 0; i < n; ++i) {
            int x = t.number(-12, 12);
            a.push_back({x, x + t.number(1, 8)});
        }
        check(a);
    }
    return t.finish();
}
