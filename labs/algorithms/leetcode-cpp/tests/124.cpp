#include "../common/tree.hpp"
#include "../submit/124.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](Tree& tree, int expected) {
        auto label = shape(tree.root);
        t.eq(solver.maxPathSum(tree.root), expected, label);
        t.eq(shape(tree.root), label, "input changed");
    };
    Tree demo({-8, 5, -3, 4, 6});
    check(demo, 15);
    Tree only({-9});
    check(only, -9);
    Tree allNegative({-5, -1, -8});
    check(allNegative, -1);
    Tree line;
    for (int i = 0; i < 30000; ++i) {
        auto* top = line.node(1000);
        top->left = line.root;
        line.root = top;
    }
    check(line, 30000000);
    for (int trial = 0; trial < 220; ++trial) {
        Tree tree;
        tree.generate(t, t.number(1, 30), -1000, 1000);
        std::unordered_map<TreeNode*, std::vector<TreeNode*>> edges;
        for (auto* parent : tree.nodes) {
            for (auto* child : {parent->left, parent->right}) {
                if (child) {
                    edges[child].push_back(parent);
                    edges[parent].push_back(child);
                }
            }
        }
        int expected = tree.root->val;
        std::function<void(TreeNode*, TreeNode*, int)> walk =
            [&](TreeNode* node, TreeNode* previous, int sum) {
                sum += node->val;
                expected = std::max(expected, sum);
                for (auto* next : edges[node])
                    if (next != previous) walk(next, node, sum);
            };
        for (auto* start : tree.nodes)
            walk(start, nullptr, 0);
        check(tree, expected);
    }
    return t.finish();
}
