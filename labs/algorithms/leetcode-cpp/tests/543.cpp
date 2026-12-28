#include "../common/tree.hpp"
#include "../submit/543.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <unordered_map>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    Solution solver;
    auto check = [&](Tree& tree, int expected) {
        auto label = shape(tree.root);
        t.eq(solver.diameterOfBinaryTree(tree.root), expected, label);
        t.eq(shape(tree.root), label, "input changed");
    };
    Tree sample({1, 5, std::nullopt, 3, 7});
    check(sample, 2);
    Tree miss({0, 1, std::nullopt, 2, 3, 4, std::nullopt, std::nullopt, 5});
    check(miss, 4);
    Tree only({1});
    check(only, 0);
    Tree deep;
    for (int i = 0; i < 10000; ++i) {
        auto* v = deep.node(3);
        v->right = deep.root;
        deep.root = v;
    }
    check(deep, 9999);
    for (int trial = 0; trial < 220; ++trial) {
        Tree tree;
        tree.generate(t, t.number(1, 36));
        std::unordered_map<TreeNode*, std::vector<TreeNode*>> edges;
        for (auto* parent : tree.nodes) {
            for (auto* child : {parent->left, parent->right}) {
                if (child) {
                    edges[child].push_back(parent);
                    edges[parent].push_back(child);
                }
            }
        }
        int best = 0;
        for (auto* start : tree.nodes) {
            std::queue<TreeNode*> pending;
            std::unordered_map<TreeNode*, int> distance;
            pending.push(start);
            distance[start] = 0;
            while (!pending.empty()) {
                auto* item = pending.front();
                pending.pop();
                for (auto* child : edges[item]) {
                    if (distance.count(child)) continue;
                    distance[child] = distance[item] + 1;
                    best = std::max(best, distance[child]);
                    pending.push(child);
                }
            }
        }
        check(tree, best);
    }
    return t.finish();
}
