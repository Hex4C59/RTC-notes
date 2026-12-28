#include "../submit/15.hpp"
#include <iostream>

int main() {

    std::vector<int> numbers{-1, 0, 1, 2, -1};
    for (const auto& triple : Solution().threeSum(numbers))
        std::cout << triple[0] << ' ' << triple[1] << ' ' << triple[2] << '\n';
}
