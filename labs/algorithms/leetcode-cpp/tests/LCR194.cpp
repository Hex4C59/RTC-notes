#include "../common/tree.hpp"
#include "../submit/LCR194.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](TreeNode* top, TreeNode* a, TreeNode* b, TreeNode* expected) {
        auto input = shape(top);
        auto* result = Solution().lowestCommonAncestor(top, a, b);
        t.require(result == expected,
                  show(a->val) + " / " + show(b->val) + " tree size=" + show(input.size()));
        t.eq(shape(top), input, "input changed");
    };
    Tree demo({8, 9, 5, 3, 6});
    auto& v = demo.nodes;
    check(v[0], v[3], v[4], v[1]);
    check(v[0], v[4], v[1], v[1]);
    check(v[0], v[3], v[2], v[0]);
    Tree deep;
    for (int i = 0; i < 10000; ++i) {
        auto* top = deep.node(i);
        top->right = deep.root;
        deep.root = top;
    }
    check(deep.root, deep.nodes[0], deep.nodes[1], deep.nodes[1]);
    for (int trial = 0; trial < 230; ++trial) {
        Tree tree;
        int count = t.number(2, 70);
        tree.generate(t, count);
        for (int i = 0; i < count; ++i)
            tree.nodes[i]->val = i - 30;
        int first = t.number(0, count - 1),
            second = (first + t.number(1, count - 1)) % count;
        auto path = [&](TreeNode* target) {
            std::vector<TreeNode*> result;
            std::function<bool(TreeNode*)> find = [&](TreeNode* node) {
                if (!node) return false;
                result.push_back(node);
                if (node == target || find(node->left) || find(node->right)) return true;
                result.pop_back();
                return false;
            };
            find(tree.root);
            return result;
        };
        auto left = path(tree.nodes[first]), right = path(tree.nodes[second]);
        std::size_t len = 0;
        while (len < left.size() && len < right.size() && left[len] == right[len])
            ++len;
        check(tree.root, tree.nodes[first], tree.nodes[second], left[len - 1]);
    }
    return t.finish();
}
