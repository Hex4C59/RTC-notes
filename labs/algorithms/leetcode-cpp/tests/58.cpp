#include "../submit/58.hpp"
#include "../common/check.hpp"
#include <sstream>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& s, int expected) {
        t.eq(Solution().lengthOfLastWord(s), expected, show(s));
    };
    check("we run  ", 3);
    check("a", 1);
    check(" z ", 1);
    check("hi all", 3);
    check("x  yz  ", 2);
    check(std::string(10000, 'Q'), 10000);
    check("ab" + std::string(9998, ' '), 2);
    for (int trial = 0; trial < 400; ++trial) {
        std::string s = t.word(t.number(0, 20), "ab   ");
        s += "X" + t.word(t.number(0, 9), "bc   ");
        std::istringstream stream(s);
        std::string word;
        int expected = 0;
        while (stream >> word)
            expected = static_cast<int>(word.size());
        check(s, expected);
    }
    return t.finish();
}
