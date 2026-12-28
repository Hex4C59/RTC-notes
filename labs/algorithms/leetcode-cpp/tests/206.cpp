#include "../common/list.hpp"
#include "../submit/206.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        Chain list(values);
        auto expected = list.nodes;
        auto label = show(values);
        auto* head = Solution().reverseList(list.head());
        std::reverse(expected.begin(), expected.end());
        std::reverse(values.begin(), values.end());
        expectNodes(t, head, expected, values, label);
        auto* restored = Solution().reverseList(head);
        std::reverse(values.begin(), values.end());
        expectNodes(t, restored, list.nodes, values, label + " reverse twice");
    };
    check({2, 4, 7});
    check({});
    check({5});
    check({8, 8});
    check({-5000, 5000, 0});
    check(std::vector<int>(5000, 1));
    for (int trial = 0; trial < 250; ++trial)
        check(t.numbers(t.number(0, 35), -5, 5));
    return t.finish();
}
