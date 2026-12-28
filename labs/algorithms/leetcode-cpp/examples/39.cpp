#include "../submit/39.hpp"
#include <iostream>

int main() {

    std::vector<int> candidates{3, 2, 5};
    for (const auto& path : Solution().combinationSum(candidates, 5)) {
        std::cout << '[';
        for (std::size_t i = 0; i < path.size(); ++i) {
            if (i) std::cout << ',';
            std::cout << path[i];
        }
        std::cout << "]\n";
    }
}
