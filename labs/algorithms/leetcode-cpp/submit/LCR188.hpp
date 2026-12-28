#include <vector>
#include <algorithm>

class Solution {
public:
    int bestTiming(std::vector<int>& prices) {
        if (prices.size() < 2) return 0;
        int highestLater = prices.back();
        int best = 0;
        for (int day = static_cast<int>(prices.size()) - 2; day >= 0; --day) {
            int profit = highestLater - prices[day];
            best = std::max(best, profit);
            highestLater = std::max(highestLater, prices[day]);
        }
        return best;
    }
};
