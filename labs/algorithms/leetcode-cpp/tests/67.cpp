#include "../submit/67.hpp"
#include "../common/check.hpp"
#include <bitset>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string a, std::string b, std::string expected) {
        t.eq(Solution().addBinary(a, b), expected, show(a) + " + " + show(b));
    };
    check("111", "10", "1001");
    check("0", "0", "0");
    check("1", "1", "10");
    check("1", "10", "11");
    check(std::string(10000, '1'), "1", "1" + std::string(10000, '0'));
    auto binary = [](int n) {
        auto bits = std::bitset<32>(n).to_string();
        return n == 0 ? std::string("0") : bits.substr(bits.find('1'));
    };
    for (int trial = 0; trial < 420; ++trial) {
        int a = t.number(0, 10000000), b = t.number(0, 10000000);
        check(binary(a), binary(b), binary(a + b));
    }
    return t.finish();
}
