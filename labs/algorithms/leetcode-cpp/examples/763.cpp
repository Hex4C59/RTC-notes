#include "../submit/763.hpp"
#include <iostream>

int main() {
    for (int length : Solution().partitionLabels("abaccbdefd"))
        std::cout << length << '\n';
}
