#include <algorithm>
#include <vector>

class Solution {
public:
    int nthUglyNumber(int n) {
        std::vector<long long> ugly(n);
        ugly[0] = 1;
        int index2 = 0, index3 = 0, index5 = 0;
        for (int pos = 1; pos < n; ++pos) {
            long long by2 = ugly[index2] * 2;
            long long by3 = ugly[index3] * 3;
            long long by5 = ugly[index5] * 5;
            long long next = std::min({by2, by3, by5});
            ugly[pos] = next;
            if (by2 == next) ++index2;
            if (by3 == next) ++index3;
            if (by5 == next) ++index5;
        }
        return static_cast<int>(ugly.back());
    }
};
