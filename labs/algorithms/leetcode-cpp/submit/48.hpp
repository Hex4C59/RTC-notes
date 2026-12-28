#include <vector>
#include <algorithm>
#include <utility>

class Solution {
public:
    void rotate(std::vector<std::vector<int>>& matrix) {

        int n = static_cast<int>(matrix.size());
        for (int row = 0; row < n; ++row) {
            for (int col = row + 1; col < n; ++col) {
                std::swap(matrix[row][col], matrix[col][row]);
            }
        }
        for (auto& line : matrix) {
            std::reverse(line.begin(), line.end());
        }
    }
};
