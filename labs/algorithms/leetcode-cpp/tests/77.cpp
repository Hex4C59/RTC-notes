#include "../submit/77.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](int n, int k) {
        auto label = "n=" + show(n) + " k=" + show(k);
        std::vector<std::vector<int>> expected;
        std::vector<int> selected(n);
        for (int i = n - k; i < n; ++i)
            selected[i] = 1;
        do {
            std::vector<int> group;
            for (int i = 0; i < n; ++i)
                if (selected[i]) group.push_back(i + 1);
            expected.push_back(group);
        } while (std::next_permutation(selected.begin(), selected.end()));
        auto actual = solver.combine(n, k);
        for (auto& v : actual)
            std::sort(v.begin(), v.end());
        std::sort(actual.begin(), actual.end());
        std::sort(expected.begin(), expected.end());
        t.eq(actual, expected, label);
    };
    for (int n = 1; n <= 11; ++n)
        for (int k = 1; k <= n; ++k)
            check(n, k);
    check(20, 20);
    check(20, 1);
    check(20, 10);
    return t.finish();
}
