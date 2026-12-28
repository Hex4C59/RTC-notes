#include "../submit/279.hpp"
#include "../common/check.hpp"
#include <queue>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int n, int expected) {
        t.eq(Solution().numSquares(n), expected, show(n));
    };
    check(1, 1);
    check(2, 2);
    check(3, 3);
    check(4, 1);
    check(8, 2);
    check(12, 3);
    check(13, 2);
    check(7, 4);
    check(10000, 1);
    check(9999, 4);
    int limit = 600;
    std::vector<int> distance(limit + 1, -1);
    std::queue<int> q;
    q.push(0);
    distance[0] = 0;
    while (!q.empty()) {
        int x = q.front();
        q.pop();
        for (int r = 1; x + r * r <= limit; ++r) {
            int y = x + r * r;
            if (distance[y] == -1) {
                distance[y] = distance[x] + 1;
                q.push(y);
            }
        }
    }
    for (int n = 1; n <= limit; ++n)
        check(n, distance[n]);
    return t.finish();
}
