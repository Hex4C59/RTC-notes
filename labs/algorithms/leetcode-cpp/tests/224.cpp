#include "../submit/224.hpp"
#include "../common/check.hpp"
#include <climits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string expression, int expected) {
        t.eq(Solution().calculate(expression), expected, show(expression));
    };
    check("8-(3-(-2))", 3);
    check("0", 0);
    check("12 - 3 + 2", 11);
    check("-(1 + 5)", -6);
    check("-2147483647-1", INT_MIN);
    check("2147483647", INT_MAX);
    check("1-(2-3)", 2);
    check(std::string(149999, '(') + "1" + std::string(149999, ')'), 1);
    for (int trial = 0; trial < 400; ++trial) {
        int a = t.number(0, 1000), b = t.number(0, 1000), c = t.number(0, 1000),
            d = t.number(0, 100);
        check(show(a) + " - (" + show(b) + " - (-" + show(c) + ")) + " + show(d),
              a - (b - (-c)) + d);
        check("-(" + show(a) + "+(" + show(b) + "-" + show(c) + "))-" + show(d),
              -(a + (b - c)) - d);
        std::string expr = show(a);
        int expected = a;
        for (int k = 0; k < 12; ++k) {
            int x = t.number(0, 100);
            if (t.number(0, 1)) {
                expr = "(" + expr + ")+" + show(x);
                expected += x;
            } else {
                expr = show(x) + "-(" + expr + ")";
                expected = x - expected;
            }
        }
        check(expr, expected);
    }
    return t.finish();
}
