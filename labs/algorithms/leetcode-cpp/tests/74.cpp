#include "../submit/74.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid a, int goal) {
        bool found = false;
        for (auto& row : a)
            for (int value : row)
                if (value == goal) found = true;
        t.eq(Solution().searchMatrix(a, goal), found, show(a) + " target=" + show(goal));
    };
    check({{1, 2, 4}, {6, 9, 12}}, 9);
    check({{0}}, -1);
    check({{1, 1, 3}}, 1);
    check({{-3}, {5}}, 0);
    check({{1, 2, 4}, {6, 9, 12}}, 12);
    Grid large(100, std::vector<int>(100));
    for (int r = 0; r < 100; ++r)
        for (int c = 0; c < 100; ++c)
            large[r][c] = r * 100 + c;
    check(large, 9999);
    check(large, 10000);
    for (int trial = 0; trial < 320; ++trial) {
        int rows = t.number(1, 10), cols = t.number(1, 16);
        Grid a(rows, std::vector<int>(cols));
        int prev = -100;
        for (auto& row : a) {
            ++prev;
            for (int& value : row) {
                prev += t.number(0, 3);
                value = prev;
            }
        }
        int r = t.number(0, rows - 1), c = t.number(0, cols - 1);
        check(a, a[r][c]);
        check(a, t.number(-100, 150));
    }
    return t.finish();
}
