#include "../submit/289.hpp"
#include <iostream>

int main() {
    std::vector<std::vector<int>> grid{{0, 0, 0}, {1, 1, 1}, {0, 0, 0}};
    Solution().gameOfLife(grid);
    for (const auto& row : grid) {
        for (std::size_t col = 0; col < row.size(); ++col) {
            if (col > 0) std::cout << ' ';
            std::cout << row[col];
        }
        std::cout << '\n';
    }
}
