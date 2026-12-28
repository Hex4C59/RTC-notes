#include "../submit/33.hpp"
#include <iostream>

int main() {
    std::vector<int> numbers{6, 8, 9, 1, 3, 5};
    std::cout << Solution().search(numbers, 3) << '\n';
}
