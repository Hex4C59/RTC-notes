#include <string>

class Solution {
public:
    std::string pathEncryption(std::string path) {
        for (char& symbol : path) {
            if (symbol == '.') symbol = ' ';
        }
        return path;
    }
};
