#include <string>
#include <vector>

class Solution {
public:
    std::string multiply(std::string num1, std::string num2) {
        int m = static_cast<int>(num1.size());
        int n = static_cast<int>(num2.size());
        std::vector<int> digits(m + n, 0);
        for (int i = m - 1; i >= 0; --i) {
            int first = num1[i] - '0';
            for (int j = n - 1; j >= 0; --j) {
                int second = num2[j] - '0';
                digits[i + j + 1] += first * second;
            }
        }
        for (int position = m + n - 1; position > 0; --position) {
            digits[position - 1] += digits[position] / 10;
            digits[position] %= 10;
        }
        std::string result;
        for (int digit : digits) {
            if (result.empty() && digit == 0) continue;
            result.push_back(static_cast<char>('0' + digit));
        }
        return result.empty() ? "0" : result;
    }
};
