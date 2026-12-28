#include "../submit/150.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<std::string> tokens, int expected) {
        t.eq(Solution().evalRPN(tokens), expected, show(tokens));
    };
    check({"7", "2", "3", "*", "-"}, 1);
    check({"-200"}, -200);
    check({"-7", "3", "/"}, -2);
    check({"4", "2", "-"}, 2);
    check({"2", "1", "+", "3", "*"}, 9);
    std::vector<std::string> many(5000, "1");
    many.insert(many.end(), 4999, "+");
    check(many, 5000);
    for (int i = 0; i < 450; ++i) {
        int a = t.number(-200, 200), b = t.number(-20, 20), c = t.number(-100, 100),
            d = t.number(1, 30);
        auto A = show(a), B = show(b), C = show(c), D = show(d);
        check({A, B, "+", C, D, "/", "-"}, (a + b) - (c / d));
        check({A, B, C, "-", "*", D, "/"}, a * (b - c) / d);
    }
    return t.finish();
}
