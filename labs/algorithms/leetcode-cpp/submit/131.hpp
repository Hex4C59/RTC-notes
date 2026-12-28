#include <string>
#include <vector>

class Solution {

    void split(const std::string& text, int start,
               const std::vector<std::vector<bool>>& palindrome,
               std::vector<std::string>& path,
               std::vector<std::vector<std::string>>& result) {
        int n = static_cast<int>(text.size());
        if (start == n) {
            result.push_back(path);
            return;
        }
        for (int end = start; end < n; ++end) {
            if (!palindrome[start][end]) continue;
            path.push_back(text.substr(start, end - start + 1));
            split(text, end + 1, palindrome, path, result);
            path.pop_back();
        }
    }

public:
    std::vector<std::vector<std::string>> partition(std::string s) {

        int n = static_cast<int>(s.size());
        std::vector<std::vector<bool>> palindrome(n, std::vector<bool>(n, false));
        for (int left = n - 1; left >= 0; --left) {
            for (int right = left; right < n; ++right) {
                bool shortPart = right - left <= 1;
                palindrome[left][right] =
                    s[left] == s[right] && (shortPart || palindrome[left + 1][right - 1]);
            }
        }
        std::vector<std::vector<std::string>> result;
        std::vector<std::string> path;
        split(s, 0, palindrome, path, result);
        return result;
    }
};
