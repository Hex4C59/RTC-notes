#include "../common/list.hpp"
#include "../submit/2.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, std::vector<int> b, std::vector<int> expected) {
        Chain first(a), second(b);
        std::unordered_set<ListNode*> input;
        for (auto* p : first.nodes)
            input.insert(p);
        for (auto* p : second.nodes)
            input.insert(p);
        auto label = show(a) + " plus " + show(b);
        auto* result = Solution().addTwoNumbers(first.head(), second.head());
        std::vector<std::unique_ptr<ListNode>> allocated;
        std::unordered_set<ListNode*> seen;
        for (int digit : expected) {
            t.require(result && seen.insert(result).second,
                      label + " missing or repeated node");
            if (!input.count(result)) allocated.emplace_back(result);
            t.eq(result->val, digit, label + " digit " + show(seen.size() - 1));
            result = result->next;
        }
        t.require(!result, label + " too many nodes");
    };
    check({9, 9}, {1}, {0, 0, 1});
    check({0}, {0}, {0});
    check({5}, {5}, {0, 1});
    check({2, 4, 3}, {5, 6, 4}, {7, 0, 8});
    std::vector<int> hundred(100, 9), power(100, 0);
    power.push_back(1);
    check(hundred, {1}, power);
    auto digits = [](long long value) {
        auto text = std::to_string(value);
        std::vector<int> result;
        for (auto i = text.rbegin(); i != text.rend(); ++i)
            result.push_back(*i - '0');
        return result;
    };
    for (int i = 0; i < 420; ++i) {
        long long a = t.number(0, 2147483647), b = t.number(0, 2147483647);
        check(digits(a), digits(b), digits(a + b));
    }
    return t.finish();
}
