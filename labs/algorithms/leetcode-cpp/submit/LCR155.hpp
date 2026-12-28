#include <stack>

class Solution {
public:
    Node* treeToDoublyList(Node* root) {
        if (!root) return nullptr;
        std::stack<Node*> path;
        Node* current = root;
        Node* first = nullptr;
        Node* previous = nullptr;
        while (current || !path.empty()) {
            while (current) {
                path.push(current);
                current = current->left;
            }
            current = path.top();
            path.pop();
            Node* originalRight = current->right;
            current->left = previous;
            if (previous)
                previous->right = current;
            else
                first = current;
            previous = current;
            current = originalRight;
        }
        first->left = previous;
        previous->right = first;
        return first;
    }
};
