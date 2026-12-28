#include "../submit/238.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, const std::vector<int>& expected) {
        const auto label = show(values);
        t.eq(Solution().productExceptSelf(values), expected, label);
    };

    check({2, 0, 3, 4}, {0, 24, 0, 0});
    check({2, 3}, {3, 2});
    check({0, 0, 5}, {0, 0, 0});
    check({-2, 3, 4}, {12, -8, -6});
    check(std::vector<int>(100000, 1), std::vector<int>(100000, 1));
    for (int trial = 0; trial < 350; ++trial) {
        auto a = t.numbers(t.number(2, 10), -4, 4);
        std::vector<int> expected(a.size(), 1);
        for (std::size_t i = 0; i < a.size(); ++i) {
            for (std::size_t j = 0; j < a.size(); ++j)
                if (i != j) expected[i] *= a[j];
        }
        check(a, expected);
    }
    return t.finish();
}
