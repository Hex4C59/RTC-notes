#include "../submit/118.hpp"
#include <iostream>

int main() {

    for (const auto& row : Solution().generate(5)) {
        for (std::size_t i = 0; i < row.size(); ++i) {
            if (i) std::cout << ' ';
            std::cout << row[i];
        }
        std::cout << '\n';
    }
}
