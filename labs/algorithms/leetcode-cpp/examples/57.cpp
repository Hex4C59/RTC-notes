#include "../submit/57.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> existing{{0, 1}, {3, 5}, {7, 9}, {12, 13}};
    std::vector<int> added{5, 7};
    for (auto& range : Solution().insert(existing, added))
        std::cout << range[0] << ' ' << range[1] << '\n';
}
