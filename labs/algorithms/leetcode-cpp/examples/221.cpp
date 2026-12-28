#include "../submit/221.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<char>> matrix{
        {'0', '1', '1'}, {'1', '1', '1'}, {'0', '1', '1'}};
    std::cout << Solution().maximalSquare(matrix) << '\n';
}
