#include "../common/tree.hpp"
#include "../submit/102.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](TreeNode* root, const std::vector<std::vector<int>>& expected) {
        std::string label = shape(root);
        t.eq(Solution().levelOrder(root), expected, label);
        t.eq(shape(root), label, "input links changed");
    };
    Tree demo({6, 4, 9, 8});
    check(demo.root, {{6}, {4, 9}, {8}});
    check(nullptr, {});
    Tree one({-3});
    check(one.root, {{-3}});
    Tree gaps({1, std::nullopt, 3, 2, 4});
    check(gaps.root, {{1}, {3}, {2, 4}});
    Tree deep;
    for (int i = 0; i < 2000; ++i) {
        auto* item = deep.node(5);
        item->left = deep.root;
        deep.root = item;
    }
    check(deep.root, std::vector<std::vector<int>>(2000, {5}));
    for (int trial = 0; trial < 250; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 60));
        std::vector<std::vector<int>> expected;
        auto visit = [&](auto& self, TreeNode* node, std::size_t depth) -> void {
            if (!node) return;
            if (expected.size() == depth) expected.emplace_back();
            expected[depth].push_back(node->val);
            self(self, node->left, depth + 1);
            self(self, node->right, depth + 1);
        };
        visit(visit, tree.root, 0);
        check(tree.root, expected);
    }
    return t.finish();
}
