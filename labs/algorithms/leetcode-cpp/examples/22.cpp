#include "../submit/22.hpp"
#include <iostream>

int main() {

    for (const auto& text : Solution().generateParenthesis(2))
        std::cout << text << '\n';
}
