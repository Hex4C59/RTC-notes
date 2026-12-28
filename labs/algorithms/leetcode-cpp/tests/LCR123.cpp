#include "../common/list.hpp"
#include "../submit/LCR123.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::vector<int>& input) {
        Chain chain(input);
        auto result = Solution().reverseBookList(chain.head());
        auto label = show(input);
        t.eq(result, std::vector<int>(input.rbegin(), input.rend()), label);
        expectNodes(t, chain.head(), chain.nodes, input, label);
    };
    check({});
    check({6});
    check({4, 3, 8});
    check({2, 1, 1, 2});
    check({3, 4});
    std::vector<int> large(10000);
    for (int i = 0; i < 10000; ++i)
        large[i] = i + 1;
    check(large);
    for (int trial = 0; trial < 260; ++trial)
        check(t.numbers(t.number(0, 65), 1, 100));
    return t.finish();
}
