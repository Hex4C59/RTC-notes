#include <vector>

class Solution {
public:
    int findKthLargest(std::vector<int>& nums, int k) {

        const int minimum = -10000;
        const int maximum = 10000;
        std::vector<int> frequency(maximum - minimum + 1, 0);
        for (int value : nums) {
            ++frequency[value - minimum];
        }
        for (int value = maximum; value >= minimum; --value) {
            int copies = frequency[value - minimum];
            if (k <= copies) return value;
            k -= copies;
        }
        return minimum;
    }
};
