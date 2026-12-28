#include "../submit/LCR169.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string actions, char expected) {
        t.eq(Solution().dismantlingAction(actions), expected, show(actions));
    };
    check("bczbadc", 'z');
    check("", ' ');
    check("aa", ' ');
    check("z", 'z');
    check("za", 'z');
    check("ccedc", 'e');
    check("abca", 'b');
    check(std::string(49999, 'a') + "z", 'z');
    for (int trial = 0; trial < 400; ++trial) {
        auto a = t.word(t.number(0, 75), "acbdez");
        char expected = ' ';
        for (char ch : a)
            if (std::count(a.begin(), a.end(), ch) == 1) {
                expected = ch;
                break;
            }
        check(a, expected);
    }
    return t.finish();
}
