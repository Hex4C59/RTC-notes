#include <vector>

class Solution {
public:
    std::vector<int> topKFrequent(std::vector<int>& nums, int k) {
        const int offset = 10000;
        std::vector<int> count(2 * offset + 1, 0);
        for (int value : nums)
            ++count[value + offset];
        int n = static_cast<int>(nums.size());
        std::vector<std::vector<int>> byFrequency(n + 1);
        for (int value = -offset; value <= offset; ++value) {
            int times = count[value + offset];
            if (times > 0) byFrequency[times].push_back(value);
        }
        std::vector<int> answer;
        for (int times = n; times >= 1; --times) {
            for (int value : byFrequency[times]) {
                answer.push_back(value);
                if (static_cast<int>(answer.size()) == k) return answer;
            }
        }
        return answer;
    }
};
