#include "../common/tree.hpp"
#include "../submit/530.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include "../common/bst.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree, int expected) {
        auto input = shape(tree.root);
        t.eq(Solution().getMinimumDifference(tree.root), expected, input);
        t.eq(shape(tree.root), input, "input changed");
    };
    Tree demo({6, 2, 9, std::nullopt, 5});
    check(demo, 1);
    Tree pair({0, std::nullopt, 100000});
    check(pair, 100000);
    Tree second({70, 10, 100, 0, 32});
    check(second, 10);
    Tree deep;
    rightChain(deep, 10000);
    check(deep, 1);
    for (int trial = 0; trial < 290; ++trial) {
        Tree tree;
        int n = t.number(2, 66);
        makeSearchTree(tree, t, n, 100000);
        int best = 100001;
        for (auto* a : tree.nodes)
            for (auto* b : tree.nodes)
                if (a != b) best = std::min(best, std::abs(a->val - b->val));
        check(tree, best);
    }
    return t.finish();
}
