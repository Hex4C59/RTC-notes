#include "../common/graph_node.hpp"
#include "../submit/133.hpp"
#include "../common/check.hpp"
#include <unordered_set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Links = std::vector<std::vector<int>>;
    auto check = [&](Links adjacency) {
        const int n = static_cast<int>(adjacency.size());
        std::vector<Node> original(n);
        std::unordered_set<Node*> originals;
        for (int i = 0; i < n; ++i) {
            original[i].val = i + 1;
            originals.insert(&original[i]);
            std::sort(adjacency[i].begin(), adjacency[i].end());
            for (int value : adjacency[i])
                original[i].neighbors.push_back(&original[value - 1]);
        }
        std::string label = show(adjacency);
        auto* result = Solution().cloneGraph(n == 0 ? nullptr : &original[0]);
        if (!n) {
            t.require(!result, label);
            return;
        }
        t.require(result && result->val == 1, label);
        std::unordered_set<Node*> seen;
        std::vector<Node*> byValue(n + 1, nullptr), todo{result};
        while (!todo.empty()) {
            auto* node = todo.back();
            todo.pop_back();
            t.require(node && !originals.count(node), label + " reused original pointer");
            if (!seen.insert(node).second) continue;
            int value = node->val;
            t.require(value > 0 && value <= n && !byValue[value],
                      label + " must copy each value once");
            byValue[value] = node;
            std::vector<int> neighbors;
            for (auto* neighbor : node->neighbors) {
                t.require(neighbor != nullptr, label + " invalid edge");
                neighbors.push_back(neighbor->val);
                todo.push_back(neighbor);
            }
            std::sort(neighbors.begin(), neighbors.end());
            t.eq(neighbors, adjacency[value - 1], label);
        }
        t.eq(static_cast<int>(seen.size()), n, label);
        for (int i = 0; i < n; ++i) {
            t.eq(original[i].val, i + 1, "original value changed");
            t.eq(original[i].neighbors.size(), adjacency[i].size(),
                 "original degree changed");
            for (std::size_t j = 0; j < adjacency[i].size(); ++j)
                t.require(original[i].neighbors[j] == &original[adjacency[i][j] - 1],
                          "original edge changed");
        }
        for (auto* node : seen)
            delete node;
    };
    check({});
    check({{}});
    check({{2}, {1}});
    check({{2, 3}, {1, 3}, {1, 2}});
    for (int trial = 0; trial < 180; ++trial) {
        int n = trial == 0 ? 100 : t.number(1, 20);
        Links links(n);
        for (int i = 1; i < n; ++i) {
            int parent = t.number(0, i - 1);
            for (int j = 0; j < i; ++j)
                if (trial == 0 || j == parent || t.number(0, 4) == 0) {
                    links[i].push_back(j + 1);
                    links[j].push_back(i + 1);
                }
        }
        check(links);
    }
    return t.finish();
}
