#include "../submit/LCR120.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> data) {
        const auto original = data;
        int id = Solution().findRepeatDocument(data);
        t.require(std::count(original.begin(), original.end(), id) >= 2,
                  show(original) + " reported " + show(id));
        std::sort(data.begin(), data.end());
        auto sorted = original;
        std::sort(sorted.begin(), sorted.end());
        t.eq(data, sorted, "lost id " + show(original));
    };
    check({3, 0, 1, 2, 2});
    check({0, 0});
    check({1, 1});
    check({1, 2, 1, 2});
    check({2, 2, 2});
    check({1, 0, 3, 3});
    check({1, 2, 0, 0});
    std::vector<int> longCycle(100000);
    for (int i = 0; i < 99999; ++i)
        longCycle[i] = (i + 1) % 99999;
    longCycle[99999] = 1234;
    check(longCycle);
    for (int trial = 0; trial < 410; ++trial) {
        int n = t.number(2, 90);
        auto input = t.numbers(n, 0, n - 1);
        input.back() = input[0];
        check(input);
    }
    return t.finish();
}
