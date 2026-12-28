#include "../submit/190.hpp"
#include "../common/check.hpp"
#include <bitset>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int n) {
        auto text = std::bitset<32>(n).to_string();
        std::reverse(text.begin(), text.end());
        int expected = static_cast<int>(std::bitset<32>(text).to_ulong());
        int actual = Solution().reverseBits(n);
        t.eq(actual, expected, show(n));
        t.eq(Solution().reverseBits(actual), n, "twice " + show(n));
    };
    for (int n : {0, 2, 6, 8, 1073741824, 2147483646})
        check(n);
    for (int trial = 0; trial < 750; ++trial)
        check(2 * t.number(0, 1073741823));
    return t.finish();
}
