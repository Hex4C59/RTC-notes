#include "../submit/153.hpp"
#include "../common/check.hpp"
#include <numeric>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().findMin(values), expected, label);
    };

    check({5, 7, 9, 1, 3}, 1);
    check({-5}, -5);
    check({2, 1}, 1);
    check({1, 2, 3}, 1);
    check({3, 1, 2}, 1);
    std::vector<int> many(5000);
    std::iota(many.begin(), many.end(), -5000);
    check(many, -5000);
    for (int trial = 0; trial < 500; ++trial) {
        int n = t.number(1, 48);
        std::vector<int> a(n);
        int value = -100;
        for (int& v : a) {
            value += t.number(1, 5);
            v = value;
        }
        std::rotate(a.begin(), a.begin() + t.number(0, n - 1), a.end());
        check(a, *std::min_element(a.begin(), a.end()));
    }
    return t.finish();
}
