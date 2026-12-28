#include "../submit/31.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, const std::vector<int>& expected) {
        const auto label = show(values);
        Solution().nextPermutation(values);
        t.eq(values, expected, label);
    };

    check({1, 3, 2}, {2, 1, 3});
    check({1}, {1});
    check({3, 2, 1}, {1, 2, 3});
    check({1, 5, 5}, {5, 1, 5});
    check({2, 2}, {2, 2});
    check(std::vector<int>(100, 0), std::vector<int>(100, 0));
    for (int trial = 0; trial < 550; ++trial) {
        auto a = t.numbers(t.number(1, 15), 0, 6);
        auto b = a;
        std::next_permutation(b.begin(), b.end());
        check(a, b);
    }
    return t.finish();
}
