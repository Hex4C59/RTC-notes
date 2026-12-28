#include "../submit/560.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{1, -1, 1};
    std::cout << Solution().subarraySum(nums, 1) << '\n';
}
