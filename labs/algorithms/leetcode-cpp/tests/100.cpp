#include "../common/tree.hpp"
#include "../submit/100.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](TreeNode* a, TreeNode* b) {
        auto aa = shape(a), bb = shape(b);
        t.eq(Solution().isSameTree(a, b), aa == bb, aa + " / " + bb);
        t.eq(shape(a), aa, "first input changed");
        t.eq(shape(b), bb, "second input changed");
    };
    check(nullptr, nullptr);
    Tree first({2, 5}), second({2, std::nullopt, 5}), same({2, 5}), other({2, 6});
    check(first.root, second.root);
    check(first.root, same.root);
    check(first.root, other.root);
    check(nullptr, same.root);
    for (int trial = 0; trial < 300; ++trial) {
        Tree a, b;
        a.generate(t, t.number(0, 100), -10000, 10000);
        auto copy = [&](TreeNode* node) { return node ? b.node(node->val) : nullptr; };
        b.root = copy(a.root);
        std::queue<std::pair<TreeNode*, TreeNode*>> pending;
        if (a.root) pending.emplace(a.root, b.root);
        while (!pending.empty()) {
            auto [left, right] = pending.front();
            pending.pop();
            right->left = copy(left->left);
            right->right = copy(left->right);
            if (right->left) pending.emplace(left->left, right->left);
            if (right->right) pending.emplace(left->right, right->right);
        }
        check(a.root, b.root);
        if (b.root) {
            auto* target = b.nodes[t.number(0, static_cast<int>(b.nodes.size()) - 1)];
            target->val = target->val == 0 ? 1 : 0;
            check(a.root, b.root);
        }
    }
    return t.finish();
}
