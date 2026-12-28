#include "../submit/994.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> grid{{2, 1, 1, 1, 2}};
    std::cout << Solution().orangesRotting(grid) << '\n';
}
