#include "../submit/172.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int value, int expected) {
        t.eq(Solution().trailingZeroes(value), expected, show(value));
    };
    check(26, 6);
    check(0, 0);
    check(4, 0);
    check(5, 1);
    check(25, 6);
    check(125, 31);
    check(10000, 2499);
    int zeros = 0;
    for (int n = 1; n <= 10000; ++n) {
        for (int x = n; x % 5 == 0; x /= 5)
            ++zeros;
        check(n, zeros);
    }
    unsigned long long factorial = 1;
    for (int n = 0; n <= 20; ++n) {
        if (n > 0) factorial *= static_cast<unsigned>(n);
        int expected = 0;
        for (auto rest = factorial; rest % 10 == 0; rest /= 10)
            ++expected;
        check(n, expected);
    }
    return t.finish();
}
