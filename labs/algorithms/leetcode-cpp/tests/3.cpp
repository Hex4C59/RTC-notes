#include "../submit/3.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& s, int expected) {
        t.eq(Solution().lengthOfLongestSubstring(s), expected, show(s));
    };
    check("abba", 2);
    check("", 0);
    check(" ", 1);
    check("aa", 1);
    check("a  b", 2);
    check("dvdf", 3);
    check("abca", 3);
    check("pwwkew", 3);
    check(std::string(100000, 'z'), 1);
    for (int trial = 0; trial < 700; ++trial) {
        auto s = t.word(t.number(0, 18), "abcd 12!");
        int expected = 0;
        for (std::size_t begin = 0; begin < s.size(); ++begin) {
            for (std::size_t end = begin; end < s.size(); ++end) {
                auto part = s.substr(begin, end - begin + 1);
                std::sort(part.begin(), part.end());
                if (std::adjacent_find(part.begin(), part.end()) == part.end())
                    expected = std::max(expected, static_cast<int>(part.size()));
            }
        }
        check(s, expected);
    }
    return t.finish();
}
