#include "../submit/75.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, const std::vector<int>& expected) {
        const auto label = show(values);
        Solution().sortColors(values);
        t.eq(values, expected, label);
    };

    check({2, 0, 2, 1, 0}, {0, 0, 1, 2, 2});
    check({2}, {2});
    check({1, 2, 0}, {0, 1, 2});
    check({1, 1}, {1, 1});
    check(std::vector<int>(300, 0), std::vector<int>(300, 0));
    for (int trial = 0; trial < 400; ++trial) {
        auto a = t.numbers(t.number(1, 50), 0, 2);
        auto b = a;
        std::sort(b.begin(), b.end());
        check(a, b);
    }
    return t.finish();
}
