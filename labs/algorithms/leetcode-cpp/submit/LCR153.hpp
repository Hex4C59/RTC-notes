#include <vector>

class Solution {

    void visit(TreeNode* node, int remaining, std::vector<int>& path,
               std::vector<std::vector<int>>& answers) {
        if (!node) return;
        path.push_back(node->val);
        remaining -= node->val;
        if (!node->left && !node->right) {
            if (remaining == 0) answers.push_back(path);
        } else {
            visit(node->left, remaining, path, answers);
            visit(node->right, remaining, path, answers);
        }
        path.pop_back();
    }

public:
    std::vector<std::vector<int>> pathTarget(TreeNode* root, int target) {

        std::vector<int> path;
        std::vector<std::vector<int>> answers;
        visit(root, target, path, answers);
        return answers;
    }
};
