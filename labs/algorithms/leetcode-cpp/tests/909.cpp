#include "../submit/909.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid grid, int expected) {
        auto label = show(grid);
        t.eq(Solution().snakesAndLadders(grid), expected, label);
    };
    check({{1, 9, -1}, {1, 1, 1}, {-1, 8, 1}}, 2);
    check({{1, -1, -1}, {1, 1, 1}, {-1, 1, 1}}, -1);
    check({{-1, -1}, {-1, -1}}, 1);
    check({{-1, -1, -1}, {-1, -1, 9}, {-1, -1, -1}}, 1);
    check(Grid(20, std::vector<int>(20, -1)), 67);
    for (int trial = 0; trial < 240; ++trial) {
        int n = t.number(2, 7), limit = n * n;
        Grid grid(n, std::vector<int>(n, -1));
        std::vector<int> destination{0};
        bool forward = true;
        for (int r = n - 1; r >= 0; --r) {
            for (int i = 0; i < n; ++i) {
                int square = static_cast<int>(destination.size());
                int endpoint = square;
                if (square != 1 && square != limit && t.number(0, 2) == 0) {
                    endpoint = t.number(1, limit);
                    grid[r][forward ? i : n - 1 - i] = endpoint;
                }
                destination.push_back(endpoint);
            }
            forward = !forward;
        }
        std::vector<int> best(limit + 1, limit + 1);
        best[1] = 0;
        for (int pass = 0; pass < limit; ++pass) {
            auto after = best;
            for (int pos = 1; pos < limit; ++pos)
                for (int j = pos + 1; j <= std::min(limit, pos + 6); ++j)
                    after[destination[j]] = std::min(after[destination[j]], best[pos] + 1);
            best = after;
        }
        check(grid, best[limit] > limit ? -1 : best[limit]);
    }
    return t.finish();
}
