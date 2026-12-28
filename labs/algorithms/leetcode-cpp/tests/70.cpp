#include "../submit/70.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int n, int expected) {
        t.eq(Solution().climbStairs(n), expected, show(n));
    };
    check(4, 5);
    check(1, 1);
    check(2, 2);
    check(3, 3);
    check(45, 1836311903);
    for (int n = 1; n <= 17; ++n) {
        int count = 0;
        auto enumerate = [&](auto& self, int position) -> void {
            if (position == n) {
                ++count;
                return;
            }
            if (position > n) return;
            self(self, position + 1);
            self(self, position + 2);
        };
        enumerate(enumerate, 0);
        check(n, count);
    }
    for (int n = 1; n <= 45; ++n) {
        long long count = 0;
        for (int doubles = 0; 2 * doubles <= n; ++doubles) {
            const int moves = n - doubles;
            long long choices = 1;
            for (int i = 1; i <= doubles; ++i)
                choices = choices * (moves - i + 1) / i;
            count += choices;
        }
        check(n, static_cast<int>(count));
    }
    return t.finish();
}
