#include "../submit/LCR159.hpp"
#include <iostream>

int main() {

    std::vector<int> stock{7, 3, 5, 2, 5, 1};
    for (int amount : Solution().inventoryManagement(stock, 3))
        std::cout << amount << '\n';
}
