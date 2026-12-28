#include "../submit/73.hpp"
#include <iostream>

int main() {
    std::vector<std::vector<int>> grid{{1, 2, 3}, {4, 0, 6}, {7, 8, 9}};
    Solution().setZeroes(grid);
    for (const auto& row : grid) {
        for (std::size_t col = 0; col < row.size(); ++col) {
            if (col > 0) std::cout << ' ';
            std::cout << row[col];
        }
        std::cout << '\n';
    }
}
