#include "../submit/240.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> values{{1, 4, 8}, {2, 5, 9}, {3, 7, 11}};
    std::cout << std::boolalpha << Solution().searchMatrix(values, 7) << '\n';
}
