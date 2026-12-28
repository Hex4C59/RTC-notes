#include "../submit/LCR120.hpp"
#include <iostream>

int main() {

    std::vector<int> files{3, 0, 1, 2, 2};
    std::cout << Solution().findRepeatDocument(files) << '\n';
}
