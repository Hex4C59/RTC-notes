#include "../submit/189.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{1, 2, 3, 4, 5};
    Solution().rotate(nums, 2);
    for (int x : nums)
        std::cout << x << '\n';
}
