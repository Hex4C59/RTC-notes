#include "../common/tree.hpp"
#include "../submit/LCR156.hpp"
#include <iostream>

int main() {

    TreeNode a(8), b(-2), c(8);
    a.right = &b;
    b.left = &c;
    Codec codec;
    std::string text = codec.serialize(&a);
    std::cout << text << '\n';
    TreeNode* restored = codec.deserialize(text);
    std::cout << codec.serialize(restored) << '\n';
    std::queue<TreeNode*> waiting;
    if (restored) waiting.push(restored);
    while (!waiting.empty()) {
        TreeNode* node = waiting.front();
        waiting.pop();
        if (node->left) waiting.push(node->left);
        if (node->right) waiting.push(node->right);
        delete node;
    }
}
