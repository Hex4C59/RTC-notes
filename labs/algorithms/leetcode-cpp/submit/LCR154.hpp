#include <memory>
#include <unordered_map>

class Solution {
public:
    Node* copyRandomList(Node* head) {
        std::unordered_map<Node*, std::unique_ptr<Node>> copies;
        for (Node* old = head; old != nullptr; old = old->next) {
            copies.emplace(old, std::make_unique<Node>(old->val));
        }
        auto translate = [&](Node* target) -> Node* {
            if (target == nullptr) return nullptr;
            return copies.at(target).get();
        };
        for (Node* old = head; old != nullptr; old = old->next) {
            Node* clone = translate(old);
            clone->next = translate(old->next);
            clone->random = translate(old->random);
        }
        Node* result = translate(head);
        for (auto& entry : copies) {
            entry.second.release();
        }
        return result;
    }
};
