#include "../common/tree.hpp"
#include "../submit/199.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](TreeNode* root, const std::vector<int>& expected) {
        auto input = shape(root);
        auto actual = Solution().rightSideView(root);
        t.eq(actual, expected, input);
        t.eq(shape(root), input, "input changed");
    };
    const auto none = std::nullopt;
    Tree demo({8, 2, 5, none, 6});

    check(demo.root, {8, 5, 6});
    check(nullptr, {});
    Tree only({1});
    check(only.root, {1});
    Tree gaps({2, 3, 4, none, 5, 6});
    check(gaps.root, {2, 4, 6});

    Tree big;
    big.generate(t, 100, 0, 0);
    for (int trial = 0; trial < 240; ++trial) {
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
        std::vector<int> expected;
        for (auto& row : rows)
            expected.push_back(row.back());
        check(tree.root, expected);
    }
    return t.finish();
}
