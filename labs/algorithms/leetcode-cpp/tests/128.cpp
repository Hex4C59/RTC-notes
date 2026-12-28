#include "../submit/128.hpp"
#include "../common/check.hpp"
#include <numeric>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().longestConsecutive(values), expected, label);
    };

    check({8, 3, 1, 2, 2, 9}, 3);
    check({}, 0);
    check({1, 1}, 1);
    check({-1, 1, 0}, 3);
    check({-1000000000, 1000000000}, 1);
    std::vector<int> line(100000);
    std::iota(line.begin(), line.begin() + 50000, 1);
    check(line, 50001);
    for (int i = 0; i < 350; ++i) {
        auto a = t.numbers(t.number(0, 60), -20, 20);
        auto sorted = a;
        std::sort(sorted.begin(), sorted.end());
        int best = 0, streak = 0, previous = 0;
        for (int value : sorted) {
            if (streak && previous == value) continue;
            streak = streak && previous + 1 == value ? streak + 1 : 1;
            previous = value;
            best = std::max(best, streak);
        }
        check(a, best);
    }
    return t.finish();
}
