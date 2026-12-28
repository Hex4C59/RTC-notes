#include "../common/tree.hpp"
#include "../submit/LCR153.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <algorithm>
#include <unordered_map>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](Tree& tree, int target) {
        auto input = shape(tree.root);
        using Paths = std::vector<std::vector<int>>;
        Paths expected;
        std::unordered_map<TreeNode*, TreeNode*> parent;
        for (auto* node : tree.nodes) {
            if (node->left) parent[node->left] = node;
            if (node->right) parent[node->right] = node;
        }
        for (auto* leaf : tree.nodes) {
            if (leaf->left || leaf->right) continue;
            std::vector<int> path;
            int sum = 0;
            for (auto* node = leaf; node; node = parent[node]) {
                path.push_back(node->val);
                sum += node->val;
            }
            if (sum == target) {
                std::reverse(path.begin(), path.end());
                expected.push_back(path);
            }
        }
        auto actual = solver.pathTarget(tree.root, target);
        std::sort(actual.begin(), actual.end());
        std::sort(expected.begin(), expected.end());
        t.eq(actual, expected, input + " goal=" + show(target));
        t.eq(shape(tree.root), input, "input changed");
    };
    Tree demo({4, 2, 1, -1, 2});
    check(demo, 5);
    check(demo, 4);
    check(demo, 6);
    Tree same({1, 2, 2});
    check(same, 3);
    Tree none;
    check(none, 0);
    Tree one({0});
    check(one, 0);
    Tree deep;
    for (int i = 0; i < 5000; ++i) {
        auto* node = deep.node(i % 2 == 0 ? -1000 : 1000);
        node->left = deep.root;
        deep.root = node;
    }
    check(deep, 0);
    for (int trial = 0; trial < 430; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 58), -5, 5);
        check(tree, t.number(-15, 15));
    }
    return t.finish();
}
