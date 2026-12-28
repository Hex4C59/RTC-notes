#include "../common/tree.hpp"
#include "../submit/230.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include "../common/bst.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree, int k, int expected) {
        auto input = shape(tree.root);
        t.eq(Solution().kthSmallest(tree.root, k), expected, input + " k=" + show(k));
        t.eq(shape(tree.root), input, "input changed");
    };
    Tree demo({6, 2, 9, std::nullopt, 5});
    check(demo, 2, 5);
    check(demo, 1, 2);
    check(demo, 4, 9);
    Tree only({0});
    check(only, 1, 0);
    Tree chain;
    rightChain(chain, 10000);
    check(chain, 10000, 9999);
    for (int trial = 0; trial < 220; ++trial) {
        Tree tree;
        int n = t.number(1, 65);
        auto values = makeSearchTree(tree, t, n, 10000);
        for (int k = 1; k <= n; ++k)
            check(tree, k, values[k - 1]);
    }
    return t.finish();
}
