#include "../submit/33.hpp"
#include "../common/check.hpp"
#include <numeric>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int goal) {
        auto pos = std::find(a.begin(), a.end(), goal);
        int expected = pos == a.end() ? -1 : static_cast<int>(pos - a.begin());
        t.eq(Solution().search(a, goal), expected, show(a) + " target=" + show(goal));
    };
    check({6, 8, 9, 1, 3, 5}, 3);
    check({9}, 1);
    check({3, 1}, 1);
    check({1, 2, 3}, 1);
    check({6, 1, 2, 3, 4}, 6);
    std::vector<int> many(5000);
    std::iota(many.begin(), many.end(), -2500);
    std::rotate(many.begin(), many.end() - 1, many.end());
    check(many, 2499);
    for (int trial = 0; trial < 500; ++trial) {
        int n = t.number(1, 48);
        std::vector<int> a(n);
        int value = -100;
        for (int& v : a) {
            value += t.number(1, 5);
            v = value;
        }
        std::rotate(a.begin(), a.begin() + t.number(0, n - 1), a.end());
        check(a, a[t.number(0, n - 1)]);
        check(a, t.number(-110, 60));
    }
    return t.finish();
}
