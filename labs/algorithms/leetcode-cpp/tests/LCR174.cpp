#include "../common/tree.hpp"
#include "../submit/LCR174.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include "../common/bst.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree, int index, int expected) {
        const auto before = shape(tree.root);
        t.eq(Solution().findTargetNode(tree.root, index), expected,
             before + " cnt=" + show(index));
        t.eq(shape(tree.root), before, "input changed");
    };
    Tree one({0});
    check(one, 1, 0);
    Tree demo({5, 3, 10, std::nullopt, std::nullopt, 6});
    check(demo, 1, 10);
    check(demo, 2, 6);
    check(demo, 3, 5);
    check(demo, 4, 3);
    Tree deep;
    rightChain(deep, 50000);
    check(deep, 1, 49999);
    check(deep, 50000, 0);
    for (int trial = 0; trial < 230; ++trial) {
        Tree tree;
        auto values = makeSearchTree(tree, t, t.number(1, 75), 20000);
        std::reverse(values.begin(), values.end());
        for (int cnt = 1; cnt <= static_cast<int>(values.size()); ++cnt)
            check(tree, cnt, values[cnt - 1]);
    }
    return t.finish();
}
