#include <algorithm>
#include <limits>
#include <vector>

class Solution {
public:
    double findMedianSortedArrays(std::vector<int>& nums1, std::vector<int>& nums2) {

        bool firstShorter = nums1.size() <= nums2.size();
        const auto& a = firstShorter ? nums1 : nums2;
        const auto& b = firstShorter ? nums2 : nums1;
        int m = static_cast<int>(a.size());
        int n = static_cast<int>(b.size());
        int half = (m + n + 1) / 2;
        int left = 0;
        int right = m;
        const int low = std::numeric_limits<int>::lowest();
        const int high = std::numeric_limits<int>::max();
        while (left <= right) {
            int i = left + (right - left) / 2;
            int j = half - i;
            int aLeft = i == 0 ? low : a[i - 1];
            int aRight = i == m ? high : a[i];
            int bLeft = j == 0 ? low : b[j - 1];
            int bRight = j == n ? high : b[j];
            if (aLeft > bRight) {
                right = i - 1;
            } else if (bLeft > aRight) {
                left = i + 1;
            } else {
                int lower = std::max(aLeft, bLeft);
                if ((m + n) % 2 == 1) return lower;
                int upper = std::min(aRight, bRight);
                return (static_cast<double>(lower) + upper) / 2.0;
            }
        }
        return 0.0;
    }
};
