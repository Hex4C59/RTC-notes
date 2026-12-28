#include "../submit/9.hpp"
#include "../common/check.hpp"
#include <limits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int value) {
        auto digits = std::to_string(value);
        auto reverse = std::string(digits.rbegin(), digits.rend());
        t.eq(Solution().isPalindrome(value), digits == reverse, digits);
    };
    for (int v : {0, 7, 10, 11, 101, 1221, 12321, -121, 1230, 1001, 2000000002, 2147483647,
                  std::numeric_limits<int>::min()})
        check(v);
    for (int n = 0; n <= 5000; ++n)
        check(n);
    for (int j = 0; j < 760; ++j)
        check(t.number(std::numeric_limits<int>::min(), std::numeric_limits<int>::max()));
    return t.finish();
}
