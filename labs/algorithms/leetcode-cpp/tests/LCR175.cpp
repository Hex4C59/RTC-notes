#include "../common/tree.hpp"
#include "../submit/LCR175.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree, int answer) {
        const auto before = shape(tree.root);
        t.eq(Solution().calculateDepth(tree.root), answer, before);
        t.eq(shape(tree.root), before, "changed links");
    };
    Tree empty;
    check(empty, 0);
    Tree one({1});
    check(one, 1);
    Tree demo({1, 4, 7, std::nullopt, 8});
    check(demo, 3);
    Tree mixed({1, 2, 3, 4, std::nullopt, 5, 6});
    check(mixed, 3);
    Tree deep;
    for (int i = 0; i < 10000; ++i) {
        auto* node = deep.node(1);
        node->left = deep.root;
        deep.root = node;
    }
    check(deep, 10000);
    Tree full(std::vector<std::optional<int>>(8191, 3));
    check(full, 13);
    for (int trial = 0; trial < 340; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 90));
        auto height = [&](auto& self, TreeNode* node) -> int {
            if (!node) return 0;
            return 1 + std::max(self(self, node->left), self(self, node->right));
        };
        check(tree, height(height, tree.root));
    }
    return t.finish();
}
