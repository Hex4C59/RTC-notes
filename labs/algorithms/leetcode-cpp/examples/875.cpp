#include "../submit/875.hpp"
#include <iostream>

int main() {

    std::vector<int> piles{4, 8, 9};
    std::cout << Solution().minEatingSpeed(piles, 6) << '\n';
}
