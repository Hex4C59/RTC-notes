#include "../common/tree.hpp"
#include "../submit/106.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](Tree& source) {
        std::vector<int> postorder, inorder;
        std::vector<std::pair<TreeNode*, int>> stack{{source.root, 0}};
        while (!stack.empty()) {
            auto [node, stage] = stack.back();
            stack.pop_back();
            if (!node) continue;
            if (stage == 0) {

                stack.emplace_back(node, 1);
                stack.emplace_back(node->left, 0);
            } else if (stage == 1) {
                inorder.push_back(node->val);
                stack.emplace_back(node, 2);
                stack.emplace_back(node->right, 0);
            } else {
                postorder.push_back(node->val);
            }
        }
        auto label = show(postorder) + " with " + show(inorder);
        auto* copy = solver.buildTree(inorder, postorder);
        t.eq(shape(copy), shape(source.root), label);
        releaseNewTree(copy);
    };
    Tree sample({4, 2, 7, std::nullopt, std::nullopt, 6});
    check(sample);
    Tree only({-3000});
    check(only);
    Tree zig({-1, 3, 1, 2, 7, 4, 5});
    check(zig);
    Tree deep;
    for (int i = 0; i < 3000; ++i) {
        auto* node = deep.node(i);
        if (i % 2 == 0)
            node->right = deep.root;
        else
            node->left = deep.root;
        deep.root = node;
    }
    check(deep);
    for (int trial = 0; trial < 260; ++trial) {
        Tree tree;
        int count = t.number(1, 120);
        tree.generate(t, count);
        std::vector<int> keys;
        for (int i = 0; i < count; ++i)
            keys.push_back(i - 59);
        for (int i = 0; i < count; ++i) {
            std::swap(keys[i], keys[t.number(i, count - 1)]);
            tree.nodes[i]->val = keys[i];
        }
        check(tree);
    }
    return t.finish();
}
