#include "../submit/79.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<char>> board{{'A', 'B', 'A'}};
    std::cout << std::boolalpha << Solution().exist(board, "BA") << '\n';
}
