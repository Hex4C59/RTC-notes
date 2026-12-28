#include "../common/quad.hpp"
#include "../submit/427.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<int>> grid{{1, 1}, {0, 1}};
    Node* root = Solution().construct(grid);
    std::cout << root->isLeaf << '\n';
    std::cout << root->topLeft->val << ' ' << root->topRight->val << '\n';
    std::cout << root->bottomLeft->val << ' ' << root->bottomRight->val << '\n';
    std::vector<Node*> pending{root};
    while (!pending.empty()) {
        auto* item = pending.back();
        pending.pop_back();
        if (!item->isLeaf) {
            pending.push_back(item->topLeft);
            pending.push_back(item->topRight);
            pending.push_back(item->bottomLeft);
            pending.push_back(item->bottomRight);
        }
        delete item;
    }
}
