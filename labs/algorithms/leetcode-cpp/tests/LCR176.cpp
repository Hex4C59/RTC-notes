#include "../common/tree.hpp"
#include "../submit/LCR176.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <queue>
#include <cstdlib>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree, bool expected) {
        auto label = shape(tree.root);
        t.eq(Solution().isBalanced(tree.root), expected, label);
        t.eq(shape(tree.root), label, "input changed");
    };
    Tree empty;
    check(empty, true);
    Tree one({1});
    check(one, true);
    Tree small({7, 2, std::nullopt, 4});
    check(small, false);
    Tree balanced({9, 3, 7, 2, 6, std::nullopt, 4});
    check(balanced, true);
    Tree hidden({0, 1, 2, 3, std::nullopt, 4, 5, 6});
    check(hidden, false);
    Tree full(std::vector<std::optional<int>>(10000, 10));
    check(full, true);
    Tree deep;
    for (int i = 0; i < 10000; ++i) {
        auto* node = deep.node(1);
        node->right = deep.root;
        deep.root = node;
    }
    check(deep, false);
    for (int trial = 0; trial < 370; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 65));
        auto height = [&](TreeNode* root) {
            std::queue<TreeNode*> queue;
            if (root) queue.push(root);
            int depth = 0;
            while (!queue.empty()) {
                auto n = queue.size();
                ++depth;
                for (std::size_t i = 0; i < n; ++i) {
                    auto* node = queue.front();
                    queue.pop();
                    if (node->left) queue.push(node->left);
                    if (node->right) queue.push(node->right);
                }
            }
            return depth;
        };
        bool expected = true;
        for (TreeNode* node : tree.nodes) {
            if (std::abs(height(node->left) - height(node->right)) > 1) expected = false;
        }
        check(tree, expected);
    }
    return t.finish();
}
