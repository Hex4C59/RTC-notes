#include "../common/list.hpp"
#include "../submit/24.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a) {
        Chain chain(a);
        auto label = show(a);
        auto order = chain.nodes;
        for (std::size_t i = 1; i < a.size(); i += 2) {
            std::swap(a[i], a[i - 1]);
            std::swap(order[i], order[i - 1]);
        }
        auto* result = Solution().swapPairs(chain.head());
        expectNodes(t, result, order, a, label);
    };
    check({1, 2, 3, 4, 5});
    check({});
    check({1});
    check({9, 9});
    check(std::vector<int>(100, 100));
    for (int trial = 0; trial < 260; ++trial)
        check(t.numbers(t.number(0, 42), 0, 9));
    return t.finish();
}
