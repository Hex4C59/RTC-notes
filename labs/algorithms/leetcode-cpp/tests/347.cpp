#include "../submit/347.hpp"
#include "../common/check.hpp"
#include <map>
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, int k) {
        std::map<int, int> counts;
        for (int x : a)
            ++counts[x];
        std::vector<std::pair<int, int>> ranking;
        for (auto item : counts)
            ranking.emplace_back(item.second, item.first);
        std::sort(ranking.rbegin(), ranking.rend());
        if (k < static_cast<int>(ranking.size()) &&
            ranking[k - 1].first == ranking[k].first)
            return;
        std::vector<int> expected;
        for (int i = 0; i < k; ++i)
            expected.push_back(ranking[i].second);
        auto label = show(a) + " k=" + show(k);
        auto actual = Solution().topKFrequent(a, k);
        std::sort(actual.begin(), actual.end());
        std::sort(expected.begin(), expected.end());
        t.eq(actual, expected, label);
    };
    check({-1, 3, 3, 5, -1, -1}, 2);
    check({0}, 1);
    check({1, 1, 2, 2, 3}, 2);
    check({-10000, 10000, 10000}, 1);
    check(std::vector<int>(100000, 7), 1);
    for (int i = 0; i < 420; ++i) {
        auto a = t.numbers(t.number(1, 70), -8, 8);
        std::set<int> keys(a.begin(), a.end());
        check(a, t.number(1, static_cast<int>(keys.size())));
    }
    return t.finish();
}
