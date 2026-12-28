#include "../submit/322.hpp"
#include <iostream>

int main() {

    std::vector<int> coins{1, 3, 4};
    std::cout << Solution().coinChange(coins, 6) << '\n';
}
