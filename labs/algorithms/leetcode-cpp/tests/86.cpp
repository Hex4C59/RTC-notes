#include "../common/list.hpp"
#include "../submit/86.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int x) {
        Chain chain(a);
        std::vector<int> values;
        std::vector<ListNode*> expected;
        for (int side = 0; side < 2; ++side)
            for (std::size_t i = 0; i < a.size(); ++i)
                if ((a[i] >= x) == (side == 1)) {
                    values.push_back(a[i]);
                    expected.push_back(chain.nodes[i]);
                }
        auto* result = Solution().partition(chain.head(), x);
        expectNodes(t, result, expected, values, show(a) + " x=" + show(x));
    };
    check({4, 1, 3, 2, 5, 2}, 3);
    check({}, 2);
    check({3}, 3);
    check({2, 1}, 2);
    check({1, 2}, 4);
    check({3, 4, 3}, 3);
    check(std::vector<int>(200, 100), -200);
    for (int i = 0; i < 360; ++i) {
        auto a = t.numbers(t.number(0, 50), -9, 9);
        check(a, t.number(-10, 10));
    }
    return t.finish();
}
