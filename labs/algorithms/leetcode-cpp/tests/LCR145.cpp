#include "../common/tree.hpp"
#include "../submit/LCR145.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](Tree& tree, bool expected) {
        auto input = shape(tree.root);
        Solution s;
        t.eq(s.checkSymmetricTree(tree.root), expected, input);

        t.eq(shape(tree.root), input, "input changed");
    };
    const auto none = std::nullopt;
    Tree empty;
    check(empty, true);
    Tree demo({9, 2, 2, 6, none, none, 6});
    check(demo, true);
    Tree bad({8, 2, 2, none, 4, none, 4});
    check(bad, false);
    Tree solo({2});
    check(solo, true);
    Tree deep;
    deep.root = deep.node(0);
    auto* bottom = deep.root;
    for (int i = 1; i < 1000; ++i) {
        bottom->left = deep.node(1);
        bottom = bottom->left;
    }
    check(deep, false);
    for (int trial = 0; trial < 240; ++trial) {
        Tree tree;
        tree.generate(t, t.number(1, 499), -100, 100);
        TreeNode* half = tree.root;
        tree.root = tree.node(42);
        tree.root->left = half;
        std::function<TreeNode*(TreeNode*)> reflect = [&](TreeNode* n) -> TreeNode* {
            if (!n) return nullptr;
            auto* item = tree.node(n->val);
            item->right = reflect(n->left);
            item->left = reflect(n->right);
            return item;
        };
        tree.root->right = reflect(half);
        check(tree, true);
        tree.nodes.back()->val = tree.nodes.back()->val == 0 ? 1 : 0;
        check(tree, false);
    }
    return t.finish();
}
