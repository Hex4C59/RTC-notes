#include "../submit/62.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int rows, int cols, int expected) {
        t.eq(Solution().uniquePaths(rows, cols), expected, show(rows) + "x" + show(cols));
    };
    check(3, 4, 10);
    check(2, 3, 3);
    check(1, 1, 1);
    check(1, 100, 1);
    check(100, 1, 1);
    check(100, 2, 100);
    check(17, 18, 1166803110);
    for (int rows = 1; rows <= 100; ++rows) {
        for (int cols = 1; cols <= 100; ++cols) {
            int steps = rows + cols - 2;
            long long paths = 1;
            for (int count = 1; count <= std::min(rows, cols) - 1; ++count) {
                paths = paths * (steps - count + 1) / count;
                if (paths > 2000000000) break;
            }
            if (paths <= 2000000000) check(rows, cols, static_cast<int>(paths));
        }
    }
    return t.finish();
}
