#include "../submit/LCR164.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        auto label = show(values);
        auto before = values;
        auto actual = Solution().crackPassword(values);
        std::sort(before.begin(), before.end());
        std::string minimum;
        do {
            std::string joined;
            for (int num : before)
                joined += std::to_string(num);
            if (minimum.empty() || joined < minimum) minimum = joined;
        } while (std::next_permutation(before.begin(), before.end()));
        t.eq(actual, minimum, label);
    };
    check({3, 30, 0, 34});
    check({0, 0, 0});
    check({121, 12});
    check({INT_MAX, 0});
    check({10, 2});
    check({12, 1212});
    check({2});
    for (int trial = 0; trial < 230; ++trial) {
        auto values = t.numbers(t.number(1, 7), 0, 130);
        check(values);
    }
    std::vector<int> large(100, 0);
    t.eq(Solution().crackPassword(large), std::string(100, '0'), "all zero");
    return t.finish();
}
