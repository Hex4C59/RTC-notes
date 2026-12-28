#include "../common/tree.hpp"
#include "../submit/222.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int count) {
        Tree tree(std::vector<std::optional<int>>(count, 0));
        auto input = shape(tree.root);
        t.eq(Solution().countNodes(tree.root), count, "size " + show(count));
        t.eq(shape(tree.root), input, "input changed");
    };
    for (int n = 0; n <= 240; ++n)
        check(n);
    for (int n : {1023, 1024, 1025, 32767, 32768, 32769, 50000})
        check(n);
    for (int trial = 0; trial < 100; ++trial)
        check(t.number(241, 6000));
    return t.finish();
}
