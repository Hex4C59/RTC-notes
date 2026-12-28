#include "../submit/LCR152.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, bool expected) {
        const auto label = show(values);
        t.eq(Solution().verifyTreeOrder(values), expected, label);
    };

    check({}, true);
    check({5}, true);
    check({2, 6, 4, 9, 7}, true);
    check({2, 9, 4, 7}, false);
    check({INT_MIN, INT_MAX, 0}, true);
    check({INT_MAX, INT_MIN, 0}, false);
    for (int n = 1; n <= 8; ++n) {
        std::vector<int> a;
        for (int i = 0; i < n; ++i)
            a.push_back(i);
        do {
            auto possible = [&](auto& self, int first, int end) -> bool {
                if (end - first < 2) return true;
                int root = a[end - 1];
                int cut = first;
                while (cut < end - 1 && a[cut] < root)
                    ++cut;
                for (int i = cut; i < end - 1; ++i)
                    if (a[i] < root) return false;
                return self(self, first, cut) && self(self, cut, end - 1);
            };
            check(a, possible(possible, 0, n));
        } while (std::next_permutation(a.begin(), a.end()));
    }
    std::vector<int> sorted;
    for (int i = 0; i < 1000; ++i)
        sorted.push_back(i);
    check(sorted, true);
    std::reverse(sorted.begin(), sorted.end());
    check(sorted, true);
    return t.finish();
}
