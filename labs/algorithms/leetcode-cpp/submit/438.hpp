#include <array>
#include <string>
#include <vector>

class Solution {
public:
    std::vector<int> findAnagrams(std::string s, std::string p) {

        std::array<int, 26> need{};
        std::array<int, 26> have{};
        for (char letter : p)
            ++need[letter - 'a'];
        int width = static_cast<int>(p.size());
        std::vector<int> result;
        for (int right = 0; right < static_cast<int>(s.size()); ++right) {
            ++have[s[right] - 'a'];
            int left = right - width + 1;
            if (left > 0) --have[s[left - 1] - 'a'];
            if (left >= 0 && have == need) result.push_back(left);
        }
        return result;
    }
};
