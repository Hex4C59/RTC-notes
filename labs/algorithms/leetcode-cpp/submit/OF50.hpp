#include <string>
#include <unordered_map>
class Solution { public: char firstUnique(const std::string& text){std::unordered_map<char,int> count;for(char c:text)++count[c];for(char c:text)if(count[c]==1)return c;return '#';} };