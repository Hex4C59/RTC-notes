#include "../common/tree.hpp"
#include "../submit/112.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <unordered_map>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](TreeNode* root, int goal, bool expected) {
        auto input = shape(root);
        t.eq(Solution().hasPathSum(root, goal), expected, input + " goal=" + show(goal));
        t.eq(shape(root), input, "input changed");
    };
    Tree sample({5, 4, -2});
    check(sample.root, 3, true);
    check(sample.root, 5, false);
    check(nullptr, 0, false);
    Tree one({0});
    check(one.root, 0, true);
    Tree fewer({5, 1});
    check(fewer.root, 5, false);
    Tree deep;
    for (int i = 0; i < 5000; ++i) {
        auto* item = deep.node(1000);
        item->left = deep.root;
        deep.root = item;
    }
    check(deep.root, 1000, false);
    for (int trial = 0; trial < 260; ++trial) {
        Tree tree;
        tree.generate(t, t.number(1, 60));
        std::unordered_map<TreeNode*, TreeNode*> parent;
        std::vector<int> sums;
        for (auto* node : tree.nodes) {
            if (node->left) parent[node->left] = node;
            if (node->right) parent[node->right] = node;
            if (!node->left && !node->right) {
                int sum = 0;
                for (auto* item = node; item; item = parent[item])
                    sum += item->val;
                sums.push_back(sum);
            }
        }
        int goal = t.number(-60, 60);
        check(tree.root, goal, std::find(sums.begin(), sums.end(), goal) != sums.end());
        if (sums.front() >= -1000 && sums.front() <= 1000)
            check(tree.root, sums.front(), true);
    }
    return t.finish();
}
