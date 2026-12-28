#include "../submit/LCR126.hpp"
#include "../common/check.hpp"
#include <vector>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int n, int expected) { t.eq(Solution().fib(n), expected, show(n)); };
    check(0, 0);
    check(1, 1);
    check(6, 8);
    check(100, 687995182);
    std::vector<int> older{0}, previous{1};
    for (int n = 2; n <= 100; ++n) {
        std::vector<int> sum;
        int carry = 0;
        for (std::size_t pos = 0; pos < previous.size(); ++pos) {
            int value = carry + previous[pos] + (pos < older.size() ? older[pos] : 0);
            sum.push_back(value % 10);
            carry = value / 10;
        }
        if (carry) sum.push_back(carry);
        long long result = 0;
        for (auto it = sum.rbegin(); it != sum.rend(); ++it)
            result = (result * 10 + *it) % 1000000007;
        check(n, static_cast<int>(result));
        older = previous;
        previous = sum;
    }
    return t.finish();
}
