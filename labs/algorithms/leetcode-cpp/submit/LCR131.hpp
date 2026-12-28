#include <algorithm>
#include <vector>

class Solution {
public:
    int cuttingBamboo(int bamboo_len) {
        std::vector<int> best(bamboo_len + 1, 0);
        for (int length = 2; length <= bamboo_len; ++length) {
            for (int first = 1; first < length; ++first) {
                int rest = length - first;
                int restValue = std::max(rest, best[rest]);
                int candidate = first * restValue;
                best[length] = std::max(best[length], candidate);
            }
        }
        return best[bamboo_len];
    }
};
