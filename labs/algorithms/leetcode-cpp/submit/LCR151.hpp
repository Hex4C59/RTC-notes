#include <deque>
#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> decorateRecord(TreeNode* root) {
        std::vector<std::vector<int>> rows;
        if (root == nullptr) return rows;
        std::deque<TreeNode*> pending{root};
        bool leftToRight = true;
        while (!pending.empty()) {
            int count = static_cast<int>(pending.size());
            rows.emplace_back();
            for (int i = 0; i < count; ++i) {
                if (leftToRight) {
                    TreeNode* lamp = pending.front();
                    pending.pop_front();
                    rows.back().push_back(lamp->val);
                    if (lamp->left) pending.push_back(lamp->left);
                    if (lamp->right) pending.push_back(lamp->right);
                } else {
                    TreeNode* lamp = pending.back();
                    pending.pop_back();
                    rows.back().push_back(lamp->val);
                    if (lamp->right) pending.push_front(lamp->right);
                    if (lamp->left) pending.push_front(lamp->left);
                }
            }
            leftToRight = !leftToRight;
        }
        return rows;
    }
};
