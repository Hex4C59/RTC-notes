#include <string>
#include <vector>

class Solution {
public:
    int evalRPN(std::vector<std::string>& tokens) {
        std::vector<int> values;
        for (const auto& token : tokens) {
            if (token != "+" && token != "-" && token != "*" && token != "/") {
                values.push_back(std::stoi(token));
                continue;
            }
            int right = values.back();
            values.pop_back();
            int left = values.back();
            values.pop_back();
            int result = 0;
            if (token == "+")
                result = left + right;
            else if (token == "-")
                result = left - right;
            else if (token == "*")
                result = left * right;
            else
                result = left / right;
            values.push_back(result);
        }
        return values.back();
    }
};
