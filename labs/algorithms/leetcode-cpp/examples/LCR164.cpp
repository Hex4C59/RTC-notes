#include "../submit/LCR164.hpp"
#include <iostream>

int main() {

    std::vector<int> password{3, 30, 0, 34};
    std::cout << Solution().crackPassword(password) << '\n';
}
