#include <algorithm>
#include <string>
#include <vector>
#include <unordered_map>

class Solution {
public:
    std::vector<std::vector<std::string>> groupAnagrams(std::vector<std::string>& strs) {

        std::unordered_map<std::string, std::size_t> index;
        std::vector<std::vector<std::string>> groups;
        for (const auto& word : strs) {
            std::string key = word;
            std::sort(key.begin(), key.end());
            if (index.count(key) == 0) {
                index[key] = groups.size();
                groups.emplace_back();
            }
            groups[index.at(key)].push_back(word);
        }
        return groups;
    }
};
