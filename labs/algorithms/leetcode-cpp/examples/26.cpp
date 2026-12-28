#include "../submit/26.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{1, 1, 3, 3, 5};
    int kept = Solution().removeDuplicates(nums);
    std::cout << kept << '\n';
    for (int i = 0; i < kept; ++i)
        std::cout << nums[i] << '\n';
}
