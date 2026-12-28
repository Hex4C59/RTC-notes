#include "../submit/274.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().hIndex(values), expected, label);
    };

    check({3, 0, 6, 1, 5}, 3);
    check({0}, 0);
    check({1000}, 1);
    check({2, 2}, 2);
    check({1, 1, 1}, 1);
    check(std::vector<int>(5000, 1000), 1000);
    for (int trial = 0; trial < 350; ++trial) {
        auto a = t.numbers(t.number(1, 50), 0, 70);
        int best = 0;
        for (int h = 1; h <= static_cast<int>(a.size()); ++h) {
            int tally = 0;
            for (int value : a)
                if (value >= h) ++tally;
            if (tally >= h) best = h;
        }
        check(a, best);
    }
    return t.finish();
}
