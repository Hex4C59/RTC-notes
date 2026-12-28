#include <vector>
#include <utility>

class Solution {
public:
    std::vector<int> trainingPlan(std::vector<int>& actions) {
        int oddCount = 0;
        for (int read = 0; read < static_cast<int>(actions.size()); ++read) {
            if (actions[read] % 2 != 0) {
                std::swap(actions[oddCount], actions[read]);
                ++oddCount;
            }
        }
        return actions;
    }
};
