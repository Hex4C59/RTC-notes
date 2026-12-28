#include "../submit/312.hpp"
#include <iostream>

int main() {
    std::vector<int> values{3, 2, 5, 4};
    std::cout << std::boolalpha << Solution().maxCoins(values) << '\n';
}
