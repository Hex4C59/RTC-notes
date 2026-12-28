#include "../common/tree.hpp"
#include "../submit/LCR143.hpp"
#include "../common/check.hpp"
#include "../common/trees.hpp"
#include <utility>
#include <string>
#include <initializer_list>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Tree& large, Tree& small, bool expected) {
        const auto a = shape(large.root), b = shape(small.root);
        t.eq(Solution().isSubStructure(large.root, small.root), expected,
             a + " pattern " + b);
        t.eq(shape(large.root), a, "source changed");
        t.eq(shape(small.root), b, "pattern changed");
    };
    const auto gap = std::nullopt;
    Tree source({9, 5, 5, gap, gap, 2, 8});
    Tree pattern({5, 2});
    Tree wrong({5, gap, 2});
    Tree empty;
    Tree zero({0});
    check(source, pattern, true);
    check(source, wrong, false);
    check(source, empty, false);
    check(empty, empty, false);
    check(empty, pattern, false);
    check(zero, zero, true);
    Tree deepA, deepB;
    for (int i = 0; i < 10000; ++i) {
        for (Tree* tree : {&deepA, &deepB}) {
            auto* node = tree->node(1);
            node->left = tree->root;
            tree->root = node;
        }
    }
    check(deepA, deepB, true);
    for (int trial = 0; trial < 480; ++trial) {
        Tree a, b;
        a.generate(t, t.number(0, 55), 1, 3);
        b.generate(t, t.number(0, 8), 1, 3);
        std::vector<std::pair<std::string, int>> required;
        auto visit = [&](auto& self, TreeNode* node, const std::string& path) -> void {
            if (!node) return;
            required.emplace_back(path, node->val);
            self(self, node->left, path + "L");
            self(self, node->right, path + "R");
        };
        visit(visit, b.root, "");
        bool found = false;
        for (auto* start : a.nodes) {
            bool ok = !required.empty();
            for (const auto& [path, value] : required) {
                auto* node = start;
                for (char direction : path) {
                    if (!node) break;
                    node = direction == 'L' ? node->left : node->right;
                }
                if (!node || node->val != value) ok = false;
            }
            if (ok) {
                found = true;
                break;
            }
        }
        check(a, b, found);
    }
    return t.finish();
}
