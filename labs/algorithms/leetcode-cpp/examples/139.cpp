#include "../submit/139.hpp"
#include <iostream>

int main() {

    std::vector<std::string> dict{"a", "ab", "bc"};
    std::cout << std::boolalpha << Solution().wordBreak("abc", dict) << '\n';
}
