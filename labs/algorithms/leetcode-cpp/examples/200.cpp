#include "../submit/200.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<char>> grid{{'1', '1', '0'}, {'0', '1', '0'}, {'1', '0', '1'}};
    std::cout << Solution().numIslands(grid) << '\n';
}
