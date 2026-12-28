#include "../submit/219.hpp"
#include <iostream>

int main() {
    std::vector<int> numbers{5, 2, 3, 5, 5};
    std::cout << std::boolalpha << Solution().containsNearbyDuplicate(numbers, 1) << '\n';
}
