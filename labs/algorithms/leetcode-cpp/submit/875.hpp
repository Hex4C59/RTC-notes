#include <algorithm>
#include <vector>

class Solution {
public:
    int minEatingSpeed(std::vector<int>& piles, int h) {
        int low = 1;
        int high = *std::max_element(piles.begin(), piles.end());
        while (low < high) {
            int speed = low + (high - low) / 2;
            long long hours = 0;
            for (int pile : piles) {
                hours += 1 + (pile - 1) / speed;
            }
            if (hours <= h)
                high = speed;
            else
                low = speed + 1;
        }
        return low;
    }
};
