#include <vector>
#include <unordered_map>

class Solution {
public:
    int subarraySum(std::vector<int>& nums, int k) {

        std::unordered_map<int, int> frequency;
        frequency[0] = 1;
        int prefix = 0;
        int answer = 0;
        for (int value : nums) {
            prefix += value;
            int needed = prefix - k;
            auto found = frequency.find(needed);
            if (found != frequency.end()) {
                answer += found->second;
            }
            ++frequency[prefix];
        }
        return answer;
    }
};
