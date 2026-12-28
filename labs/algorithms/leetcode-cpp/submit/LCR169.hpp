#include <array>
#include <string>

class Solution {
public:
    char dismantlingAction(std::string arr) {
        std::array<int, 26> count{};
        for (char letter : arr) {
            ++count[letter - 'a'];
        }
        for (char letter : arr) {
            if (count[letter - 'a'] == 1) return letter;
        }
        return ' ';
    }
};
