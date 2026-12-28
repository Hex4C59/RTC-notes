#include <algorithm>
#include <array>
#include <string>

class Solution {
public:
    int dismantlingAction(std::string arr) {
        std::array<int, 256> count{};
        int left = 0;
        int best = 0;
        for (int right = 0; right < static_cast<int>(arr.size()); ++right) {
            unsigned char incoming = static_cast<unsigned char>(arr[right]);
            ++count[incoming];
            while (count[incoming] > 1) {
                unsigned char outgoing = static_cast<unsigned char>(arr[left]);
                --count[outgoing];
                ++left;
            }
            best = std::max(best, right - left + 1);
        }
        return best;
    }
};
