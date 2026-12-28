#include "../submit/399.hpp"
#include "../common/check.hpp"
#include <cmath>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Pairs = std::vector<std::vector<std::string>>;
    auto check = [&](Pairs eq, std::vector<double> weights, Pairs query,
                     const std::vector<double>& expected) {
        std::string label = show(eq) + show(weights) + " ? " + show(query);
        auto result = Solution().calcEquation(eq, weights, query);
        t.eq(result.size(), expected.size(), label);
        for (std::size_t i = 0; i < expected.size(); ++i) {
            double error = std::abs(result[i] - expected[i]);
            t.require((expected[i] < 0
                           ? result[i] == -1.0
                           : error <= 1e-9 * std::max(1.0, std::abs(expected[i]))),
                      label + " index=" + show(i) + " wanted=" + show(expected[i]) +
                          " got=" + show(result[i]));
        }
    };
    check({{"m", "n"}, {"n", "p"}}, {4, 2},
          {{"m", "p"}, {"p", "m"}, {"p", "p"}, {"x", "x"}}, {8, 0.125, 1, -1});
    check({{"a", "b"}, {"cc", "d"}}, {0.5, 2}, {{"b", "a"}, {"cc", "a"}, {"d", "x"}},
          {2, -1, -1});
    check({{"a", "b"}, {"a", "c"}, {"b", "c"}}, {2, 6, 3}, {{"c", "a"}, {"b", "c"}},
          {1.0 / 6, 3});
    for (int trial = 0; trial < 240; ++trial) {
        int n = trial == 0 ? 21 : t.number(2, 14);
        auto amount = t.numbers(n, 1, 20);
        auto name = [](int i) { return std::string("v") + std::to_string(i); };
        Pairs equations, queries;
        std::vector<double> values, expected;
        for (int i = 1; i < n; ++i) {
            int parent = trial == 0 ? i - 1 : t.number(0, i - 1);
            equations.push_back({name(parent), name(i)});
            values.push_back(static_cast<double>(amount[parent]) / amount[i]);
        }
        for (int q = 0; q < 20; ++q) {
            int i = t.number(0, n - 1), j = t.number(0, n - 1);
            queries.push_back({name(i), name(j)});
            expected.push_back(static_cast<double>(amount[i]) / amount[j]);
        }
        check(equations, values, queries, expected);
    }
    return t.finish();
}
