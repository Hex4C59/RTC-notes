#include "../submit/909.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> board{{1, 9, -1}, {1, 1, 1}, {-1, 8, 1}};
    std::cout << Solution().snakesAndLadders(board) << '\n';
}
