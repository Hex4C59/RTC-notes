#include "../submit/LCR148.hpp"
#include <iostream>

int main() {

    std::vector<int> putIn{1, 2, 3, 4};
    std::vector<int> takeOut{2, 4, 3, 1};
    std::cout << std::boolalpha << Solution().validateBookSequences(putIn, takeOut) << '\n';
}
