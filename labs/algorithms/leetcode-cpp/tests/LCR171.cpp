#include "../common/list.hpp"
#include "../submit/LCR171.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> a, std::vector<int> b, std::vector<int> shared) {
        Chain first(a), second(b), common(shared);
        if (first.head()) first.nodes.back()->next = common.head();
        if (second.head()) second.nodes.back()->next = common.head();
        ListNode* startA = first.head() ? first.head() : common.head();
        ListNode* startB = second.head() ? second.head() : common.head();
        auto label = show(a) + " / " + show(b) + " tail=" + show(shared);
        auto expectedA = first.nodes, expectedB = second.nodes;
        expectedA.insert(expectedA.end(), common.nodes.begin(), common.nodes.end());
        expectedB.insert(expectedB.end(), common.nodes.begin(), common.nodes.end());
        a.insert(a.end(), shared.begin(), shared.end());
        b.insert(b.end(), shared.begin(), shared.end());
        t.require(Solution().getIntersectionNode(startA, startB) == common.head(),
                  label + " shared address");
        expectNodes(t, startA, expectedA, a, label + " A");
        expectNodes(t, startB, expectedB, b, label + " B");
    };
    check({1, 2}, {2}, {7, 9});
    check({5}, {5}, {});
    check({}, {}, {});
    check({1}, {}, {});
    check({}, {}, {4});
    check({1}, {}, {5, 8});
    check(std::vector<int>(29999, 1), std::vector<int>(20000, 1), {100000});
    for (int i = 0; i < 230; ++i) {
        auto tail = t.numbers(t.number(0, 8), 1, 6);
        int minSize = tail.empty() ? 1 : 0;
        auto a = t.numbers(t.number(minSize, 10), 1, 5);
        auto b = t.numbers(t.number(minSize, 10), 1, 5);
        check(a, b, tail);
    }
    return t.finish();
}
