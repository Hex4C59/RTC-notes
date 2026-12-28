#include "../submit/219.hpp"
#include "../common/check.hpp"
#include <numeric>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int gap) {
        bool expected = false;
        for (int i = 0; i < static_cast<int>(a.size()); ++i)
            for (int j = 0; j < i; ++j)
                if (i - j <= gap && a[i] == a[j]) expected = true;
        t.eq(Solution().containsNearbyDuplicate(a, gap), expected,
             show(a) + " k=" + show(gap));
    };
    check({5, 2, 3, 5, 5}, 1);
    check({1}, 0);
    check({2, 2}, 0);
    check({3, 4, 3}, 2);
    check({-1, 2, -1}, 1);
    std::vector<int> line(100000);
    std::iota(line.begin(), line.end(), -400);
    t.eq(Solution().containsNearbyDuplicate(line, 100000), false, "no repeats");
    for (int i = 0; i < 400; ++i) {
        auto a = t.numbers(t.number(1, 50), -10, 10);
        check(a, t.number(0, 20));
    }
    return t.finish();
}
