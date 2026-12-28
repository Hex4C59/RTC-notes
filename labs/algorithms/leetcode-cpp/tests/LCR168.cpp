#include "../submit/LCR168.hpp"
#include "../common/check.hpp"
#include <set>
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    std::set<int> all;
    for (long long a = 1; a <= INT_MAX; a *= 2) {
        for (long long b = a; b <= INT_MAX; b *= 3) {
            for (long long c = b; c <= INT_MAX; c *= 5)
                all.insert(static_cast<int>(c));
        }
    }
    t.require(all.size() >= 1690, "enough exact values");
    auto value = all.begin();
    for (int n = 1; n <= 1690; ++n, ++value)
        t.eq(Solution().nthUglyNumber(n), *value, show(n));
    t.eq(Solution().nthUglyNumber(1690), 2123366400, "largest index");
    return t.finish();
}
