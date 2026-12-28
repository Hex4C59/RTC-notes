#include "../common/list.hpp"
#include "../submit/61.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int k) {
        auto label = show(a) + " k=" + show(k);
        Chain chain(a);
        auto expected = chain.nodes;
        auto* result = Solution().rotateRight(chain.head(), k);
        if (!a.empty()) {
            auto shift = k % static_cast<int>(a.size());
            std::rotate(a.begin(), a.end() - shift, a.end());
            std::rotate(expected.begin(), expected.end() - shift, expected.end());
        }
        expectNodes(t, result, expected, a, label);
    };
    check({1, 2, 3, 4, 5}, 2);
    check({}, 9);
    check({2}, 2000000000);
    check({2, 3}, 2);
    check({1, 2, 3}, 0);
    check({4, 5, 6}, 2000000000);
    check(std::vector<int>(500, -100), 1999999999);
    for (int i = 0; i < 350; ++i) {
        auto a = t.numbers(t.number(0, 40), -100, 100);
        check(a, t.number(0, 2000000000));
    }
    return t.finish();
}
