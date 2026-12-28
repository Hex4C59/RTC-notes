#include "../common/tree.hpp"
#include "../submit/103.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](TreeNode* root, const std::vector<std::vector<int>>& expected) {
        auto input = shape(root);
        auto actual = Solution().zigzagLevelOrder(root);
        t.eq(actual, expected, input);
        t.eq(shape(root), input, "input changed");
    };
    const auto none = std::nullopt;
    Tree demo({8, 2, 5, none, 6});

    check(demo.root, {{8}, {5, 2}, {6}});
    check(nullptr, {});
    Tree only({6});
    check(only.root, {{6}});
    Tree gaps({2, 3, 4, none, 5, 6});
    check(gaps.root, {{2}, {4, 3}, {5, 6}});
    Tree full({1, 2, 3, 4, 5, 6, 7});
    check(full.root, {{1}, {3, 2}, {4, 5, 6, 7}});

    Tree big;
    big.generate(t, 2000, 0, 0);
    for (int trial = 0; trial < 250; ++trial) {
        Tree small;
        if (trial != 0) small.generate(t, t.number(1, 70), -100, 100);
        auto& tree = trial == 0 ? big : small;
        std::vector<std::vector<int>> rows;
        std::function<void(TreeNode*, int)> collect = [&](TreeNode* node, int level) {
            if (!node) return;
            if (level == static_cast<int>(rows.size())) rows.emplace_back();
            rows[level].push_back(node->val);
            collect(node->left, level + 1);
            collect(node->right, level + 1);
        };
        collect(tree.root, 0);
        for (std::size_t i = 1; i < rows.size(); i += 2)
            std::reverse(rows[i].begin(), rows[i].end());
        check(tree.root, rows);
    }
    return t.finish();
}
