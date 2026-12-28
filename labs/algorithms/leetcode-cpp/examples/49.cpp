#include "../submit/49.hpp"
#include <iostream>

int main() {
    std::vector<std::string> words{"tea", "bat", "eat", "tab", "tea"};
    for (const auto& group : Solution().groupAnagrams(words)) {
        for (const auto& word : group)
            std::cout << '[' << word << ']';
        std::cout << '\n';
    }
}
