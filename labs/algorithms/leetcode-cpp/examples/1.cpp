#include "../submit/1.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{3, 2, 4};
    auto pair = Solution().twoSum(nums, 6);
    std::cout << pair.at(0) << ' ' << pair.at(1) << '\n';
}
