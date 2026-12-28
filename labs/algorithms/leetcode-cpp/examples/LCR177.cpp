#include "../submit/LCR177.hpp"
#include <iostream>

int main() {
    std::vector<int> sockets{4, 5, 2, 4, 6, 6};
    for (int value : Solution().sockCollocation(sockets))
        std::cout << value << '\n';
}
