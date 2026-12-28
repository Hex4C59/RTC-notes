#include "../common/graph_node.hpp"
#include "../submit/133.hpp"
#include <iostream>
#include <unordered_set>

int main() {

    Node a(1), b(2), c(3);
    a.neighbors = {&b, &c};
    b.neighbors = {&a, &c};
    c.neighbors = {&a, &b};
    Node* start = Solution().cloneGraph(&a);
    std::cout << start->val << ' ' << start->neighbors.size() << '\n';
    std::unordered_set<Node*> seen{start};
    std::queue<Node*> pending;
    pending.push(start);
    while (!pending.empty()) {
        auto* item = pending.front();
        pending.pop();
        for (auto* neighbor : item->neighbors) {
            if (seen.insert(neighbor).second) pending.push(neighbor);
        }
    }
    for (auto* item : seen)
        delete item;
}
