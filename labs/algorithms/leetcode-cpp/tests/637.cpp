#include "../common/tree.hpp"
#include "../submit/637.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <functional>
#include <limits>
#include <cmath>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](TreeNode* root, const std::vector<double>& expected) {
        auto input = shape(root);
        auto actual = Solution().averageOfLevels(root);
        t.eq(actual.size(), expected.size(), input);
        for (std::size_t i = 0; i < expected.size(); ++i)
            t.require(std::abs(actual[i] - expected[i]) <= 1e-5, input + " row " + show(i));
        t.eq(shape(root), input, "input changed");
    };
    const auto none = std::nullopt;
    Tree demo({8, 2, 5, none, 6});

    check(demo.root, {8, 3.5, 6});
    Tree only({-6});
    check(only.root, {-6});
    const int low = std::numeric_limits<int>::min();
    const int high = std::numeric_limits<int>::max();
    Tree mix({0, high, low});
    check(mix.root, {0, -0.5});
    Tree large({0, high, high, low, low, low, low});
    check(large.root, {0, double(high), double(low)});

    Tree big;
    big.generate(t, 10000, 0, 0);
    for (int trial = 0; trial < 260; ++trial) {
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
        std::vector<double> expected;
        for (auto& row : rows) {
            long double mean = 0;
            for (int value : row)
                mean += static_cast<long double>(value) / row.size();
            expected.push_back(static_cast<double>(mean));
        }
        check(tree.root, expected);
    }
    return t.finish();
}
