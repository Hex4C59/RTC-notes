#include "../submit/LCR191.hpp"
#include <iostream>

int main() {

    std::vector<int> values{2, 4, 6, 8, 10};
    for (int value : Solution().statisticalResult(values))
        std::cout << value << '\n';
}
