#include <array>
#include <string>

class Solution {
public:
    bool canConstruct(std::string ransomNote, std::string magazine) {

        std::array<int, 26> left{};
        for (char letter : magazine)
            ++left[letter - 'a'];
        for (char letter : ransomNote) {
            int index = letter - 'a';
            if (left[index] == 0) return false;
            --left[index];
        }
        return true;
    }
};
