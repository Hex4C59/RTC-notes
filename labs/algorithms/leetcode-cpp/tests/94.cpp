#include "../common/tree.hpp"
#include "../submit/94.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](TreeNode* root, const std::vector<int>& expected) {
        auto input = shape(root);
        t.eq(Solution().inorderTraversal(root), expected, input);
        t.eq(shape(root), input, "input changed");
    };
    check(nullptr, {});
    Tree one({5});
    check(one.root, {5});
    Tree demo({2, 1, std::nullopt, std::nullopt, 3});
    check(demo.root, {1, 3, 2});
    Tree deep;
    for (int i = 1; i <= 100; ++i) {
        auto* top = deep.node(i);
        top->left = deep.root;
        deep.root = top;
    }
    std::vector<int> order;
    for (int i = 1; i <= 100; ++i)
        order.push_back(i);
    check(deep.root, order);
    for (int trial = 0; trial < 300; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 100), -100, 100);
        order.clear();
        std::function<void(TreeNode*)> visit = [&](TreeNode* node) {
            if (!node) return;
            visit(node->left);
            order.push_back(node->val);
            visit(node->right);
        };
        visit(tree.root);
        check(tree.root, order);
    }
    return t.finish();
}
