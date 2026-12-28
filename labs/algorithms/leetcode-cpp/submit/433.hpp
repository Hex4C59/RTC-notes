#include <queue>
#include <string>
#include <utility>
#include <vector>

class Solution {
public:
    int minMutation(std::string startGene, std::string endGene,
                    std::vector<std::string>& bank) {
        std::queue<std::pair<std::string, int>> pending;
        std::vector<bool> used(bank.size(), false);
        pending.emplace(startGene, 0);
        while (!pending.empty()) {
            auto [current, steps] = pending.front();
            pending.pop();
            if (current == endGene) return steps;
            for (std::size_t i = 0; i < bank.size(); ++i) {
                if (used[i] || bank[i] == startGene) continue;
                int differences = 0;
                for (std::size_t j = 0; j < current.size(); ++j) {
                    if (current[j] != bank[i][j]) ++differences;
                }
                if (differences != 1) continue;
                used[i] = true;
                pending.emplace(bank[i], steps + 1);
            }
        }
        return -1;
    }
};
