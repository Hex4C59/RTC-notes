#include "../submit/77.hpp"
#include <iostream>

int main() {

    for (const auto& path : Solution().combine(3, 2)) {
        std::cout << '[';
        for (std::size_t i = 0; i < path.size(); ++i) {
            if (i) std::cout << ',';
            std::cout << path[i];
        }
        std::cout << "]\n";
    }
}
