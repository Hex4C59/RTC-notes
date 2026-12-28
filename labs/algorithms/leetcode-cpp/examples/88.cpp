#include "../submit/88.hpp"
#include <iostream>

int main() {

    std::vector<int> nums1{2, 5, 0, 0};
    std::vector<int> nums2{1, 4};
    Solution().merge(nums1, 2, nums2, 2);
    for (int value : nums1)
        std::cout << value << '\n';
}
