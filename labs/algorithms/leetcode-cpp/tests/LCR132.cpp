#include "../submit/LCR132.hpp"
#include "../common/check.hpp"
#include <array>
#include <algorithm>
#include <vector>
#include <stdexcept>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    // An independent exact comparison uses 80 groups of four decimal digits,
    // most significant first. Any product is below 2^1000, which fits here.
    using Number = std::array<int, 80>;
    auto times = [&](Number value, int factor) {
        int carry = 0;
        for (int index = 79; index >= 0; --index) {
            int product = value[index] * factor + carry;
            value[index] = product % 10000;
            carry = product / 10000;
        }
        if (carry) throw std::overflow_error("reference width");
        return value;
    };
    std::vector<Number> best(1001);
    for (int length = 2; length <= 1000; ++length) {
        for (int left = 1; left < length; ++left) {
            int rest = length - left;
            Number unsplit{};
            unsplit.back() = rest;
            Number candidate = times(std::max(unsplit, best[rest]), left);
            best[length] = std::max(best[length], candidate);
        }
        long long reduced = 0;
        for (int group : best[length])
            reduced = (reduced * 10000 + group) % 1000000007;
        t.eq(Solution().cuttingBamboo(length), reduced, show(length));
    }
    return t.finish();
}
