#include "../common/tree.hpp"
#include "../submit/LCR151.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree) {
        const std::string label = shape(tree.root);
        std::vector<std::vector<int>> rows;
        auto collect = [&](auto& self, TreeNode* node, std::size_t level) -> void {
            if (!node) return;
            if (level == rows.size()) rows.emplace_back();
            rows[level].push_back(node->val);
            self(self, node->left, level + 1);
            self(self, node->right, level + 1);
        };
        collect(collect, tree.root, 0);
        auto expected = rows;
        for (std::size_t level = 1; level < expected.size(); level += 2)
            std::reverse(expected[level].begin(), expected[level].end());
        t.eq(Solution().decorateRecord(tree.root), expected, label);
        t.eq(shape(tree.root), label, "input changed");
    };
    Tree demo({9, 3, 7, 2, 6, std::nullopt, 4});
    check(demo);
    Tree one({0});
    check(one);
    Tree empty;
    check(empty);
    Tree holes({1, std::nullopt, 2, 3, 4, std::nullopt, 8, 9, 5});
    check(holes);
    Tree longPath;
    for (int i = 0; i < 1000; ++i) {
        auto* node = longPath.node(i);
        node->left = longPath.root;
        longPath.root = node;
    }
    check(longPath);
    Tree wide(std::vector<std::optional<int>>(1000, 1));
    check(wide);
    for (int trial = 0; trial < 320; ++trial) {
        Tree random;
        random.generate(t, t.number(1, 75), 1, 12);
        check(random);
    }
    return t.finish();
}
