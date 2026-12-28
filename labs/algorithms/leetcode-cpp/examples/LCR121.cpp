#include "../submit/LCR121.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> plants{{1, 3, 6}, {2, 5, 8}, {4, 7, 9}};
    std::cout << std::boolalpha << Solution().findTargetIn2DPlants(plants, 5) << '\n';
}
