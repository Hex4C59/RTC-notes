#include "../common/tree.hpp"
#include "../submit/98.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include "../common/bst.hpp"
#include <limits>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree, bool expected) {
        auto input = shape(tree.root);
        t.eq(Solution().isValidBST(tree.root), expected, input);
        t.eq(shape(tree.root), input, "input changed");
    };
    Tree demo({5, std::nullopt, 8, 4});
    check(demo, false);
    Tree same({3, 3});
    check(same, false);
    Tree good({5, 3, 8, 2, 4, 7});
    check(good, true);
    Tree extremes({0, std::numeric_limits<int>::min(), std::numeric_limits<int>::max()});
    check(extremes, true);
    Tree deep;
    rightChain(deep, 10000);
    check(deep, true);
    for (int trial = 0; trial < 350; ++trial) {
        Tree tree;
        if (trial % 2 == 0)
            tree.generate(t, t.number(1, 55), -10, 10);
        else
            makeSearchTree(tree, t, t.number(1, 55), 1000);
        bool valid = true;
        for (auto* root : tree.nodes) {
            for (auto* child : {root->left, root->right}) {
                if (!child) continue;
                std::queue<TreeNode*> q;
                q.push(child);
                while (!q.empty()) {
                    auto* item = q.front();
                    q.pop();
                    if (child == root->left ? item->val >= root->val
                                            : item->val <= root->val)
                        valid = false;
                    if (item->left) q.push(item->left);
                    if (item->right) q.push(item->right);
                }
            }
        }
        check(tree, valid);
    }
    return t.finish();
}
