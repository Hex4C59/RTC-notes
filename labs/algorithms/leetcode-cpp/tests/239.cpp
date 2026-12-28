#include "../submit/239.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int k) {
        std::vector<int> expected;
        for (int i = k; i <= static_cast<int>(a.size()); ++i)
            expected.push_back(*std::max_element(a.begin() + i - k, a.begin() + i));
        t.eq(Solution().maxSlidingWindow(a, k), expected, show(a) + " k=" + show(k));
    };
    check({4, 2, 3, 1, 5}, 3);
    check({7}, 1);
    check({7, 7, 5}, 2);
    check({3, 2, 1}, 3);
    check({-1, -8, -2}, 2);
    check(std::vector<int>(100000, -10000), 100000);
    for (int trial = 0; trial < 500; ++trial) {
        auto a = t.numbers(t.number(1, 50), -10, 10);
        check(a, t.number(1, static_cast<int>(a.size())));
    }
    return t.finish();
}
