#include "../submit/875.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> piles, int h, int expected) {
        auto input = show(piles) + " hours=" + show(h);
        t.eq(Solution().minEatingSpeed(piles, h), expected, input);
    };
    check({4, 8, 9}, 6, 4);
    check({1}, 1, 1);
    check({9}, 2, 5);
    check({3, 6}, 2, 6);
    check({1, 1, 100}, 4, 50);
    check({1, 1, 1}, 1000000000, 1);
    check({4, 4}, 3, 4);
    check(std::vector<int>(10000, 1000000000), 10000, 1000000000);
    check(std::vector<int>(10000, 1000000000), 1000000000, 10000);
    for (int trial = 0; trial < 400; ++trial) {
        int n = t.number(1, 12);
        auto piles = t.numbers(n, 1, 45);
        int h = t.number(n, 220);
        int expected = 0;
        for (int speed = 1; speed <= 45; ++speed) {
            int used = 0;
            for (int remaining : piles) {
                while (remaining > 0) {
                    remaining -= speed;
                    ++used;
                }
            }
            if (used <= h) {
                expected = speed;
                break;
            }
        }
        check(piles, h, expected);
    }
    return t.finish();
}
