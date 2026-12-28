#include "../submit/167.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int target) {
        std::vector<int> answer;
        for (int i = 0; i < static_cast<int>(a.size()); ++i) {
            for (int j = i + 1; j < static_cast<int>(a.size()); ++j) {
                if (a[i] + a[j] != target) continue;
                if (!answer.empty()) return;
                answer = {i + 1, j + 1};
            }
        }
        if (!answer.empty())
            t.eq(Solution().twoSum(a, target), answer, show(a) + " target=" + show(target));
    };
    check({1, 2, 4, 8, 10}, 6);
    check({3, 3}, 6);
    check({-3, 0, 2}, -1);
    check({-1000, 0}, -1000);
    std::vector<int> many(30000, 500);
    many[0] = -1000;
    many[1] = -1;
    many[29999] = 1000;
    t.eq(Solution().twoSum(many, 0), std::vector<int>{1, 30000}, "unique extremes");
    for (int trial = 0; trial < 600; ++trial) {
        auto a = t.numbers(t.number(2, 30), -100, 100);
        std::sort(a.begin(), a.end());
        int i = t.number(0, static_cast<int>(a.size()) - 2),
            j = t.number(i + 1, static_cast<int>(a.size()) - 1);
        check(a, a[i] + a[j]);
    }
    return t.finish();
}
