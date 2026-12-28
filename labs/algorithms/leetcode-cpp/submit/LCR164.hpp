#include <algorithm>
#include <string>
#include <vector>

class Solution {
public:
    std::string crackPassword(std::vector<int>& password) {
        std::vector<std::string> parts;
        for (int value : password)
            parts.push_back(std::to_string(value));
        std::sort(parts.begin(), parts.end(),
                  [](const std::string& a, const std::string& b) { return a + b < b + a; });
        std::string answer;
        for (const auto& part : parts)
            answer += part;
        return answer;
    }
};
