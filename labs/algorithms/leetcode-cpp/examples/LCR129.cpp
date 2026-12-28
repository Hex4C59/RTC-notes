#include "../submit/LCR129.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<char>> grid{{'A', 'B', 'C'}, {'B', 'X', 'Y'}};
    std::cout << std::boolalpha << Solution().wordPuzzle(grid, "ABC") << '\n';
}
