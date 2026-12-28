#include "../submit/134.hpp"
#include <iostream>

int main() {

    std::vector<int> gas{3, 1, 1, 5};
    std::vector<int> cost{1, 2, 4, 3};
    std::cout << Solution().canCompleteCircuit(gas, cost) << '\n';
}
