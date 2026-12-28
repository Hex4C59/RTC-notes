#include <vector>

class Solution {
public:
    int canCompleteCircuit(std::vector<int>& gas, std::vector<int>& cost) {

        int start = 0;
        int tank = 0;
        int total = 0;
        for (int i = 0; i < static_cast<int>(gas.size()); ++i) {
            int change = gas[i] - cost[i];
            total += change;
            tank += change;
            if (tank < 0) {
                start = i + 1;
                tank = 0;
            }
        }
        if (total < 0) return -1;
        return start;
    }
};
