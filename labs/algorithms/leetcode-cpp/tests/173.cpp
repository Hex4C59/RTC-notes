#include "../common/tree.hpp"
#include "../submit/173.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include "../common/bst.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree, const std::vector<int>& values) {
        auto input = shape(tree.root);
        BSTIterator a(tree.root), b(tree.root);
        for (int value : values) {
            t.require(a.hasNext(), input);
            t.require(a.hasNext(), input + " repeated hasNext");
            t.eq(a.next(), value, input);
        }
        t.require(!a.hasNext(), input + " exhausted");
        t.eq(b.next(), values.front(), input + " second iterator");
        t.eq(shape(tree.root), input, "input changed");
    };
    Tree demo({6, 2, 9, std::nullopt, 5});
    check(demo, {2, 5, 6, 9});
    Tree one({0});
    check(one, {0});
    Tree nested({3, 1, 10, std::nullopt, std::nullopt, 7, 11, 6, 9});
    check(nested, {1, 3, 6, 7, 9, 10, 11});
    Tree deep;
    for (int i = 0; i < 100000; ++i) {
        auto* node = deep.node(i);
        node->left = deep.root;
        deep.root = node;
    }
    BSTIterator iter(deep.root);
    for (int i = 0; i < 100000; ++i)
        t.eq(iter.next(), i, "chain position=" + show(i));
    for (int trial = 0; trial < 280; ++trial) {
        Tree tree;
        auto values = makeSearchTree(tree, t, t.number(1, 70), 1000000);
        check(tree, values);
    }
    return t.finish();
}
