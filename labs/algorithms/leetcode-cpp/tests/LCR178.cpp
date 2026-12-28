#include "../submit/LCR178.hpp"
#include "../common/check.hpp"
#include <unordered_map>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values, int expected) {
        t.eq(Solution().trainingPlan(values), expected, show(values));
    };
    check({5, 7, 5, 5}, 7);
    check({12, 1, 6, 12, 6, 12, 6}, 1);
    check({1}, 1);
    for (int trial = 0; trial < 450; ++trial) {
        int groups = t.number(1, 30), single = 100000 + trial;
        std::vector<int> values{single};
        for (int i = 0; i < groups; ++i) {
            int v = i + 1;
            for (int j = 0; j < 3; ++j)
                values.push_back(v);
        }
        std::shuffle(values.begin(), values.end(), std::mt19937(trial + 44));
        check(values, single);
    }
    return t.finish();
}
