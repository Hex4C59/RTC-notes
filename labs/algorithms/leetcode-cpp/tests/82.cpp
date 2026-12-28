#include "../common/list.hpp"
#include "../submit/82.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"
#include <map>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a) {
        Chain chain(a);
        std::map<int, int> freq;
        for (int value : a)
            ++freq[value];
        std::vector<ListNode*> expected;
        std::vector<int> values;
        for (std::size_t i = 0; i < a.size(); ++i)
            if (freq[a[i]] == 1) {
                expected.push_back(chain.nodes[i]);
                values.push_back(a[i]);
            }
        auto* result = Solution().deleteDuplicates(chain.head());
        expectNodes(t, result, expected, values, show(a));
    };
    check({1, 1, 2, 3, 3, 4});
    check({});
    check({1});
    check({2, 2});
    check({-1, 0, 0, 0});
    check({1, 1, 2, 2, 3});
    check(std::vector<int>(300, -100));
    for (int i = 0; i < 350; ++i) {
        auto a = t.numbers(t.number(0, 48), -8, 8);
        std::sort(a.begin(), a.end());
        check(a);
    }
    return t.finish();
}
