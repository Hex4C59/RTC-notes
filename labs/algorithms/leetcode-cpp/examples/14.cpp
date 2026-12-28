#include "../submit/14.hpp"
#include <iostream>

int main() {
    std::vector<std::string> words{"tap", "tag", "tan"};
    std::cout << Solution().longestCommonPrefix(words) << '\n';
}
