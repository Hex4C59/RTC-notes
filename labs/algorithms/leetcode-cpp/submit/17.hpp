#include <string>
#include <vector>

class Solution {

    void extend(const std::string& digits, const std::vector<std::string>& keys,
                std::size_t index, std::string& path, std::vector<std::string>& result) {
        if (index == digits.size()) {
            result.push_back(path);
            return;
        }
        int key = digits[index] - '0';
        for (char letter : keys[key]) {
            path.push_back(letter);
            extend(digits, keys, index + 1, path, result);
            path.pop_back();
        }
    }

public:
    std::vector<std::string> letterCombinations(std::string digits) {

        const std::vector<std::string> keys{"",    "",    "abc",  "def", "ghi",
                                            "jkl", "mno", "pqrs", "tuv", "wxyz"};
        std::vector<std::string> result;
        std::string path;
        extend(digits, keys, 0, path, result);
        return result;
    }
};
