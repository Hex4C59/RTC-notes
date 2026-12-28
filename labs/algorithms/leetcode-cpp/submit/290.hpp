#include <sstream>
#include <string>
#include <unordered_map>

class Solution {
public:
    bool wordPattern(std::string pattern, std::string s) {

        std::istringstream input(s);
        std::unordered_map<char, std::string> byLetter;
        std::unordered_map<std::string, char> byWord;
        std::string word;
        for (char letter : pattern) {
            if (!(input >> word)) return false;
            if (byLetter.count(letter) && byLetter.at(letter) != word) return false;
            if (byWord.count(word) && byWord.at(word) != letter) return false;
            byLetter[letter] = word;
            byWord[word] = letter;
        }
        return !(input >> word);
    }
};
