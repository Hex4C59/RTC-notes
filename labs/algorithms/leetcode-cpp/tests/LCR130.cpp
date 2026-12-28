#include "../submit/LCR130.hpp"
#include "../common/check.hpp"
#include <queue>
#include <utility>
#include <vector>
#include <string>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int h, int w, int limit) {
        std::queue<std::pair<int, int>> pending;
        pending.emplace(0, 0);
        std::vector<std::vector<bool>> visited(h, std::vector<bool>(w, false));
        int count = 0;
        while (!pending.empty()) {
            auto [r, c] = pending.front();
            pending.pop();
            if (r >= h || c >= w || visited[r][c]) continue;
            int digits = 0;
            for (char d : std::to_string(r) + std::to_string(c))
                digits += d - '0';
            if (digits > limit) continue;
            visited[r][c] = true;
            ++count;
            pending.emplace(r + 1, c);
            pending.emplace(r, c + 1);
        }
        auto label = show(h) + " " + show(w) + " limit=" + show(limit);
        t.eq(Solution().wardrobeFinishing(h, w, limit), count, label);
    };
    check(3, 4, 2);
    check(1, 11, 1);
    check(1, 1, 0);
    check(3, 2, 0);
    check(100, 100, 20);
    check(100, 100, 1);
    check(4, 7, 5);
    for (int trial = 0; trial < 430; ++trial)
        check(t.number(1, 100), t.number(1, 100), t.number(0, 20));
    return t.finish();
}
