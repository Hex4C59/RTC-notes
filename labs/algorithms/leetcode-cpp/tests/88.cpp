#include "../submit/88.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> first, std::vector<int> second) {
        std::string input = show(first) + " + " + show(second);
        auto expected = first;
        expected.insert(expected.end(), second.begin(), second.end());
        std::sort(expected.begin(), expected.end());
        int m = static_cast<int>(first.size()), n = static_cast<int>(second.size());
        first.resize(m + n, 0);
        Solution().merge(first, m, second, n);
        t.eq(first, expected, input);
    };
    check({2, 5}, {1, 4});
    check({}, {-7});
    check({3}, {});
    check({2}, {1});
    check({0, 1}, {0, 1});
    check({-1000000000}, {1000000000});
    check(std::vector<int>(100, 7), std::vector<int>(100, -7));
    for (int trial = 0; trial < 400; ++trial) {
        auto first = t.numbers(t.number(0, 25), -8, 8);
        auto second = t.numbers(t.number(first.empty() ? 1 : 0, 25), -8, 8);
        std::sort(first.begin(), first.end());
        std::sort(second.begin(), second.end());
        check(first, second);
    }
    return t.finish();
}
