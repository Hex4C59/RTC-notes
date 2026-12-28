#include "../submit/LCR179.hpp"
#include <iostream>

int main() {

    std::vector<int> price{2, 5, 6, 9, 14};
    for (int value : Solution().twoSum(price, 11))
        std::cout << value << '\n';
}
