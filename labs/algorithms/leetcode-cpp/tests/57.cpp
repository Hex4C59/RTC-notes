#include "../submit/57.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Ranges = std::vector<std::vector<int>>;
    auto check = [&](Ranges a, std::vector<int> extra) {
        auto all = a;
        all.push_back(extra);
        std::sort(all.begin(), all.end());
        Ranges expected;
        for (auto& range : all) {
            if (expected.empty() || expected.back()[1] < range[0])
                expected.push_back(range);
            else
                expected.back()[1] = std::max(expected.back()[1], range[1]);
        }
        t.eq(Solution().insert(a, extra), expected, show(all));
    };
    check({{0, 1}, {3, 5}, {7, 9}, {12, 13}}, {5, 7});
    check({}, {0, 0});
    check({{0, 9}}, {3, 4});
    check({{0, 1}}, {2, 3});
    check({{5, 7}}, {1, 1});
    check({{0, 9}}, {9, 9});
    Ranges many;
    for (int i = 0; i < 10000; ++i)
        many.push_back({i * 5, i * 5 + 1});
    check(many, {0, 100000});
    for (int trial = 0; trial < 350; ++trial) {
        Ranges a;
        int n = t.number(0, 12), left = 0;
        for (int i = 0; i < n; ++i) {
            int right = left + t.number(0, 5);
            a.push_back({left, right});
            left = right + t.number(1, 6);
        }
        int start = t.number(0, 60);
        check(a, {start, start + t.number(0, 20)});
    }
    return t.finish();
}
