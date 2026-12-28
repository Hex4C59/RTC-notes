#include "../submit/LCR182.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string s, int target, const std::string& expected) {
        t.eq(Solution().dynamicPassword(s, target), expected, show(s) + " " + show(target));
    };
    check("rtclab", 3, "labrtc");
    check("ab", 1, "ba");
    check("abcd", 3, "dabc");
    check("xxyx", 1, "xyxx");
    check("abaca", 2, "acaab");
    check("aaaa", 2, "aaaa");
    check("a" + std::string(9999, 'x'), 9999, "xa" + std::string(9998, 'x'));
    for (int trial = 0; trial < 380; ++trial) {
        auto s = t.word(t.number(2, 55), "ab0123XY");
        int steps = t.number(1, static_cast<int>(s.size()) - 1);
        auto expected = s;
        for (int i = 0; i < steps; ++i) {
            char first = expected.front();
            expected.erase(expected.begin());
            expected.push_back(first);
        }
        check(s, steps, expected);
    }
    return t.finish();
}
