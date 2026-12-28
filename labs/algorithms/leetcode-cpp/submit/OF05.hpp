#include <string>
class Solution { public: std::string replaceSpace(const std::string& text){std::string out;for(char c:text){if(c==' ')out+="%20";else out+=c;}return out;} };