#include <algorithm>
#include <vector>

class Solution {
public:
    int rob(std::vector<int>& nums) {

        int twoBack = 0;
        int oneBack = 0;
        for (int value : nums) {
            int take = twoBack + value;
            int skip = oneBack;
            int current = std::max(take, skip);
            twoBack = oneBack;
            oneBack = current;
        }
        return oneBack;
    }
};
