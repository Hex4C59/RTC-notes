#include <vector>

class Solution {

    Node* build(const std::vector<std::vector<int>>& prefix, int row, int col, int size) {
        int bottom = row + size;
        int right = col + size;
        int ones = prefix[bottom][right] - prefix[row][right] - prefix[bottom][col] +
                   prefix[row][col];
        if (ones == 0 || ones == size * size) return new Node(ones != 0, true);
        int half = size / 2;
        Node* result = new Node(false, false);
        result->topLeft = build(prefix, row, col, half);
        result->topRight = build(prefix, row, col + half, half);
        result->bottomLeft = build(prefix, row + half, col, half);
        result->bottomRight = build(prefix, row + half, col + half, half);
        return result;
    }

public:
    Node* construct(std::vector<std::vector<int>>& grid) {

        int n = static_cast<int>(grid.size());
        std::vector<std::vector<int>> prefix(n + 1, std::vector<int>(n + 1, 0));
        for (int row = 0; row < n; ++row) {
            int rowSum = 0;
            for (int col = 0; col < n; ++col) {
                rowSum += grid[row][col];
                prefix[row + 1][col + 1] = prefix[row][col + 1] + rowSum;
            }
        }
        return build(prefix, 0, 0, n);
    }
};
