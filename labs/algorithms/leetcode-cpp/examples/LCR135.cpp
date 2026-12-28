#include "../submit/LCR135.hpp"
#include <iostream>

int main() {

    for (int value : Solution().countNumbers(1))
        std::cout << value << '\n';
}
