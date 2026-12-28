#include <vector>
#include <algorithm>

class Solution {
public:
    int maxProfit(std::vector<int>& prices) {
        int holdOne = -prices[0];
        int cashOne = 0;
        int holdTwo = -prices[0];
        int cashTwo = 0;
        for (std::size_t day = 1; day < prices.size(); ++day) {
            int price = prices[day];
            int nextHoldOne = std::max(holdOne, -price);
            int nextCashOne = std::max(cashOne, holdOne + price);
            int nextHoldTwo = std::max(holdTwo, cashOne - price);
            int nextCashTwo = std::max(cashTwo, holdTwo + price);
            holdOne = nextHoldOne;
            cashOne = nextCashOne;
            holdTwo = nextHoldTwo;
            cashTwo = nextCashTwo;
        }
        return cashTwo;
    }
};
