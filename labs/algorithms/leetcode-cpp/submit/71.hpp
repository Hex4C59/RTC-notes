#include <sstream>
#include <string>
#include <vector>

class Solution {
public:
    std::string simplifyPath(std::string path) {
        std::istringstream input(path);
        std::vector<std::string> parts;
        std::string name;
        while (std::getline(input, name, '/')) {
            if (name.empty() || name == ".") continue;
            if (name == "..") {
                if (!parts.empty()) parts.pop_back();
            } else {
                parts.push_back(name);
            }
        }
        if (parts.empty()) return "/";
        std::string result;
        for (const auto& part : parts) {
            result += '/';
            result += part;
        }
        return result;
    }
};
