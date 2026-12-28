#include "../submit/373.hpp"
#include "../common/check.hpp"
#include <map>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, std::vector<int> b, int k) {
        std::vector<int> sums;
        std::map<std::pair<int, int>, int> available;
        for (int x : a)
            for (int y : b) {
                sums.push_back(x + y);
                ++available[{x, y}];
            }
        std::sort(sums.begin(), sums.end());
        sums.resize(k);
        auto label = show(a) + " " + show(b) + " k=" + show(k);
        auto result = Solution().kSmallestPairs(a, b, k);
        std::vector<int> obtained;
        for (const auto& pair : result) {
            t.require(pair.size() == 2, label + " invalid pair length");
            t.require(--available[{pair[0], pair[1]}] >= 0,
                      label + " extra pair=" + show(pair));
            obtained.push_back(pair[0] + pair[1]);
        }
        std::sort(obtained.begin(), obtained.end());
        t.eq(obtained, sums, label);
    };
    check({1, 4}, {2, 3, 8}, 4);
    check({1, 1, 2}, {1, 2, 3}, 2);
    check({1, 2}, {2, 3}, 2);
    check({-1000000000}, {-1000000000}, 1);
    check({1000000000}, {1000000000}, 1);
    for (int i = 0; i < 340; ++i) {
        auto a = t.numbers(t.number(1, 10), -8, 9);
        auto b = t.numbers(t.number(1, 10), -8, 9);
        std::sort(a.begin(), a.end());
        std::sort(b.begin(), b.end());
        check(a, b, t.number(1, static_cast<int>(a.size() * b.size())));
    }
    std::vector<int> large(100000, 5);
    auto pairs = Solution().kSmallestPairs(large, large, 10000);
    t.eq(pairs, std::vector<std::vector<int>>(10000, {5, 5}), "100000 by 100000");

    return t.finish();
}
