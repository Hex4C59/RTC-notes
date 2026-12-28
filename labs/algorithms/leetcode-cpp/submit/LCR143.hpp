#include <stack>

class Solution {

    bool matches(TreeNode* source, TreeNode* pattern) {
        if (pattern == nullptr) return true;
        if (source == nullptr || source->val != pattern->val) return false;
        if (!matches(source->left, pattern->left)) return false;
        return matches(source->right, pattern->right);
    }

public:
    bool isSubStructure(TreeNode* A, TreeNode* B) {

        if (!A || !B) return false;
        std::stack<TreeNode*> starts;
        starts.push(A);
        while (!starts.empty()) {
            TreeNode* start = starts.top();
            starts.pop();
            if (matches(start, B)) return true;
            if (start->right) starts.push(start->right);
            if (start->left) starts.push(start->left);
        }
        return false;
    }
};
