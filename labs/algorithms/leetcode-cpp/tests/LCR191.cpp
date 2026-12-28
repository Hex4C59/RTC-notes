#include "../submit/LCR191.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        std::vector<int> expected(values.size(), 1);
        for (std::size_t i = 0; i < values.size(); ++i) {
            long long product = 1;
            for (std::size_t j = 0; j < values.size(); ++j)
                if (i != j) product *= values[j];
            expected[i] = static_cast<int>(product);
        }
        t.eq(Solution().statisticalResult(values), expected, show(values));
    };
    check({2, 4, 6, 8, 10});
    check({1, 2, 3});
    check({0, 4, 0});
    check({5});
    check({});
    for (int trial = 0; trial < 500; ++trial)
        check(t.numbers(t.number(0, 12), 0, 3));

    return t.finish();
}
