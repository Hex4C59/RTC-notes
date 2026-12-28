#include <queue>
#include <vector>

class Solution {
public:
    int snakesAndLadders(std::vector<std::vector<int>>& board) {
        int n = static_cast<int>(board.size());
        int goal = n * n;
        std::vector<int> moves(goal + 1, -1);
        moves[1] = 0;
        std::queue<int> pending;
        pending.push(1);
        while (!pending.empty()) {
            int current = pending.front();
            pending.pop();
            if (current == goal) return moves[current];
            for (int step = 1; step <= 6 && current + step <= goal; ++step) {
                int land = current + step;
                int layer = (land - 1) / n;
                int offset = (land - 1) % n;
                int row = n - 1 - layer;
                int col = (layer % 2 == 0) ? offset : n - 1 - offset;
                int jump = board[row][col];
                int next = (jump == -1) ? land : jump;
                if (moves[next] != -1) continue;
                moves[next] = moves[current] + 1;
                pending.push(next);
            }
        }
        return -1;
    }
};
