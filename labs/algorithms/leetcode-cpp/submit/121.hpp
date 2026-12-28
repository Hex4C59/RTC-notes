#include <vector>
#include <algorithm>

class Solution {
public:
    int maxProfit(std::vector<int>& prices) {

        int cheapest = prices[0];
        int best = 0;
        for (int day = 1; day < static_cast<int>(prices.size()); ++day) {
            int profit = prices[day] - cheapest;
            best = std::max(best, profit);
            cheapest = std::min(cheapest, prices[day]);
        }
        return best;
    }
};
