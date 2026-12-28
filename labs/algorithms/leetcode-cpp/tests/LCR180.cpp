#include "../submit/LCR180.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int target) {
        std::vector<std::vector<int>> expected;
        for (int length = 2; 1LL * length * (length + 1) / 2 <= target; ++length) {
            int offset = length * (length - 1) / 2;
            if ((target - offset) % length != 0) continue;
            int start = (target - offset) / length;
            expected.emplace_back();
            for (int step = 0; step < length; ++step)
                expected.back().push_back(start + step);
        }
        std::sort(expected.begin(), expected.end());
        t.eq(Solution().fileCombination(target), expected, show(target));
    };
    for (int target = 1; target <= 2200; ++target)
        check(target);
    check(99999);
    check(100000);
    return t.finish();
}
