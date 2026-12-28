#include "../common/tree.hpp"
#include "../submit/114.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree) {
        auto label = shape(tree.root);
        std::vector<TreeNode*> todo, order;
        std::vector<int> values;
        if (tree.root) todo.push_back(tree.root);
        while (!todo.empty()) {
            auto* item = todo.back();
            todo.pop_back();
            order.push_back(item);
            values.push_back(item->val);
            if (item->right) todo.push_back(item->right);
            if (item->left) todo.push_back(item->left);
        }
        Solution().flatten(tree.root);
        TreeNode* node = tree.root;
        for (std::size_t i = 0; i < order.size(); ++i) {
            t.require(node == order[i] && node->left == nullptr && node->val == values[i],
                      "tree size=" + show(order.size()) + " preorder index=" + show(i));
            node = node->right;
        }
        t.require(node == nullptr, label);
    };
    Tree demo({8, 2, 9, 6});
    check(demo);
    Tree empty;
    check(empty);
    Tree one({0});
    check(one);
    Tree trick({1, 2, 5, 3, 4, std::nullopt, std::nullopt, std::nullopt, std::nullopt, 6});
    check(trick);
    Tree deep;
    for (int i = 0; i < 2000; ++i) {
        auto* n = deep.node(i % 20);
        n->left = deep.root;
        deep.root = n;
    }
    check(deep);
    for (int trial = 0; trial < 280; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 80), -5, 5);
        check(tree);
    }
    return t.finish();
}
