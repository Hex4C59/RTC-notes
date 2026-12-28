#include <algorithm>
#include <string>
#include <vector>

class Solution {
public:
    int minDistance(std::string word1, std::string word2) {
        std::vector<int> distance(word2.size() + 1);
        for (std::size_t col = 0; col <= word2.size(); ++col) {
            distance[col] = static_cast<int>(col);
        }
        for (std::size_t row = 1; row <= word1.size(); ++row) {
            int diagonal = distance[0];
            distance[0] = static_cast<int>(row);
            for (std::size_t col = 1; col <= word2.size(); ++col) {
                int above = distance[col];
                int remove = above + 1;
                int insert = distance[col - 1] + 1;
                int align = diagonal + (word1[row - 1] == word2[col - 1] ? 0 : 1);
                distance[col] = std::min({remove, insert, align});
                diagonal = above;
            }
        }
        return distance.back();
    }
};
