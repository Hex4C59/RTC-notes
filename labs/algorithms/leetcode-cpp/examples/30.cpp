#include "../submit/30.hpp"
#include <iostream>

int main() {

    std::vector<std::string> words{"ab", "cd"};
    for (int start : Solution().findSubstring("xabcdcdab", words))
        std::cout << start << '\n';
}
