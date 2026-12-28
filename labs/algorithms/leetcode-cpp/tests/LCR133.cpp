#include <climits>
#include "../submit/LCR133.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <cstdint>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::uint32_t value) {
        int expected = 0;
        for (auto x = value; x; x >>= 1)
            expected += static_cast<int>(x & 1u);
        t.eq(Solution().hammingWeight(value), expected, show(value));
    };
    check(0);
    check(11);
    check(128);
    check(0xffffffffu);
    for (int i = 0; i < 10000; ++i)
        check(static_cast<std::uint32_t>(t.number(0, INT_MAX)));

    return t.finish();
}
