#include "../submit/27.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{3, 1, 3, 2};
    int kept = Solution().removeElement(nums, 3);
    std::cout << kept << '\n';
    for (int i = 0; i < kept; ++i)
        std::cout << nums[i] << '\n';
}
