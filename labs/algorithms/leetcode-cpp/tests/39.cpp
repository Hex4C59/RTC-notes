#include "../submit/39.hpp"
#include "../common/check.hpp"
#include <functional>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](std::vector<int> values, int goal) {
        auto label = show(values) + " target=" + show(goal);
        std::vector<std::vector<int>> expected;
        std::vector<int> chosen;
        std::function<void(int, int)> enumerate = [&](int index, int left) {
            if (index == static_cast<int>(values.size())) {
                if (left == 0) {
                    auto answer = chosen;
                    std::sort(answer.begin(), answer.end());
                    expected.push_back(answer);
                }
                return;
            }
            auto oldSize = chosen.size();
            for (int count = 0; count * values[index] <= left; ++count) {
                if (count > 0) chosen.push_back(values[index]);
                enumerate(index + 1, left - count * values[index]);
            }
            chosen.resize(oldSize);
        };
        enumerate(0, goal);
        t.require(expected.size() < 150, "test out of range " + label);
        auto actual = solver.combinationSum(values, goal);
        for (auto& v : actual)
            std::sort(v.begin(), v.end());
        std::sort(actual.begin(), actual.end());
        std::sort(expected.begin(), expected.end());
        t.eq(actual, expected, label);
    };
    check({3, 2, 5}, 5);
    check({2}, 1);
    check({2}, 4);
    check({2}, 40);
    check({3, 2}, 4);
    check({5, 2}, 4);
    check({11, 3, 2}, 7);
    std::vector<int> large;
    for (int i = 11; i <= 40; ++i)
        large.push_back(i);
    check(large, 12);
    for (int trial = 0; trial < 280; ++trial) {
        auto v = t.numbers(t.number(1, 7), 2, 14);
        std::sort(v.begin(), v.end());
        v.erase(std::unique(v.begin(), v.end()), v.end());
        std::reverse(v.begin(), v.end());
        check(v, t.number(1, 18));
    }
    return t.finish();
}
