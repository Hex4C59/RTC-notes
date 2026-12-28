#include "../submit/LCR165.hpp"
#include "../common/check.hpp"
#include <string>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int value) {
        std::string digits = std::to_string(value);
        int gaps = static_cast<int>(digits.size()) - 1;
        int count = 0;
        for (int cuts = 0; cuts < (1 << gaps); ++cuts) {
            bool valid = true;
            std::string part;
            for (int i = 0; i <= gaps; ++i) {
                part.push_back(digits[i]);
                if (i == gaps || (cuts & (1 << i))) {
                    if (part.size() > 2 ||
                        (part.size() > 1 && (part[0] == '0' || part > "25")))
                        valid = false;
                    part.clear();
                }
            }
            if (valid) ++count;
        }
        t.eq(Solution().crackNumber(value), count, show(value));
    };
    check(0);
    check(10);
    check(25);
    check(26);
    check(1203);
    check(101);
    check(1111111111);
    check(2147483647);
    for (int value = 0; value <= 10000; ++value)
        check(value);
    for (int trial = 0; trial < 300; ++trial)
        check(t.number(0, 2147483647));
    return t.finish();
}
