#include <vector>
#include <algorithm>

class Solution {
public:
    int coinChange(std::vector<int>& coins, int amount) {

        int impossible = amount + 1;
        std::vector<int> fewest(amount + 1, impossible);
        fewest[0] = 0;
        for (int total = 1; total <= amount; ++total) {
            for (int coin : coins) {
                if (coin > total) continue;
                int previous = total - coin;
                if (fewest[previous] == impossible) continue;
                int candidate = fewest[previous] + 1;
                fewest[total] = std::min(fewest[total], candidate);
            }
        }
        if (fewest[amount] == impossible) return -1;
        return fewest[amount];
    }
};
