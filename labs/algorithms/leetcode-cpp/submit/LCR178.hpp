#include <unordered_map>
#include <vector>

class Solution {
public:
    int trainingPlan(std::vector<int>& actions) {
        std::unordered_map<int, int> counts;
        for (int value : actions)
            ++counts[value];
        for (int value : actions)
            if (counts[value] == 1) return value;
        return 0;
    }
};
