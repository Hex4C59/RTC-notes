#include "../submit/LCR121.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<std::vector<int>> plants, int target) {
        bool expected = false;
        for (const auto& row : plants) {
            if (std::find(row.begin(), row.end(), target) != row.end()) expected = true;
        }
        auto label = show(plants) + " target=" + show(target);
        t.eq(Solution().findTargetIn2DPlants(plants, target), expected, label);
    };
    check({}, 4);
    check({{}, {}}, 3);
    check({{4}}, 4);
    check({{1, 1, 1}, {1, 1, 2}}, 2);
    check({{1, 3, 6}, {2, 5, 8}, {4, 7, 9}}, 5);
    check({{1, 3, 6}, {2, 5, 8}, {4, 7, 9}}, 0);
    check({{1, 4}, {2, 5}}, 2);
    for (int trial = 0; trial < 420; ++trial) {
        int rows = t.number(1, 16), cols = t.number(1, 16);
        std::vector<std::vector<int>> plants(rows, std::vector<int>(cols));
        for (int r = 0; r < rows; ++r) {
            for (int c = 0; c < cols; ++c) {
                int floor =
                    std::max(r ? plants[r - 1][c] : -30, c ? plants[r][c - 1] : -30);
                plants[r][c] = floor + t.number(0, 4);
            }
        }
        check(plants, t.number(-40, 60));
        check(plants, plants[t.number(0, rows - 1)][t.number(0, cols - 1)]);
    }
    std::vector<std::vector<int>> large(1000, std::vector<int>(1000, 3));
    large[0][0] = 1;
    check(large, 1);
    check(large, 2);
    return t.finish();
}
