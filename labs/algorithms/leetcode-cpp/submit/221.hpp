#include <algorithm>
#include <vector>

class Solution {
public:
    int maximalSquare(std::vector<std::vector<char>>& matrix) {
        std::vector<int> side(matrix[0].size() + 1, 0);
        int largest = 0;
        for (const auto& row : matrix) {
            int diagonal = 0;
            for (std::size_t col = 1; col < side.size(); ++col) {
                int above = side[col];
                if (row[col - 1] == '1') {
                    side[col] = 1 + std::min({above, side[col - 1], diagonal});
                    largest = std::max(largest, side[col]);
                } else {
                    side[col] = 0;
                }
                diagonal = above;
            }
        }
        return largest * largest;
    }
};
