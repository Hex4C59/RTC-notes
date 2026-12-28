#include "../submit/215.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{4, 2, 4, 5, 1};
    std::cout << Solution().findKthLargest(nums, 3) << '\n';
}
