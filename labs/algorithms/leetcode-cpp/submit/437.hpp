#include <unordered_map>

class Solution {

    int countEndingBelow(TreeNode* node, long long prefix, int target,
                         std::unordered_map<long long, int>& seen) {
        if (node == nullptr) return 0;
        long long sum = prefix + node->val;
        auto match = seen.find(sum - target);
        int count = match == seen.end() ? 0 : match->second;
        ++seen[sum];
        count += countEndingBelow(node->left, sum, target, seen);
        count += countEndingBelow(node->right, sum, target, seen);
        if (--seen[sum] == 0) seen.erase(sum);
        return count;
    }

public:
    int pathSum(TreeNode* root, int targetSum) {

        std::unordered_map<long long, int> seen;
        seen[0] = 1;
        return countEndingBelow(root, 0, targetSum, seen);
    }
};
