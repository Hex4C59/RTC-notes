#include "../submit/303.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{4, -2, 7, 1};
    NumArray sums(nums);
    std::cout << sums.sumRange(1, 3) << ' ' << sums.sumRange(0, 0) << ' '
              << sums.sumRange(2, 2) << '\n';
}
