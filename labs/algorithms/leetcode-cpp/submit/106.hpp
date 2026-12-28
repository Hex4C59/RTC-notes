#include <unordered_map>
#include <vector>

class Solution {

    TreeNode* build(const std::vector<int>& postorder, int& index,
                    const std::unordered_map<int, int>& position, int begin, int end) {
        if (begin >= end) return nullptr;
        int value = postorder[index];
        --index;
        int middle = position.at(value);
        TreeNode* root = new TreeNode(value);
        root->right = build(postorder, index, position, middle + 1, end);
        root->left = build(postorder, index, position, begin, middle);
        return root;
    }

public:
    TreeNode* buildTree(std::vector<int>& inorder, std::vector<int>& postorder) {

        std::unordered_map<int, int> position;
        int count = static_cast<int>(inorder.size());
        for (int i = 0; i < count; ++i)
            position[inorder[i]] = i;
        int index = count - 1;
        return build(postorder, index, position, 0, count);
    }
};
