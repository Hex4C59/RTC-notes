#include "../submit/994.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Grid = std::vector<std::vector<int>>;
    auto check = [&](Grid grid, int expected) {
        auto label = show(grid);
        t.eq(Solution().orangesRotting(grid), expected, label);
    };
    check({{2, 1, 1, 1, 2}}, 2);
    check({{2, 1, 1}}, 2);
    check({{2, 1, 2}}, 1);
    check({{0}}, 0);
    check({{1}}, -1);
    check({{2}}, 0);
    check({{2, 0}, {0, 1}}, -1);
    Grid full(10, std::vector<int>(10, 1));
    full[0][0] = 2;
    check(full, 18);
    for (int trial = 0; trial < 380; ++trial) {
        int height = t.number(1, 8), width = t.number(1, 8);
        Grid input;
        for (int i = 0; i < height; ++i)
            input.push_back(t.numbers(width, 0, 2));
        auto state = input;
        int minute = 0;
        for (;;) {
            auto next = state;
            bool fresh = false;
            for (int r = 0; r < height; ++r)
                for (int c = 0; c < width; ++c)
                    if (state[r][c] == 1) {
                        fresh = true;
                        if ((r > 0 && state[r - 1][c] == 2) ||
                            (r + 1 < height && state[r + 1][c] == 2) ||
                            (c > 0 && state[r][c - 1] == 2) ||
                            (c + 1 < width && state[r][c + 1] == 2))
                            next[r][c] = 2;
                    }
            if (!fresh) break;
            if (state == next) {
                minute = -1;
                break;
            }
            state = next;
            ++minute;
        }
        check(input, minute);
    }
    return t.finish();
}
