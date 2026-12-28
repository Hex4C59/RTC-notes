#include "../submit/28.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string text, std::string pattern) {
        auto pos = text.find(pattern);
        int expected = pos == std::string::npos ? -1 : static_cast<int>(pos);
        t.eq(Solution().strStr(text, pattern), expected, show(text) + " " + show(pattern));
    };
    check("aaab", "aab");
    check("a", "a");
    check("ab", "abc");
    check("aaaa", "b");
    check("ababacabababaca", "ababaca");
    check("aaaaab", "aaaab");
    check(std::string(10000, 'a'), std::string(4999, 'a') + "b");
    for (int i = 0; i < 800; ++i) {
        auto pattern = t.word(t.number(1, 20), "ab");
        auto text = t.word(t.number(1, 50), "ab");
        if (i % 2 == 0) text += pattern;
        check(text, pattern);
    }
    return t.finish();
}
