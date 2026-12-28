#include "../submit/130.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<char>> board{{'X', 'X', 'X', 'X'},
                                         {'X', 'O', 'X', 'X'},
                                         {'X', 'X', 'O', 'X'},
                                         {'X', 'X', 'O', 'X'}};
    Solution().solve(board);
    for (const auto& row : board) {
        for (char cell : row)
            std::cout << cell;
        std::cout << '\n';
    }
}
