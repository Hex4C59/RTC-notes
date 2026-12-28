#include <queue>
#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> kSmallestPairs(std::vector<int>& nums1,
                                                 std::vector<int>& nums2, int k) {
        struct Pair {
            int sum;
            int row;
            int col;
        };
        auto later = [](const Pair& a, const Pair& b) {
            if (a.sum != b.sum) return a.sum > b.sum;
            return a.row > b.row;
        };
        std::priority_queue<Pair, std::vector<Pair>, decltype(later)> pending(later);
        int rows = static_cast<int>(nums1.size());
        int cols = static_cast<int>(nums2.size());
        for (int row = 0; row < rows && row < k; ++row) {
            pending.push({nums1[row] + nums2[0], row, 0});
        }
        std::vector<std::vector<int>> answer;
        while (static_cast<int>(answer.size()) < k && !pending.empty()) {
            Pair best = pending.top();
            pending.pop();
            answer.push_back({nums1[best.row], nums2[best.col]});
            int next = best.col + 1;
            if (next < cols) {
                pending.push({nums1[best.row] + nums2[next], best.row, next});
            }
        }
        return answer;
    }
};
