#include "../submit/394.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string encoded, std::string expected) {
        t.eq(Solution().decodeString(encoded), expected, encoded);
    };
    check("2[a2[b]]c", "abbabbc");
    check("a", "a");
    check("10[x]", std::string(10, 'x'));
    check("a2[b]3[c]d", "abbcccd");
    std::string repeated;
    for (int i = 0; i < 300; ++i)
        repeated += "xy";
    check("300[xy]", repeated);
    check("100[100[10[z]]]", std::string(100000, 'z'));
    for (int trial = 0; trial < 430; ++trial) {
        std::string encoded = "x", expected = "x";
        for (int i = 0; i < 4; ++i) {
            int copies = t.number(1, 5);
            auto a = t.word(t.number(1, 2), "abc");
            auto b = t.word(t.number(1, 2), "xyz");
            encoded = a + show(copies) + "[" + encoded + "]" + b;
            auto inside = expected;
            expected = a;
            for (int c = 0; c < copies; ++c)
                expected += inside;
            expected += b;
        }
        check(encoded, expected);
    }
    return t.finish();
}
