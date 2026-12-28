#include <queue>
#include <unordered_map>

class Solution {
public:
    Node* cloneGraph(Node* node) {
        if (node == nullptr) return nullptr;
        std::unordered_map<Node*, Node*> copy;
        std::queue<Node*> pending;
        copy[node] = new Node(node->val);
        pending.push(node);
        while (!pending.empty()) {
            Node* current = pending.front();
            pending.pop();
            for (Node* neighbor : current->neighbors) {
                if (copy.count(neighbor) == 0) {
                    copy[neighbor] = new Node(neighbor->val);
                    pending.push(neighbor);
                }
                copy.at(current)->neighbors.push_back(copy.at(neighbor));
            }
        }
        return copy.at(node);
    }
};
