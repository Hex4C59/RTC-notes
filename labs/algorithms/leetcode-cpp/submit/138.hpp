class Solution {
public:
    Node* copyRandomList(Node* head) {
        for (Node* original = head; original != nullptr;) {
            Node* next = original->next;
            Node* copy = new Node(original->val);
            original->next = copy;
            copy->next = next;
            original = next;
        }
        for (Node* original = head; original != nullptr; original = original->next->next) {
            if (original->random != nullptr) {
                original->next->random = original->random->next;
            }
        }
        Node* result = head == nullptr ? nullptr : head->next;
        for (Node* original = head; original != nullptr;) {
            Node* copy = original->next;
            Node* next = copy->next;
            original->next = next;
            copy->next = next == nullptr ? nullptr : next->next;
            original = next;
        }
        return result;
    }
};
