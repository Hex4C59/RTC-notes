#include "../submit/78.hpp"
#include <iostream>

int main() {

    std::vector<int> nums{2, 5};
    for (const auto& path : Solution().subsets(nums)) {
        std::cout << '[';
        for (std::size_t i = 0; i < path.size(); ++i) {
            if (i) std::cout << ',';
            std::cout << path[i];
        }
        std::cout << "]\n";
    }
}
