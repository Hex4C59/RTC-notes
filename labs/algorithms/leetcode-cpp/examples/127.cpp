#include "../submit/127.hpp"
#include <iostream>

int main() {

    std::vector<std::string> words{"cot", "cog", "dog", "dot"};
    std::cout << Solution().ladderLength("cat", "dog", words) << '\n';
}
