// Include after list.hpp and check.hpp. Storage never follows next when releasing nodes.
#include <memory>
#include <unordered_set>

class Chain {
    std::vector<std::unique_ptr<ListNode>> owned;

public:
    std::vector<ListNode*> nodes;

    explicit Chain(const std::vector<int>& values) {
        for (int value : values) {
            owned.push_back(std::make_unique<ListNode>(value));
            if (!nodes.empty()) nodes.back()->next = owned.back().get();
            nodes.push_back(owned.back().get());
        }
    }

    ListNode* head() const { return nodes.empty() ? nullptr : nodes.front(); }
};

inline void expectNodes(Checks& test, ListNode* result,
                        const std::vector<ListNode*>& order,
                        const std::vector<int>& values,
                        const std::string& label) {
    test.eq(order.size(), values.size(), label);
    for (std::size_t i = 0; i < order.size(); ++i) {
        test.require(result != nullptr && result == order[i], label + " node=" + show(i));
        test.eq(result->val, values[i], label + " index=" + show(i));
        result = result->next;
    }
    test.require(result == nullptr, label + " tail must end in null");
}

inline void expectMerged(Checks& test, ListNode* result,
                         const std::vector<ListNode*>& all,
                         std::vector<int> values, const std::string& label) {
    std::unordered_set<ListNode*> remaining(all.begin(), all.end());
    std::sort(values.begin(), values.end());
    for (int value : values) {
        test.require(result && remaining.erase(result) == 1, label + " unexpected node");
        test.eq(result->val, value, label);
        result = result->next;
    }
    test.require(!result && remaining.empty(), label + " not a permutation");
}
