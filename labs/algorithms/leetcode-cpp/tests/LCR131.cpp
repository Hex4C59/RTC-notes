#include "../submit/LCR131.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int length, int expected) {
        t.eq(Solution().cuttingBamboo(length), expected, show(length));
    };
    check(2, 1);
    check(3, 2);
    check(4, 4);
    check(6, 9);
    check(58, 1549681956);
    for (int n = 2; n <= 58; ++n) {
        long long answer = 0;
        for (int pieces = 2; pieces <= n; ++pieces) {
            int shorter = n / pieces;
            int longer = n % pieces;
            long long product = 1;
            for (int index = 0; index < pieces; ++index)
                product *= shorter + (index < longer ? 1 : 0);
            answer = std::max(answer, product);
        }
        check(n, static_cast<int>(answer));
    }
    for (int n = 2; n <= 18; ++n) {
        int maximum = 0;
        for (int mask = 1; mask < (1 << (n - 1)); ++mask) {
            int product = 1, length = 1;
            for (int i = 0; i < n - 1; ++i) {
                if (mask & (1 << i)) {
                    product *= length;
                    length = 1;
                } else
                    ++length;
            }
            maximum = std::max(maximum, product * length);
        }
        check(n, maximum);
    }
    return t.finish();
}
