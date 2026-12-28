#include <string>
#include <string_view>
#include <unordered_map>
#include <vector>

class Solution {
public:
    std::vector<int> findSubstring(std::string s, std::vector<std::string>& words) {

        int width = static_cast<int>(words.front().size());
        int count = static_cast<int>(words.size());
        int n = static_cast<int>(s.size());
        if (width * count > n) return {};
        std::string_view text(s);
        std::unordered_map<std::string_view, int> need;
        for (const auto& word : words)
            ++need[word];
        std::vector<int> answer;
        for (int offset = 0; offset < width; ++offset) {
            std::unordered_map<std::string_view, int> have;
            int left = offset;
            int used = 0;
            for (int right = offset; right + width <= n; right += width) {
                auto current = text.substr(right, width);
                if (!need.count(current)) {
                    have.clear();
                    used = 0;
                    left = right + width;
                    continue;
                }
                ++have[current];
                ++used;
                while (have[current] > need.at(current)) {
                    auto first = text.substr(left, width);
                    --have[first];
                    --used;
                    left += width;
                }
                if (used == count) answer.push_back(left);
            }
        }
        return answer;
    }
};
