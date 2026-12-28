#include "../submit/202.hpp"
#include "../common/check.hpp"
#include <array>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int start) {
        int value = start;
        std::array<bool, 811> visited{};
        for (;;) {
            int next = 0;
            for (char symbol : std::to_string(value))
                next += (symbol - '0') * (symbol - '0');
            value = next;
            if (value == 1 || visited.at(value)) break;
            visited.at(value) = true;
        }
        t.eq(Solution().isHappy(start), value == 1, show(start));
    };
    t.eq(Solution().isHappy(2147483647), false, "max integer");
    check(1);
    check(2);
    check(7);
    check(10);
    check(1111111);
    check(2147483647);
    for (int i = 0; i < 700; ++i)
        check(t.number(1, 2147483647));
    return t.finish();
}
