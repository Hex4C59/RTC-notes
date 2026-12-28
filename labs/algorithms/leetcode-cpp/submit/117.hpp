class Solution {
public:
    Node* connect(Node* root) {
        Node* level = root;
        while (level != nullptr) {
            Node dummy(0);
            Node* tail = &dummy;
            for (Node* current = level; current != nullptr; current = current->next) {
                if (current->left != nullptr) {
                    tail->next = current->left;
                    tail = tail->next;
                }
                if (current->right != nullptr) {
                    tail->next = current->right;
                    tail = tail->next;
                }
            }
            tail->next = nullptr;
            level = dummy.next;
        }
        return root;
    }
};
