#include "../submit/51.hpp"
#include <iostream>

int main() {

    for (const auto& board : Solution().solveNQueens(4)) {
        for (const auto& row : board)
            std::cout << row << '\n';
        std::cout << "----\n";
    }
}
