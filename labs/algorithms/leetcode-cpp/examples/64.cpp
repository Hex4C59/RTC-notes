#include "../submit/64.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> grid{{1, 2, 1}, {1, 9, 1}, {8, 1, 1}};
    std::cout << Solution().minPathSum(grid) << '\n';
}
