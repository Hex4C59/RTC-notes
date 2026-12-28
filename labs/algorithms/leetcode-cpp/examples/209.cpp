#include "../submit/209.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{2, 1, 4, 3};
    std::cout << Solution().minSubArrayLen(7, nums) << '\n';
}
