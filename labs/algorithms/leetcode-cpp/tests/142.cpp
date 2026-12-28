#include "../common/list.hpp"
#include "../submit/142.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values, int entry) {
        Chain list(values);
        ListNode* expected = entry < 0 ? nullptr : list.nodes.at(entry);
        if (expected) list.nodes.back()->next = expected;
        auto label = show(values) + " pos=" + show(entry);
        t.require(Solution().detectCycle(list.head()) == expected, label);
        for (std::size_t i = 0; i < values.size(); ++i) {
            auto* next = i + 1 == values.size() ? expected : list.nodes[i + 1];
            t.require(list.nodes[i]->next == next && list.nodes[i]->val == values[i],
                      label + " unchanged " + show(i));
        }
    };
    check({6, 4, 8, 2}, 1);
    check({}, -1);
    check({1}, 0);
    check({1}, -1);
    check({2, 2, 2}, -1);
    check({1, 2}, 0);
    check(std::vector<int>(10000, -100000), 9999);
    for (int i = 0; i < 360; ++i) {
        auto a = t.numbers(t.number(0, 48), -3, 3);
        check(a, t.number(-1, static_cast<int>(a.size()) - 1));
    }
    return t.finish();
}
