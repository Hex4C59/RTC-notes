#include "../submit/43.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <string>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string a, std::string b, std::string expected) {
        t.eq(Solution().multiply(a, b), expected, show(a) + " * " + show(b));
    };
    check("23", "46", "1058");
    check("0", "0", "0");
    check("7", "0", "0");
    check("9", "9", "81");
    check("10", "10", "100");
    check("7", "8", "56");
    check("101", "2", "202");
    check(std::string(200, '9'), std::string(200, '9'),
          std::string(199, '9') + "8" + std::string(199, '0') + "1");
    auto add = [](std::string a, std::string b) {
        int carry = 0;
        std::string out;
        while (!a.empty() || !b.empty() || carry) {
            int value = carry;
            if (!a.empty()) {
                value += a.back() - '0';
                a.pop_back();
            }
            if (!b.empty()) {
                value += b.back() - '0';
                b.pop_back();
            }
            out.push_back(static_cast<char>('0' + value % 10));
            carry = value / 10;
        }
        std::reverse(out.begin(), out.end());
        return out;
    };
    for (int trial = 0; trial < 275; ++trial) {
        auto make = [&](int width) {
            return t.word(1, "123456789") + t.word(width - 1, "0123456789");
        };
        auto a = make(t.number(1, 200)), b = make(t.number(1, 48));
        std::string result = "0";
        for (char ch : b) {
            if (result != "0") result.push_back('0');
            for (int repeat = 0; repeat < ch - '0'; ++repeat)
                result = add(result, a);
        }
        check(a, b, result);
        check(b, a, result);
    }
    for (int i = 0; i < 100; ++i)
        for (int j = 0; j < 100; ++j)
            check(std::to_string(i), std::to_string(j), std::to_string(i * j));

    return t.finish();
}
