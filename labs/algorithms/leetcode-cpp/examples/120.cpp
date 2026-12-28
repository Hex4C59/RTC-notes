#include "../submit/120.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> triangle{{3}, {1, 5}, {9, 8, -4}, {1, 3, 2, 0}};
    std::cout << Solution().minimumTotal(triangle) << '\n';
}
