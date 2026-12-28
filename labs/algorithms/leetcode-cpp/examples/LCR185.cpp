#include "../submit/LCR185.hpp"
#include <iostream>
#include <iomanip>

int main() {

    auto result = Solution().statisticsProbability(2);
    std::cout << std::fixed << std::setprecision(6);
    for (double p : result)
        std::cout << p << '\n';
}
