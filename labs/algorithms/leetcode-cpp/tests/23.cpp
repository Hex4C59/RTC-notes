#include "../common/list.hpp"
#include "../submit/23.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Lists = std::vector<std::vector<int>>;
    auto check = [&](Lists lists) {
        std::vector<ListNode*> starts, all;
        std::vector<int> values;
        std::vector<Chain> storage;
        for (auto& sequence : lists) {
            std::sort(sequence.begin(), sequence.end());
            storage.emplace_back(sequence);
            auto& list = storage.back();
            starts.push_back(list.head());
            all.insert(all.end(), list.nodes.begin(), list.nodes.end());
            values.insert(values.end(), sequence.begin(), sequence.end());
        }
        auto label = show(lists);
        auto* result = Solution().mergeKLists(starts);
        expectMerged(t, result, all, values, label);
        for (std::size_t i = 0; i < all.size(); ++i)
            t.eq(all[i]->val, values[i], label + " preserved " + show(i));
    };
    check({{1, 4}, {2, 5}, {3}});
    check({});
    check({{}});
    check({{2, 2}, {2}, {}, {-1, 3}});
    check(Lists(10000, {1}));
    check(Lists(20, std::vector<int>(500, -10000)));
    for (int trial = 0; trial < 310; ++trial) {
        Lists lists(t.number(0, 10));
        for (auto& v : lists)
            v = t.numbers(t.number(0, 15), -10, 10);
        check(lists);
    }
    return t.finish();
}
