#include "../submit/125.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& s, bool expected) {
        t.eq(Solution().isPalindrome(s), expected, show(s));
    };
    check(" A,2a!", true);
    check(" ", true);
    check("a1", false);
    check("1A1", true);
    check("0P", false);
    check("a, B", false);
    check("z", true);
    check(std::string(200000, '!'), true);
    for (int trial = 0; trial < 400; ++trial) {
        std::string s = t.word(t.number(1, 36), "AaZz01 .,;!");
        std::string clean;
        for (char c : s) {
            if (c >= 'A' && c <= 'Z') c = static_cast<char>(c - 'A' + 'a');
            if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')) clean += c;
        }
        check(s, clean == std::string(clean.rbegin(), clean.rend()));
    }
    return t.finish();
}
