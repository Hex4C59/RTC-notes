#include <vector>

class Solution {
public:
    int wardrobeFinishing(int m, int n, int cnt) {
        auto digitSum = [](int value) {
            int sum = 0;
            while (value > 0) {
                sum += value % 10;
                value /= 10;
            }
            return sum;
        };
        std::vector<bool> reachable(n, false);
        int total = 0;
        for (int row = 0; row < m; ++row) {
            for (int col = 0; col < n; ++col) {
                bool start = (row == 0 && col == 0);
                bool above = reachable[col];
                bool left = (col > 0 && reachable[col - 1]);
                bool allowed = digitSum(row) + digitSum(col) <= cnt;
                reachable[col] = allowed && (start || above || left);
                if (reachable[col]) ++total;
            }
        }
        return total;
    }
};
