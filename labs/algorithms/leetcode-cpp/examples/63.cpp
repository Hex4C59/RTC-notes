#include "../submit/63.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> grid{{0, 1, 0}, {0, 0, 0}, {0, 0, 0}};
    std::cout << Solution().uniquePathsWithObstacles(grid) << '\n';
}
