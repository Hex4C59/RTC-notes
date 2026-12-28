#include "../common/tree.hpp"
#include "../submit/108.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        const auto expected = values;
        auto label = show(expected);
        auto* result = Solution().sortedArrayToBST(values);
        std::vector<int> actual;
        std::unordered_set<TreeNode*> seen;
        std::function<int(TreeNode*)> inspect = [&](TreeNode* root) {
            if (!root) return 0;
            t.require(seen.insert(root).second, label + " repeated node");
            int left = inspect(root->left);
            actual.push_back(root->val);
            int right = inspect(root->right);
            t.require(std::abs(left - right) <= 1, label + " height mismatch");
            return 1 + std::max(left, right);
        };
        inspect(result);
        t.eq(actual, expected, label);
        releaseNewTree(result);
    };
    check({-2, 1, 4, 8});
    check({-10000});
    check({0, 1});
    check({-1, 0, 1});
    check({0, 1, 2, 3, 4, 5});
    std::vector<int> many;
    for (int i = -10000; i < 0; ++i)
        many.push_back(i);
    check(many);
    for (int trial = 0; trial < 290; ++trial) {
        auto a = t.numbers(t.number(1, 130), -10000, 10000);
        std::sort(a.begin(), a.end());
        a.erase(std::unique(a.begin(), a.end()), a.end());
        check(a);
    }
    return t.finish();
}
