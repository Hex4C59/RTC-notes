#include "../submit/162.hpp"
#include "../common/check.hpp"
#include <numeric>
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a) {
        auto saved = a;
        int n = static_cast<int>(a.size());
        int pos = Solution().findPeakElement(a);
        bool ok = pos >= 0 && pos < n && (pos == 0 || saved[pos] > saved[pos - 1]) &&
                  (pos + 1 == n || saved[pos] > saved[pos + 1]);
        t.require(ok, show(saved) + " returned=" + show(pos));
    };
    check({1, 4, 2, 3, 6, 5});
    check({INT_MIN});
    check({2, 1});
    check({1, 2, 3});
    check({INT_MIN, INT_MAX, INT_MIN});
    std::vector<int> many(1000);
    std::iota(many.begin(), many.end(), -500);
    check(many);
    for (int trial = 0; trial < 500; ++trial) {
        auto a = t.numbers(t.number(1, 45), -50, 50);
        a.erase(std::unique(a.begin(), a.end()), a.end());
        check(a);
    }
    return t.finish();
}
