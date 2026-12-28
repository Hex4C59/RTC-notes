#include "../submit/LCR139.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> actions) {
        auto expected = actions;
        auto input = show(actions);
        auto result = Solution().trainingPlan(actions);
        bool sawEven = false;
        for (int value : result) {
            if (value % 2 == 0)
                sawEven = true;
            else
                t.require(!sawEven, "odd after even " + input);
        }
        std::sort(expected.begin(), expected.end());
        std::sort(result.begin(), result.end());
        t.eq(result, expected, input);
    };
    check({});
    check({2, 4, 3, 0, 5});
    check({0});
    check({1});
    check({0, 2, 4});
    check({3, 3, 1});
    check({2, 4, 1});
    check({4, 1, 3, 2, 1});
    check(t.numbers(50000, 0, 10000));
    for (int trial = 0; trial < 365; ++trial)
        check(t.numbers(t.number(0, 70), 0, 30));

    return t.finish();
}
