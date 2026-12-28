#include <string>

class Solution {
public:
    std::string dynamicPassword(std::string password, int target) {
        std::string result;
        result.reserve(password.size());
        result.append(password, target, std::string::npos);
        result.append(password, 0, target);
        return result;
    }
};
