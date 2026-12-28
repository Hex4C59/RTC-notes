#include "../submit/4.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, std::vector<int> b) {
        auto all = a;
        all.insert(all.end(), b.begin(), b.end());
        std::sort(all.begin(), all.end());
        double expected = (all[(all.size() - 1) / 2] + all[all.size() / 2]) / 2.0;
        auto label = show(a) + " " + show(b);
        t.eq(Solution().findMedianSortedArrays(a, b), expected, label);
    };
    check({1, 2}, {3, 4, 6, 7});
    check({}, {-1});
    check({1, 3}, {2});
    check({1}, {1});
    check({1, 4}, {2, 3});
    check({5, 6}, {1, 2});
    check({8, 9}, {});
    check({-1000000}, {1000000});
    check(std::vector<int>(1000, -1000000), std::vector<int>(1000, 1000000));
    for (int trial = 0; trial < 720; ++trial) {
        auto a = t.numbers(t.number(0, 28), -15, 15);
        auto b = t.numbers(t.number(0, 28), -15, 15);
        if (a.empty() && b.empty()) a.push_back(1);
        std::sort(a.begin(), a.end());
        std::sort(b.begin(), b.end());
        check(a, b);
        check(b, a);
    }
    return t.finish();
}
