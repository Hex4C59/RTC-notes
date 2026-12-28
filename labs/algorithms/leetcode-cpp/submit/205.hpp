#include <array>
#include <string>

class Solution {
public:
    bool isIsomorphic(std::string s, std::string t) {

        std::array<int, 128> lastS{};
        std::array<int, 128> lastT{};
        for (int i = 0; i < static_cast<int>(s.size()); ++i) {
            unsigned char a = s[i];
            unsigned char b = t[i];
            if (lastS[a] != lastT[b]) return false;
            lastS[a] = i + 1;
            lastT[b] = i + 1;
        }
        return true;
    }
};
