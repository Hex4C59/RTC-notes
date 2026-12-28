// Include after trees.hpp. Give an arbitrary shape distinct keys in inorder.
#include <set>
inline std::vector<int> makeSearchTree(Tree& tree, Checks& test, int count, int maximum) {
    tree.generate(test, count);
    std::set<int> values;
    while (static_cast<int>(values.size()) < count)
        values.insert(test.number(0, maximum));
    std::vector<int> keys(values.begin(), values.end());
    std::vector<TreeNode*> stack;
    auto* current = tree.root;
    std::size_t index = 0;
    while (current || !stack.empty()) {
        while (current) {
            stack.push_back(current);
            current = current->left;
        }
        current = stack.back();
        stack.pop_back();
        current->val = keys[index++];
        current = current->right;
    }
    return keys;
}
inline void rightChain(Tree& tree, int count) {
    for (int i = count - 1; i >= 0; --i) {
        auto* node = tree.node(i);
        node->right = tree.root;
        tree.root = node;
    }
}
