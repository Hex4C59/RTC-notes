#include "../submit/739.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, const std::vector<int>& expected) {
        const auto label = show(values);
        t.eq(Solution().dailyTemperatures(values), expected, label);
    };

    check({72, 70, 70, 73, 71}, {3, 2, 1, 0, 0});
    check({30}, {0});
    check({100, 100}, {0, 0});
    check({31, 30, 31}, {0, 1, 0});
    check(std::vector<int>(100000, 100), std::vector<int>(100000, 0));
    for (int trial = 0; trial < 420; ++trial) {
        auto a = t.numbers(t.number(1, 50), 30, 100);
        std::vector<int> expected(a.size());
        for (std::size_t i = 0; i < a.size(); ++i)
            for (std::size_t j = i + 1; j < a.size(); ++j)
                if (a[j] > a[i]) {
                    expected[i] = static_cast<int>(j - i);
                    break;
                }
        check(a, expected);
    }
    return t.finish();
}
