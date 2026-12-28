#include "../submit/LCR157.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](std::string input) {
        auto label = show(input);
        auto result = solver.goodsOrder(input);
        std::sort(result.begin(), result.end());
        std::sort(input.begin(), input.end());
        std::vector<std::string> expected;
        do {
            expected.push_back(input);
        } while (std::next_permutation(input.begin(), input.end()));
        t.eq(result, expected, label);
    };
    check("aba");
    check("x");
    check("zzzzzzzz");
    check("ab");
    check("aA2");
    check("abcdefgh");
    for (int trial = 0; trial < 260; ++trial)
        check(t.word(t.number(1, 8), "abac"));
    return t.finish();
}
