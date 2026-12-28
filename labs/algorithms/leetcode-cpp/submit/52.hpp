#include <vector>

class Solution {

    int finish(int row, int n, std::vector<bool>& used, std::vector<bool>& diagonal,
               std::vector<bool>& other) {
        if (row == n) return 1;
        int total = 0;
        for (int col = 0; col < n; ++col) {
            int a = row - col + n - 1;
            int b = row + col;
            if (used[col] || diagonal[a] || other[b]) continue;
            used[col] = true;
            diagonal[a] = true;
            other[b] = true;
            total += finish(row + 1, n, used, diagonal, other);
            used[col] = false;
            diagonal[a] = false;
            other[b] = false;
        }
        return total;
    }

public:
    int totalNQueens(int n) {

        std::vector<bool> used(n, false);
        std::vector<bool> diagonal(2 * n - 1, false);
        std::vector<bool> other(2 * n - 1, false);
        int answer = 0;
        for (int col = 0; col < (n + 1) / 2; ++col) {
            int a = n - 1 - col;
            int b = col;
            used[col] = true;
            diagonal[a] = true;
            other[b] = true;
            int ways = finish(1, n, used, diagonal, other);
            if (col == n - 1 - col)
                answer += ways;
            else
                answer += 2 * ways;
            used[col] = false;
            diagonal[a] = false;
            other[b] = false;
        }
        return answer;
    }
};
