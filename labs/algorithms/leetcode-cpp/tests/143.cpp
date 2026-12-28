#include "../common/list.hpp"
#include "../submit/143.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::vector<int>& values) {
        Chain chain(values);
        std::vector<ListNode*> expected;
        std::vector<int> saved;
        for (std::size_t index = 0; index < values.size(); ++index) {
            std::size_t src = index % 2 == 0 ? index / 2 : values.size() - 1 - index / 2;
            expected.push_back(chain.nodes[src]);
            saved.push_back(values[src]);
        }
        Solution().reorderList(chain.head());
        expectNodes(t, chain.head(), expected, saved, show(values));
    };
    check({1});
    check({1, 2});
    check({1, 2, 3});
    check({1, 2, 3, 4});
    check({1, 2, 3, 4, 5});
    check({3, 3, 3, 3});
    check(std::vector<int>(50000, 1000));
    for (int trial = 0; trial < 375; ++trial)
        check(t.numbers(t.number(1, 90), 1, 9));

    return t.finish();
}
