#include "../submit/LCR166.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Frame = std::vector<std::vector<int>>;
    auto check = [&](Frame frame, int expected) {
        auto input = show(frame);
        t.eq(Solution().jewelleryValue(frame), expected, input);
    };
    check({{0}}, 0);
    check({{2, 4, 1}, {3, 1, 2}, {8, 1, 3}}, 17);
    check({{1, 2, 3}}, 6);
    check({{3}, {4}}, 7);
    check({{1, INT_MAX - 1}}, INT_MAX);
    check(Frame(200, std::vector<int>(200, 3)), 1197);
    for (int trial = 0; trial < 390; ++trial) {
        int h = t.number(1, 6), w = t.number(1, 6);
        Frame frame;
        for (int i = 0; i < h; ++i)
            frame.push_back(t.numbers(w, 1, 35));
        int maximum = 0;
        auto enumerate = [&](auto& self, int r, int c, int sum) -> void {
            sum += frame[r][c];
            if (r == h - 1 && c == w - 1) maximum = std::max(maximum, sum);
            if (r + 1 < h) self(self, r + 1, c, sum);
            if (c + 1 < w) self(self, r, c + 1, sum);
        };
        enumerate(enumerate, 0, 0, 0);
        check(frame, maximum);
    }
    return t.finish();
}
