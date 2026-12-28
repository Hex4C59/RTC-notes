#include "../submit/68.hpp"
#include <iostream>

int main() {
    std::vector<std::string> words{"a", "bb", "c", "ddd", "e"};
    for (const auto& line : Solution().fullJustify(words, 9))
        std::cout << '|' << line << "|\n";
}
