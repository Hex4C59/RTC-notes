#include "../submit/69.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int x) {
        long long root = Solution().mySqrt(x);
        t.require(root >= 0 && root * root <= x && (root + 1) * (root + 1) > x,
                  show(x) + " root=" + show(root));
    };
    check(15);
    check(0);
    check(1);
    check(4);
    check(8);
    check(2147395600);
    check(2147483647);
    for (int trial = 0; trial < 800; ++trial) {
        check(t.number(0, 2147483647));
        int r = t.number(1, 46340);
        check(r * r - 1);
        check(r * r);
        check(r * r + 1);
    }
    return t.finish();
}
