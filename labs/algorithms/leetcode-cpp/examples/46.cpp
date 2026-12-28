#include "../submit/46.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{1, 2, 3};
    for (const auto& order : Solution().permute(nums)) {
        for (int value : order)
            std::cout << value;
        std::cout << '\n';
    }
}
