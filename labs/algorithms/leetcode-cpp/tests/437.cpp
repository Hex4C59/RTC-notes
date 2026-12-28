#include "../common/tree.hpp"
#include "../submit/437.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](Tree& tree, int goal, int expected) {
        auto label = shape(tree.root);
        t.eq(solver.pathSum(tree.root, goal), expected, label + " goal=" + show(goal));
        t.eq(shape(tree.root), label, "input changed");
    };
    Tree demo({1, 0, 1});
    check(demo, 1, 3);
    Tree same({2, 3, 3});
    check(same, 0, 0);
    Tree one({0});
    check(one, 0, 1);
    Tree empty;
    check(empty, 0, 0);
    Tree wrap;
    for (int value : {1000000000, 1000000000, 1000000000, 1000000000, 294967296}) {
        auto* n = wrap.node(value);
        n->left = wrap.root;
        wrap.root = n;
    }
    check(wrap, 0, 0);
    Tree zeros, large;
    for (int i = 0; i < 1000; ++i) {
        auto* z = zeros.node(0);
        z->right = zeros.root;
        zeros.root = z;
        auto* n = large.node(1000000000);
        n->left = large.root;
        large.root = n;
    }
    check(zeros, 0, 500500);
    check(large, 0, 0);
    for (int trial = 0; trial < 380; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 60), -4, 4);
        int goal = t.number(-5, 5);
        int expected = 0;
        for (auto* start : tree.nodes) {
            std::queue<std::pair<TreeNode*, long long>> q;
            q.emplace(start, 0);
            while (!q.empty()) {
                auto [n, sum] = q.front();
                q.pop();
                sum += n->val;
                if (sum == goal) ++expected;
                if (n->left) q.emplace(n->left, sum);
                if (n->right) q.emplace(n->right, sum);
            }
        }
        check(tree, goal, expected);
    }
    return t.finish();
}
