#include "../submit/74.hpp"
#include <iostream>

int main() {
    std::vector<std::vector<int>> matrix{{1, 2, 4}, {6, 9, 12}};
    std::cout << std::boolalpha << Solution().searchMatrix(matrix, 9) << '\n';
}
