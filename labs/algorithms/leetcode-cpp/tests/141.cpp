#include "../common/list.hpp"
#include "../submit/141.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::vector<int>& values, int entry) {
        Chain list(values);
        if (entry >= 0) list.nodes.back()->next = list.nodes.at(entry);
        auto label = show(values) + " pos=" + show(entry);
        std::unordered_set<ListNode*> seen;
        auto* cursor = list.head();
        while (cursor && seen.insert(cursor).second)
            cursor = cursor->next;
        t.eq(Solution().hasCycle(list.head()), cursor != nullptr, label);
        for (std::size_t i = 0; i < values.size(); ++i) {
            auto* next = i + 1 < values.size() ? list.nodes[i + 1]
                                               : (entry < 0 ? nullptr : list.nodes[entry]);
            t.require(list.nodes[i]->next == next && list.nodes[i]->val == values[i],
                      label + " list changed");
        }
    };
    check({3, 8, 5, 9}, 1);
    check({}, -1);
    check({6}, -1);
    check({6}, 0);
    check({2, 2, 2}, -1);
    check({0, 0}, 0);
    check(std::vector<int>(10000, 7), 9999);
    for (int trial = 0; trial < 300; ++trial) {
        auto values = t.numbers(t.number(0, 40), -3, 3);
        int entry = t.number(0, 1) ? t.number(-1, static_cast<int>(values.size()) - 1) : -1;
        check(values, entry);
    }
    return t.finish();
}
