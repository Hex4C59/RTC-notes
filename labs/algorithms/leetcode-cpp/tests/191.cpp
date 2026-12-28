#include "../submit/191.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int x) {
        int expected = 0;
        for (int v = x; v > 0; v /= 2)
            expected += v % 2;
        t.eq(Solution().hammingWeight(x), expected, show(x));
    };
    for (int n : {1, 2, 22, 1073741824, 2147483647})
        check(n);
    for (int i = 1; i <= 4096; ++i)
        check(i);
    for (int i = 0; i < 800; ++i)
        check(t.number(1, 2147483647));
    return t.finish();
}
