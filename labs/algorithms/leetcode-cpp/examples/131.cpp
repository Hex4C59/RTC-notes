#include "../submit/131.hpp"
#include <iostream>

int main() {

    for (const auto& parts : Solution().partition("abb")) {
        for (std::size_t i = 0; i < parts.size(); ++i) {
            if (i) std::cout << '|';
            std::cout << parts[i];
        }
        std::cout << '\n';
    }
}
