#include <unordered_map>
#include <unordered_set>
#include <vector>

class Solution {
public:
    TreeNode* lowestCommonAncestor(TreeNode* root, TreeNode* p, TreeNode* q) {
        std::unordered_map<TreeNode*, TreeNode*> parent;
        parent[root] = nullptr;
        std::vector<TreeNode*> pending{root};
        while (parent.count(p) == 0 || parent.count(q) == 0) {
            TreeNode* node = pending.back();
            pending.pop_back();
            if (node->left != nullptr) {
                parent[node->left] = node;
                pending.push_back(node->left);
            }
            if (node->right != nullptr) {
                parent[node->right] = node;
                pending.push_back(node->right);
            }
        }
        std::unordered_set<TreeNode*> ancestors;
        for (TreeNode* node = p; node != nullptr; node = parent.at(node)) {
            ancestors.insert(node);
        }
        TreeNode* answer = q;
        while (ancestors.count(answer) == 0)
            answer = parent.at(answer);
        return answer;
    }
};
