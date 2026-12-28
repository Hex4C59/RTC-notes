#include "../submit/17.hpp"
#include <iostream>

int main() {

    for (const auto& word : Solution().letterCombinations("24"))
        std::cout << word << '\n';
}
