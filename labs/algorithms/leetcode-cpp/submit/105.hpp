#include <unordered_map>
#include <vector>

class Solution {

    TreeNode* build(const std::vector<int>& preorder, int& index,
                    const std::unordered_map<int, int>& position, int begin, int end) {
        if (begin >= end) return nullptr;
        int value = preorder[index];
        ++index;
        int middle = position.at(value);
        TreeNode* root = new TreeNode(value);
        root->left = build(preorder, index, position, begin, middle);
        root->right = build(preorder, index, position, middle + 1, end);
        return root;
    }

public:
    TreeNode* buildTree(std::vector<int>& preorder, std::vector<int>& inorder) {

        std::unordered_map<int, int> position;
        int count = static_cast<int>(inorder.size());
        for (int i = 0; i < count; ++i)
            position[inorder[i]] = i;
        int index = 0;
        return build(preorder, index, position, 0, count);
    }
};
