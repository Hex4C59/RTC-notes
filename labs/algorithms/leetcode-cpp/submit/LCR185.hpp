#include <vector>

class Solution {
public:
    std::vector<double> statisticsProbability(int num) {
        std::vector<long long> counts(6 * num + 1, 0);
        counts[0] = 1;
        long long outcomes = 1;
        for (int dice = 1; dice <= num; ++dice) {
            std::vector<long long> next(6 * num + 1, 0);
            for (int sum = dice - 1; sum <= 6 * (dice - 1); ++sum) {
                for (int face = 1; face <= 6; ++face) {
                    next[sum + face] += counts[sum];
                }
            }
            counts.swap(next);
            outcomes *= 6;
        }
        std::vector<double> probabilities;
        for (int sum = num; sum <= 6 * num; ++sum) {
            probabilities.push_back(static_cast<double>(counts[sum]) / outcomes);
        }
        return probabilities;
    }
};
