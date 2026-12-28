#include <vector>

class Solution {
public:
    std::vector<std::vector<int>> generate(int numRows) {
        std::vector<std::vector<int>> triangle;
        for (int row = 0; row < numRows; ++row) {
            std::vector<int> line(row + 1, 1);
            for (int col = 1; col < row; ++col) {
                line[col] = triangle[row - 1][col - 1] + triangle[row - 1][col];
            }
            triangle.push_back(line);
        }
        return triangle;
    }
};
