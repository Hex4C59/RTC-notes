#include <algorithm>
#include <vector>

class Solution {
public:
    int maxProfit(int k, std::vector<int>& prices) {
        std::vector<int> cash(k + 1, 0);
        std::vector<int> hold(k + 1, -prices[0]);
        for (std::size_t day = 1; day < prices.size(); ++day) {
            int price = prices[day];
            for (int trades = k; trades >= 1; --trades) {
                cash[trades] = std::max(cash[trades], hold[trades] + price);
                hold[trades] = std::max(hold[trades], cash[trades - 1] - price);
            }
        }
        return cash[k];
    }
};
