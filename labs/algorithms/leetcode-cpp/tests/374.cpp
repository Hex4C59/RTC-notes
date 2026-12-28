#include "../common/guess.hpp"
#include "../submit/374.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int n, int secret) {
        local_game::reset(n, secret);
        auto input = "n=" + show(n) + " pick=" + show(secret);
        t.eq(Solution().guessNumber(n), secret, input);
        int bound = 0;
        for (int size = n; size > 0; size /= 2)
            ++bound;
        t.require(local_game::calls <= bound, "call budget " + input);
    };
    check(12, 8);
    check(1, 1);
    check(2, 1);
    check(2, 2);
    check(2147483647, 1);
    check(2147483647, 2147483647);
    check(2147483647, 2147483646);
    for (int n = 1; n <= 150; ++n)
        for (int value = 1; value <= n; ++value)
            check(n, value);
    for (int trial = 0; trial < 720; ++trial) {
        int n = t.number(1, 2147483647);
        check(n, t.number(1, n));
    }
    return t.finish();
}
