#include "../submit/347.hpp"
#include <iostream>

int main() {
    std::vector<int> a{-1, 3, 3, 5, -1, -1};
    for (int value : Solution().topKFrequent(a, 2))
        std::cout << value << '\n';
}
