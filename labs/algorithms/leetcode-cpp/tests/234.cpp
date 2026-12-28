#include "../common/list.hpp"
#include "../submit/234.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        Chain list(values);
        auto other = values;
        std::reverse(other.begin(), other.end());
        t.eq(Solution().isPalindrome(list.head()), values == other, show(values));
        expectNodes(t, list.head(), list.nodes, values, show(values) + " restored");
    };
    check({1, 2, 2, 1});
    check({1, 2, 3, 2, 1});
    check({0});
    check({1, 2});
    check({1, 2, 3, 4});
    check(std::vector<int>(100000, 7));
    for (int i = 0; i < 300; ++i) {
        auto a = t.numbers(t.number(1, 32), 0, 9);
        check(a);
        auto rev = a;
        std::reverse(rev.begin(), rev.end());
        if (i % 2 == 0) a.push_back(t.number(0, 9));
        a.insert(a.end(), rev.begin(), rev.end());
        check(a);
    }
    return t.finish();
}
