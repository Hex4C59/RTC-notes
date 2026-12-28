#include "../common/tree.hpp"
#include "../submit/LCR156.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <unordered_set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Codec encoder;
    auto check = [&](Tree& source) {
        auto expected = shape(source.root);
        std::string data = encoder.serialize(source.root);
        t.eq(shape(source.root), expected, "input changed");
        Codec decoder;
        TreeNode* copy = decoder.deserialize(data);
        t.eq(shape(copy), expected, show(data));
        std::unordered_set<TreeNode*> original(source.nodes.begin(), source.nodes.end());
        std::vector<TreeNode*> stack;
        if (copy) stack.push_back(copy);
        while (!stack.empty()) {
            auto* node = stack.back();
            stack.pop_back();
            t.require(original.insert(node).second, "new node required");
            if (node->left) stack.push_back(node->left);
            if (node->right) stack.push_back(node->right);
        }
        auto* second = encoder.deserialize(decoder.serialize(copy));
        t.eq(shape(second), expected, "second round " + show(data));
        if (second) stack.push_back(second);
        while (!stack.empty()) {
            auto* node = stack.back();
            stack.pop_back();
            t.require(original.insert(node).second, "second tree must be independent");
            if (node->left) stack.push_back(node->left);
            if (node->right) stack.push_back(node->right);
        }
        releaseNewTree(copy);
        releaseNewTree(second);
    };
    Tree none;
    check(none);
    Tree one({0});
    check(one);
    Tree demo({8, std::nullopt, -2, 8});
    check(demo);
    Tree other({8, -2, std::nullopt, std::nullopt, 8});
    check(other);
    Tree deep;
    for (int i = 0; i < 10000; ++i) {
        auto* node = deep.node(i % 2 == 0 ? -1000 : 1000);
        node->right = deep.root;
        deep.root = node;
    }
    check(deep);
    Tree wide(std::vector<std::optional<int>>(10000, 0));
    check(wide);
    for (int trial = 0; trial < 380; ++trial) {
        Tree tree;
        tree.generate(t, t.number(0, 80), -10, 10);
        check(tree);
    }
    return t.finish();
}
