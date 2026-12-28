#include <string>
#include <vector>

class Solution {

    void build(int n, int opened, int closed, std::string& path,
               std::vector<std::string>& result) {
        if (closed == n) {
            result.push_back(path);
            return;
        }
        if (opened < n) {
            path.push_back('(');
            build(n, opened + 1, closed, path, result);
            path.pop_back();
        }
        if (closed < opened) {
            path.push_back(')');
            build(n, opened, closed + 1, path, result);
            path.pop_back();
        }
    }

public:
    std::vector<std::string> generateParenthesis(int n) {

        std::vector<std::string> result;
        std::string path;
        build(n, 0, 0, path, result);
        return result;
    }
};
