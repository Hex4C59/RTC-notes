#include "../submit/188.hpp"
#include <iostream>

int main() {

    std::vector<int> prices{4, 1, 6, 2, 8};
    std::cout << Solution().maxProfit(2, prices) << '\n';
}
