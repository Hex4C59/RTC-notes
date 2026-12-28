#include "../common/tree.hpp"
#include "../submit/104.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](TreeNode* root, int expected) {
        const auto label = shape(root);
        t.eq(Solution().maxDepth(root), expected, label);
        t.eq(shape(root), label, "input links changed");
    };
    Tree demo({6, 4, 9, 8});
    check(demo.root, 3);
    check(nullptr, 0);
    Tree one({1});
    check(one.root, 1);
    Tree deep;
    for (int i = 0; i < 10000; ++i) {
        auto* item = deep.node(i % 101);
        item->right = deep.root;
        deep.root = item;
    }
    check(deep.root, 10000);
    for (int trial = 0; trial < 300; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 60));
        int depth = 0;
        std::queue<TreeNode*> layer;
        if (tree.root) layer.push(tree.root);
        while (!layer.empty()) {
            const auto size = layer.size();
            ++depth;
            for (std::size_t i = 0; i < size; ++i) {
                auto* current = layer.front();
                layer.pop();
                if (current->left) layer.push(current->left);
                if (current->right) layer.push(current->right);
            }
        }
        check(tree.root, depth);
    }
    return t.finish();
}
