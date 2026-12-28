#include "../common/tree.hpp"
#include "../submit/226.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree) {
        auto label = shape(tree.root);
        std::vector<TreeNode> snapshot;
        for (auto* node : tree.nodes)
            snapshot.push_back(*node);
        Solution s;
        t.require(s.invertTree(tree.root) == tree.root, label + " root identity");
        for (std::size_t i = 0; i < snapshot.size(); ++i) {
            auto* v = tree.nodes[i];
            auto old = snapshot[i];
            t.require(v->val == old.val && v->left == old.right && v->right == old.left,
                      label);
        }
        t.require(s.invertTree(tree.root) == tree.root, "invert twice");
        t.eq(shape(tree.root), label, "restore");
    };
    Tree empty;
    check(empty);
    Tree one({-100});
    check(one);
    Tree sample({7, 3, std::nullopt, 1});
    check(sample);
    Tree sides({5, 1, 1, 10, 20});
    check(sides);
    for (int trial = 0; trial < 300; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 100), -100, 100);
        check(tree);
    }
    return t.finish();
}
