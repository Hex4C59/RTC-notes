#include <algorithm>
#include <vector>

class Solution {
public:
    int change(int amount, std::vector<int>& coins) {
        const long long limit = 2147483647LL;
        std::vector<long long> ways(amount + 1, 0);
        ways[0] = 1;
        for (int coin : coins) {
            for (int sum = coin; sum <= amount; ++sum) {
                ways[sum] = std::min(limit, ways[sum] + ways[sum - coin]);
            }
        }
        return static_cast<int>(ways[amount]);
    }
};
