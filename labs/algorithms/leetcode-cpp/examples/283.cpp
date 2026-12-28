#include "../submit/283.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{0, 4, 0, -2};
    Solution().moveZeroes(nums);
    for (int value : nums)
        std::cout << value << '\n';
}
