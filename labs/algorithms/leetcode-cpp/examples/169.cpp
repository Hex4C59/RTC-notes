#include "../submit/169.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{3, 1, 2, 2, 3, 2, 2};
    std::cout << Solution().majorityElement(nums) << '\n';
}
