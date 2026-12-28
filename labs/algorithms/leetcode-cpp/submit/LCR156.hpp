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
    std::string serialize(TreeNode* root) {
        std::queue<TreeNode*> pending;
        pending.push(root);
        std::string text;
        while (!pending.empty()) {
            TreeNode* node = pending.front();
            pending.pop();
            if (!text.empty()) text.push_back(' ');
            if (node == nullptr) {
                text.push_back('#');
            } else {
                text += std::to_string(node->val);
                pending.push(node->left);
                pending.push(node->right);
            }
        }
        return text;
    }
    TreeNode* deserialize(std::string data) {
        std::istringstream input(data);
        std::vector<std::unique_ptr<TreeNode>> owned;
        auto readNode = [&]() -> TreeNode* {
            std::string token;
            if (!(input >> token)) throw std::invalid_argument("missing node");
            if (token == "#") return nullptr;
            int value = 0;
            const char* end = token.data() + token.size();
            auto parsed = std::from_chars(token.data(), end, value);
            if (parsed.ec != std::errc{} || parsed.ptr != end)
                throw std::invalid_argument("bad value");
            owned.push_back(std::make_unique<TreeNode>(value));
            return owned.back().get();
        };
        TreeNode* root = readNode();
        std::queue<TreeNode*> parents;
        if (root) parents.push(root);
        while (!parents.empty()) {
            TreeNode* parent = parents.front();
            parents.pop();
            parent->left = readNode();
            parent->right = readNode();
            if (parent->left) parents.push(parent->left);
            if (parent->right) parents.push(parent->right);
        }
        std::string extra;
        if (input >> extra) throw std::invalid_argument("extra node");
        for (auto& node : owned)
            node.release();
        return root;
    }
};
