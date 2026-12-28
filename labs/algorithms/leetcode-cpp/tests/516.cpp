#include "../submit/516.hpp"
#include "../common/check.hpp"
#include <string>
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string input, int expected) {
        t.eq(Solution().longestPalindromeSubseq(input), expected, show(input));
    };
    check("abca", 3);
    check("a", 1);
    check("aa", 2);
    check("ab", 1);
    check("abcde", 1);
    check("abba", 4);
    check("babcb", 3);
    check("aaaa", 4);
    check(std::string(1000, 'a'), 1000);
    for (int trial = 0; trial < 225; ++trial) {
        int n = t.number(1, 13);
        auto s = t.word(n, "abcd");
        int best = 0;
        for (int mask = 1; mask < (1 << n); ++mask) {
            std::string sub;
            for (int i = 0; i < n; ++i)
                if (mask & (1 << i)) sub.push_back(s[i]);
            if (std::equal(sub.begin(), sub.end(), sub.rbegin()))
                best = std::max(best, static_cast<int>(sub.size()));
        }
        check(s, best);
    }
    return t.finish();
}
