#include "../submit/134.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> gas, std::vector<int> cost) {
        int n = static_cast<int>(gas.size()), answer = -1;
        for (int start = 0; start < n; ++start) {
            int fuel = 0;
            for (int step = 0; step < n; ++step) {
                int i = (start + step) % n;
                fuel += gas[i] - cost[i];
                if (fuel < 0) break;
            }
            if (fuel >= 0) {
                if (answer != -1) return;
                answer = start;
            }
        }
        t.eq(Solution().canCompleteCircuit(gas, cost), answer,
             show(gas) + " " + show(cost));
    };
    check({3, 1, 1, 5}, {1, 2, 4, 3});
    check({0}, {0});
    check({1}, {2});
    check({0, 3, 2}, {3, 1, 1});
    check({1, 0, 1}, {1, 1, 1});
    std::vector<int> gas(100000, 0), cost(100000, 10000);
    t.eq(Solution().canCompleteCircuit(gas, cost), -1, "all deficit");
    std::fill(gas.begin() + 1, gas.end(), 1);
    cost = gas;
    gas[0] = 10000;
    cost.back() = 10000;
    gas.back() = 0;
    t.eq(Solution().canCompleteCircuit(gas, cost), 0, "full route");
    for (int trial = 0; trial < 720; ++trial) {
        int size = t.number(1, 25);
        auto supply = t.numbers(size, 0, 9);
        auto use = t.numbers(size, 0, 9);
        check(supply, use);
    }
    return t.finish();
}
