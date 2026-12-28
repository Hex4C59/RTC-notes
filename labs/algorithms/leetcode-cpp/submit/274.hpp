#include <vector>
#include <algorithm>

class Solution {
public:
    int hIndex(std::vector<int>& citations) {
        int n = static_cast<int>(citations.size());
        std::vector<int> counts(n + 1, 0);
        for (int value : citations) {
            ++counts[std::min(value, n)];
        }
        int papers = 0;
        for (int h = n; h >= 1; --h) {
            papers += counts[h];
            if (papers >= h) return h;
        }
        return 0;
    }
};
