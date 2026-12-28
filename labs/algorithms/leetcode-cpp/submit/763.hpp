#include <algorithm>
#include <array>
#include <string>
#include <vector>

class Solution {
public:
    std::vector<int> partitionLabels(std::string s) {

        std::array<int, 26> last{};
        for (int i = 0; i < static_cast<int>(s.size()); ++i) {
            last[s[i] - 'a'] = i;
        }
        int start = 0;
        int end = 0;
        std::vector<int> lengths;
        for (int i = 0; i < static_cast<int>(s.size()); ++i) {
            end = std::max(end, last[s[i] - 'a']);
            if (i == end) {
                lengths.push_back(i - start + 1);
                start = i + 1;
            }
        }
        return lengths;
    }
};
