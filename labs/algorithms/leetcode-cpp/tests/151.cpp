#include "../submit/151.hpp"
#include "../common/check.hpp"
#include <sstream>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string s) {
        std::istringstream reader(s);
        std::string word, expected;
        while (reader >> word)
            expected = word + (expected.empty() ? "" : " " + expected);
        t.eq(Solution().reverseWords(s), expected, show(s));
    };
    check("  red  bus 7 ");
    check("a");
    check("a b");
    check("  Hello ");
    check(std::string(9999, ' ') + "9");
    for (int i = 0; i < 350; ++i)
        check(t.word(t.number(0, 40), " ab ") + "x" + t.word(t.number(0, 40), "Ab1   "));
    return t.finish();
}
