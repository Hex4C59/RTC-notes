// Include after tree.hpp and check.hpp. No recursive destruction.
#include <memory>
#include <optional>
#include <queue>
#include <unordered_set>

class Tree {
    std::vector<std::unique_ptr<TreeNode>> owned;

public:
    TreeNode* root = nullptr;
    std::vector<TreeNode*> nodes;

    TreeNode* node(int value) {
        owned.push_back(std::make_unique<TreeNode>(value));
        nodes.push_back(owned.back().get());
        return nodes.back();
    }

    Tree() = default;

    // Level order with explicit nulls for missing children. Trailing nulls are optional.
    explicit Tree(const std::vector<std::optional<int>>& values) {
        if (values.empty() || !values.front()) return;
        root = node(*values.front());
        std::size_t pos = 1;
        for (std::size_t i = 0; i < nodes.size() && pos < values.size(); ++i) {
            auto* parent = nodes[i];
            if (values[pos]) parent->left = node(*values[pos]);
            ++pos;
            if (pos == values.size()) break;
            if (values[pos]) parent->right = node(*values[pos]);
            ++pos;
        }
        if (pos < values.size()) throw std::invalid_argument("unattached child");
    }

    void generate(Checks& test, int count, int low = -30, int high = 30) {
        std::vector<TreeNode**> slots{&root};
        for (int i = 0; i < count; ++i) {
            const int index = test.number(0, static_cast<int>(slots.size()) - 1);
            TreeNode* item = node(test.number(low, high));
            *slots[index] = item;
            slots[index] = slots.back();
            slots.pop_back();
            slots.push_back(&item->left);
            slots.push_back(&item->right);
        }
    }
};

inline std::string shape(TreeNode* root) {
    std::queue<TreeNode*> queue;
    std::unordered_set<TreeNode*> visited;
    std::string result;
    queue.push(root);
    while (!queue.empty()) {
        TreeNode* item = queue.front();
        queue.pop();
        if (!item) {
            result += "# ";
            continue;
        }
        if (!visited.insert(item).second) throw std::logic_error("node visited twice");
        result += std::to_string(item->val) + " ";
        queue.push(item->left);
        queue.push(item->right);
    }
    return result;
}

inline void releaseNewTree(TreeNode* root) {
    std::vector<TreeNode*> todo{root};
    std::unordered_set<TreeNode*> seen;
    while (!todo.empty()) {
        auto* node = todo.back();
        todo.pop_back();
        if (!node || !seen.insert(node).second) continue;
        todo.push_back(node->left);
        todo.push_back(node->right);
    }
    for (auto* node : seen) delete node;
}
