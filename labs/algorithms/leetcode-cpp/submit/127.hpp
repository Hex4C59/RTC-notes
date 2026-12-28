#include <queue>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>

class Solution {
public:
    int ladderLength(std::string beginWord, std::string endWord,
                     std::vector<std::string>& wordList) {
        std::unordered_set<std::string> unused(wordList.begin(), wordList.end());
        if (unused.count(endWord) == 0) return 0;
        unused.erase(beginWord);
        std::queue<std::pair<std::string, int>> pending;
        pending.emplace(beginWord, 1);
        while (!pending.empty()) {
            auto [word, length] = pending.front();
            pending.pop();
            if (word == endWord) return length;
            for (std::size_t i = 0; i < word.size(); ++i) {
                char original = word[i];
                for (char letter = 'a'; letter <= 'z'; ++letter) {
                    if (letter == original) continue;
                    word[i] = letter;
                    if (unused.erase(word) != 0) pending.emplace(word, length + 1);
                }
                word[i] = original;
            }
        }
        return 0;
    }
};
