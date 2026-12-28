#include <string>
#include <array>

class Solution {
public:
    bool isAnagram(std::string s, std::string t) {

        if (s.size() != t.size()) return false;
        std::array<int, 26> remaining{};
        for (char letter : s) {
            ++remaining[letter - 'a'];
        }
        for (char letter : t) {
            int index = letter - 'a';
            --remaining[index];
            if (remaining[index] < 0) return false;
        }
        return true;
    }
};
