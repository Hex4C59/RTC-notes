#include "../submit/5.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <string>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string text, int length) {
        auto part = Solution().longestPalindrome(text);
        t.eq(static_cast<int>(part.size()), length, text);
        t.require(text.find(part) != std::string::npos, "not a substring " + text);
        t.require(std::equal(part.begin(), part.end(), part.rbegin()),
                  "not palindrome " + part);
    };
    check("cabbad", 4);
    check("abba", 4);
    check("a", 1);
    check("ab", 1);
    check("aa", 2);
    check("abcba", 5);
    check("babad", 3);
    check("aA", 1);
    check("abca", 1);
    check("001002", 5);
    check(std::string(1000, 'x'), 1000);
    for (int trial = 0; trial < 380; ++trial) {
        std::string text = t.word(t.number(1, 18), "abc2");
        int longest = 0;
        for (std::size_t left = 0; left < text.size(); ++left) {
            for (std::size_t right = left; right < text.size(); ++right) {
                auto sub = text.substr(left, right - left + 1);
                if (sub == std::string(sub.rbegin(), sub.rend()))
                    longest = std::max(longest, static_cast<int>(sub.size()));
            }
        }
        check(text, longest);
    }
    return t.finish();
}
