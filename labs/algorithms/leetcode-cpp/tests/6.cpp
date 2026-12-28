#include "../submit/6.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string text, int count, std::string expected) {
        t.eq(Solution().convert(text, count), expected,
             show(text) + " rows=" + show(count));
    };
    check("ABCDEFG", 3, "AEBDFCG");
    check("A", 1, "A");
    check("abc", 1, "abc");
    check("abcd", 2, "acbd");
    check("xy", 1000, "xy");
    check(std::string(1000, 'a'), 999, std::string(1000, 'a'));
    for (int i = 0; i < 350; ++i) {
        auto s = t.word(t.number(1, 80), "xyz,A.");
        int rows = t.number(2, 12);
        int cycle = 2 * rows - 2;
        std::string expected;
        for (int r = 0; r < rows; ++r)
            for (int j = 0; j < static_cast<int>(s.size()); ++j) {
                int phase = j % cycle;
                if (std::min(phase, cycle - phase) == r) expected += s[j];
            }
        check(s, rows, expected);
    }
    return t.finish();
}
