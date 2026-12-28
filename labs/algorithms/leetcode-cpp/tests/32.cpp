#include "../submit/32.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string text, int expected) {
        t.eq(Solution().longestValidParentheses(text), expected, show(text));
    };
    check("", 0);
    check("(", 0);
    check(")", 0);
    check("(((", 0);
    check("()", 2);
    check("(()", 2);
    check("())", 2);
    check(")(", 0);
    check("(()))", 4);
    check(")()())", 4);
    check("()(())", 6);
    check("()()", 4);
    check(std::string(15000, '(') + std::string(15000, ')'), 30000);
    for (int n = 1; n <= 11; ++n) {
        for (int mask = 0; mask < (1 << n); ++mask) {
            std::string text;
            for (int i = 0; i < n; ++i)
                text.push_back((mask & (1 << i)) ? '(' : ')');
            int best = 0;
            for (int left = 0; left < n; ++left) {
                int balance = 0;
                for (int right = left; right < n; ++right) {
                    balance += text[right] == '(' ? 1 : -1;
                    if (balance < 0) break;
                    if (balance == 0) best = std::max(best, right - left + 1);
                }
            }
            check(text, best);
        }
    }
    return t.finish();
}
