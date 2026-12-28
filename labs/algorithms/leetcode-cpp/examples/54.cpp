#include "../submit/54.hpp"
#include <iostream>

int main() {
    std::vector<std::vector<int>> matrix{{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
    for (int value : Solution().spiralOrder(matrix))
        std::cout << value << '\n';
}
