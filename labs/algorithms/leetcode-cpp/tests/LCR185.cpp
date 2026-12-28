#include "../submit/LCR185.hpp"
#include "../common/check.hpp"
#include <cmath>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto choose = [](int n, int k) -> long long {
        if (k < 0 || k > n) return 0;
        long long result = 1;
        for (int i = 1; i <= k; ++i)
            result = result * (n + 1 - i) / i;
        return result;
    };
    long long outcomes = 1;
    for (int dice = 1; dice <= 11; ++dice) {
        outcomes *= 6;
        auto result = Solution().statisticsProbability(dice);
        t.eq(static_cast<int>(result.size()), 5 * dice + 1, show(dice) + " length");
        double total = 0;
        std::vector<int> brute(6 * dice + 1);
        if (dice <= 6) {
            for (int code = 0; code < outcomes; ++code) {
                int state = code, sum = 0;
                for (int i = 0; i < dice; ++i) {
                    sum += state % 6 + 1;
                    state /= 6;
                }
                ++brute[sum];
            }
        }
        for (int sum = dice; sum <= 6 * dice; ++sum) {
            long long exact = 0;
            for (int j = 0; j <= (sum - dice) / 6; ++j) {
                long long term = choose(dice, j) * choose(sum - 6 * j - 1, dice - 1);
                exact += (j % 2 == 0 ? term : -term);
            }
            if (dice <= 6) t.eq(exact, brute[sum], show(dice) + " counting");
            double probability = result[sum - dice];
            auto label =
                show(dice) + " dice sum " + show(sum) + " actual " + show(probability);
            t.require(std::isfinite(probability) &&
                          std::abs(probability - static_cast<double>(exact) / outcomes) <=
                              1e-12,
                      label);
            total += probability;
        }
        t.require(std::abs(total - 1.0) < 1e-12, "sum=" + show(total));
    }
    return t.finish();
}
