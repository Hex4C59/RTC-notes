#include <climits>
#include "../submit/LCR190.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int a, int b) {
        t.eq(Solution().encryptionCalculate(a, b), a + b, show(a) + "+" + show(b));
    };
    for (int a : {0, 1, -1, 5, -5, INT_MAX, INT_MIN})
        for (int b : {0, 1, -1, 7, -7, INT_MAX, INT_MIN})
            if ((static_cast<long long>(a) + b) >= INT_MIN &&
                (static_cast<long long>(a) + b) <= INT_MAX)
                check(a, b);
    for (int i = 0; i < 10000; ++i) {
        int a = t.number(INT_MIN, INT_MAX), b = t.number(-1000, 1000);
        if (static_cast<long long>(a) + b >= INT_MIN &&
            static_cast<long long>(a) + b <= INT_MAX)
            check(a, b);
    }

    return t.finish();
}
