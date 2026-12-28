#include "../submit/80.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{1, 1, 1, 2, 2, 3};
    int count = Solution().removeDuplicates(nums);
    std::cout << count << '\n';
    for (int i = 0; i < count; ++i)
        std::cout << nums[i] << '\n';
}
