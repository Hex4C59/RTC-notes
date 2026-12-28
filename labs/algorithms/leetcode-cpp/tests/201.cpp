#include "../submit/201.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int a, int b, int expected) {
        t.eq(Solution().rangeBitwiseAnd(a, b), expected, show(a) + ".." + show(b));
    };
    check(10, 13, 8);
    check(0, 0, 0);
    check(3, 5, 0);
    check(7, 7, 7);
    check(0, 2147483647, 0);
    check(2147483646, 2147483647, 2147483646);
    for (int trial = 0; trial < 740; ++trial) {
        int a = t.number(0, 2147483547), b = a + t.number(0, 100);
        int expected = a;
        for (long long x = a; x <= b; ++x)
            expected &= static_cast<int>(x);
        check(a, b, expected);
    }
    for (int a = 0; a <= 90; ++a) {
        int result = a;
        for (int b = a; b <= 100; ++b) {
            result &= b;
            check(a, b, result);
        }
    }
    return t.finish();
}
