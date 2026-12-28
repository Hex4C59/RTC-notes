#include "../submit/643.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{4, -1, 3, 5, -6};
    std::cout << Solution().findMaxAverage(nums, 3) << '\n';
}
