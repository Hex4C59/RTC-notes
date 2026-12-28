#include "../submit/LCR181.hpp"
#include "../common/check.hpp"
#include <sstream>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string s, const std::string& expected) {
        t.eq(Solution().reverseMessage(s), expected, show(s));
    };
    check("  red   mic 7 ", "7 mic red");
    check("", "");
    check("    ", "");
    check("solo", "solo");
    check("  ab  cd ", "cd ab");
    check("a b c", "c b a");
    check("one two!", "two! one");
    check(std::string(9999, ' ') + "A", "A");
    check(std::string(10000, 'z'), std::string(10000, 'z'));
    for (int trial = 0; trial < 400; ++trial) {
        auto s = t.word(t.number(0, 120), "abc 12  ");
        std::istringstream stream(s);
        std::string word, expected;
        while (stream >> word) {
            if (!expected.empty()) expected = " " + expected;
            expected = word + expected;
        }
        check(s, expected);
    }
    return t.finish();
}
