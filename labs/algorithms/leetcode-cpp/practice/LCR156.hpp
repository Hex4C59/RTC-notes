#include <charconv>
#include <memory>
#include <queue>
#include <sstream>
#include <stdexcept>
#include <string>
#include <system_error>
#include <vector>

class Codec {
public:
    std::string serialize(TreeNode* root) { throw std::logic_error("not implemented"); }
    TreeNode* deserialize(std::string data) { throw std::logic_error("not implemented"); }
};
