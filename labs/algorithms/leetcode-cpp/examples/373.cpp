#include "../submit/373.hpp"
#include <iostream>

int main() {
    std::vector<int> a{1, 4}, b{2, 3, 8};
    for (const auto& pair : Solution().kSmallestPairs(a, b, 4))
        std::cout << pair[0] << ' ' << pair[1] << '\n';
}
