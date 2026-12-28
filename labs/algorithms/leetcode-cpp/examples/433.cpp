#include "../submit/433.hpp"
#include <iostream>

int main() {

    std::vector<std::string> allowed{"CAAAAAAA", "CCAAAAAA", "AAAAAAAT"};
    std::cout << Solution().minMutation("AAAAAAAA", "CCAAAAAA", allowed) << '\n';
}
