#include "../common/tree.hpp"
#include "../submit/129.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& tree, int expected) {
        auto label = shape(tree.root);
        t.eq(Solution().sumNumbers(tree.root), expected, label);
        t.eq(shape(tree.root), label, "input changed");
    };
    Tree demo({2, 0, 5});
    check(demo, 45);
    Tree one({0});
    check(one, 0);
    Tree zero({0, std::nullopt, 7});
    check(zero, 7);
    Tree ext;
    std::string largest = "2147483647";
    for (auto it = largest.rbegin(); it != largest.rend(); ++it) {
        auto* n = ext.node(*it - '0');
        n->left = ext.root;
        ext.root = n;
    }
    check(ext, 2147483647);
    Tree many(std::vector<std::optional<int>>(1000, 0));
    check(many, 0);
    for (int trial = 0; trial < 220; ++trial) {
        Tree tree;
        struct Slot {
            TreeNode** link;
            std::string text;
        };
        std::vector<Slot> slots{{&tree.root, ""}};
        const int count = t.number(1, 60);
        for (int i = 0; i < count; ++i) {
            int index = t.number(0, static_cast<int>(slots.size()) - 1);
            auto slot = slots[index];
            slots[index] = slots.back();
            slots.pop_back();
            auto* node = tree.node(t.number(0, 9));
            *slot.link = node;
            auto prefix = slot.text + std::to_string(node->val);
            if (prefix.size() < 7) {
                slots.push_back({&node->left, prefix});
                slots.push_back({&node->right, prefix});
            }
        }
        int expected = 0;
        std::queue<std::pair<TreeNode*, std::string>> q;
        q.emplace(tree.root, "");
        while (!q.empty()) {
            auto [current, digits] = q.front();
            q.pop();
            digits += std::to_string(current->val);
            if (!current->left && !current->right) expected += std::stoi(digits);
            if (current->left) q.emplace(current->left, digits);
            if (current->right) q.emplace(current->right, digits);
        }
        check(tree, expected);
    }
    return t.finish();
}
