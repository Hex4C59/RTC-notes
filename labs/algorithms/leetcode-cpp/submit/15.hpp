#include <algorithm>
#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> threeSum(std::vector<int>& nums) {

        std::sort(nums.begin(), nums.end());
        int n = static_cast<int>(nums.size());
        std::vector<std::vector<int>> triples;
        for (int first = 0; first + 2 < n; ++first) {
            if (first > 0 && nums[first] == nums[first - 1]) continue;
            if (nums[first] > 0) break;
            int left = first + 1;
            int right = n - 1;
            while (left < right) {
                int sum = nums[first] + nums[left] + nums[right];
                if (sum < 0)
                    ++left;
                else if (sum > 0)
                    --right;
                else {
                    int middle = nums[left];
                    int last = nums[right];
                    triples.push_back({nums[first], middle, last});
                    while (left < right && nums[left] == middle)
                        ++left;
                    while (left < right && nums[right] == last)
                        --right;
                }
            }
        }
        return triples;
    }
};
