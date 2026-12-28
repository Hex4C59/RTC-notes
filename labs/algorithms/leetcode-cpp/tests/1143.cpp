#include "../submit/1143.hpp"
#include "../common/check.hpp"
#include <set>
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& a, const std::string& b, int expected) {
        t.eq(Solution().longestCommonSubsequence(a, b), expected,
             show(a) + " vs " + show(b));
    };
    check("abc", "bac", 2);
    check("a", "aa", 1);
    check("a", "b", 0);
    check("abc", "ac", 2);
    check("abc", "cba", 1);
    check("aaa", "aaa", 3);
    check(std::string(1000, 'x'), std::string(1000, 'x'), 1000);
    check(std::string(1000, 'x'), std::string(1000, 'y'), 0);
    auto subsequences = [](const std::string& s) {
        std::set<std::string> all;
        int n = static_cast<int>(s.size());
        for (int mask = 0; mask < (1 << n); ++mask) {
            std::string chosen;
            for (int i = 0; i < n; ++i)
                if (mask & (1 << i)) chosen.push_back(s[i]);
            all.insert(chosen);
        }
        return all;
    };
    for (int trial = 0; trial < 250; ++trial) {
        auto a = t.word(t.number(1, 9), "abc");
        auto b = t.word(t.number(1, 9), "abc");
        auto left = subsequences(a);
        auto right = subsequences(b);
        int longest = 0;
        for (const auto& s : left)
            if (right.count(s)) longest = std::max(longest, static_cast<int>(s.size()));
        check(a, b, longest);
    }
    return t.finish();
}
