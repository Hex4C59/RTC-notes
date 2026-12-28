#include "../submit/LCR127.hpp"
#include "../common/check.hpp"
#include <vector>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    std::vector<std::vector<long long>> choose(101, std::vector<long long>(101));
    choose[0][0] = 1;
    for (int row = 1; row <= 100; ++row) {
        choose[row][0] = 1;
        for (int k = 1; k <= row; ++k) {
            choose[row][k] = (choose[row - 1][k - 1] + choose[row - 1][k]) % 1000000007;
        }
    }
    for (int distance = 0; distance <= 100; ++distance) {
        long long ways = 0;
        for (int twos = 0; twos * 2 <= distance; ++twos) {
            int jumps = distance - twos;
            ways += choose[jumps][twos];
        }
        t.eq(Solution().trainWays(distance), ways % 1000000007, show(distance));
    }
    return t.finish();
}
