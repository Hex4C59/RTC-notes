#include <vector>
#include <optional>
#include <stack>

class Solution {
public:
    bool verifyTreeOrder(std::vector<int>& postorder) {
        std::stack<int> ancestors;
        std::optional<int> upper;
        for (auto it = postorder.rbegin(); it != postorder.rend(); ++it) {
            int value = *it;
            if (upper && value >= *upper) return false;
            while (!ancestors.empty() && value < ancestors.top()) {
                upper = ancestors.top();
                ancestors.pop();
            }
            ancestors.push(value);
        }
        return true;
    }
};
