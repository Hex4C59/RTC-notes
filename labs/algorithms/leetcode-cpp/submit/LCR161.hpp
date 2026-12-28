#include <vector>
#include <algorithm>

class Solution {
public:
    int maxSales(std::vector<int>& sales) {
        int prefix = 0;
        int minimumPrefix = 0;
        int best = sales.front();
        for (int today : sales) {
            prefix += today;
            int endingHere = prefix - minimumPrefix;
            best = std::max(best, endingHere);
            minimumPrefix = std::min(minimumPrefix, prefix);
        }
        return best;
    }
};
