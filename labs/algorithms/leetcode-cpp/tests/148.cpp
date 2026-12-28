#include "../common/list.hpp"
#include "../submit/148.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a) {
        Chain chain(a);
        auto* result = Solution().sortList(chain.head());
        expectMerged(t, result, chain.nodes, a, show(a));
        for (std::size_t i = 0; i < a.size(); ++i)
            t.eq(chain.nodes[i]->val, a[i], "preserve value at " + show(i));
    };
    check({4, 1, 3, 2, 0});
    check({});
    check({1});
    check({2, 1});
    check({2, 2, 1, 1});
    check({-100000, 100000, 0});
    check(t.numbers(50000, -100000, 100000));
    for (int trial = 0; trial < 350; ++trial)
        check(t.numbers(t.number(0, 68), -10, 10));
    return t.finish();
}
