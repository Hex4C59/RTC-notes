#include "../submit/212.hpp"
#include <iostream>
#include <algorithm>

int main() {

    std::vector<std::vector<char>> board{{'a', 'b'}};
    std::vector<std::string> words{"a", "ab", "aba", "ba"};
    auto result = Solution().findWords(board, words);
    std::sort(result.begin(), result.end());
    for (const auto& word : result)
        std::cout << word << '\n';
}
