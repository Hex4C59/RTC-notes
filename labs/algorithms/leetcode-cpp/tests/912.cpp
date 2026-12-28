#include "../submit/912.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        auto input = show(values);
        auto expected = values;
        std::sort(expected.begin(), expected.end());
        auto sorted = Solution().sortArray(values);
        t.eq(sorted, expected, input);
    };
    check({2, 5, 3, 1, 4});
    check({-50000});
    check({4, 2});
    check({1, 3, 5});
    check({4, 4, 4, 4});
    check({2, -1, 2, 0});
    std::vector<int> many;
    for (int i = -25000; i < 25000; ++i)
        many.push_back(i);
    check(many);
    std::reverse(many.begin(), many.end());
    check(many);
    check(std::vector<int>(50000, 50000));
    check(t.numbers(50000, -50000, 50000));
    for (int trial = 0; trial < 530; ++trial)
        check(t.numbers(t.number(1, 200), -20, 20));

    return t.finish();
}
