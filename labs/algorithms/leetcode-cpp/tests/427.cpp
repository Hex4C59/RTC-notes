#include "../common/quad.hpp"
#include "../submit/427.hpp"
#include "../common/check.hpp"
#include <functional>
#include <unordered_set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Image = std::vector<std::vector<int>>;
    auto check = [&](Image input) {
        const auto grid = input;
        auto* root = Solution().construct(input);
        std::unordered_set<Node*> seen;
        std::function<void(Node*, int, int, int)> verify = [&](Node* node, int y, int x,
                                                               int side) {
            const std::string label = "side=" + show(grid.size()) + " block " + show(y) +
                                      "," + show(x) + "/" + show(side);
            t.require(node && seen.insert(node).second, label + " missing or repeated");
            bool uniform = true;
            for (int r = y; r < y + side; ++r)
                for (int c = x; c < x + side; ++c)
                    if (grid[r][c] != grid[y][x]) uniform = false;
            t.eq(node->isLeaf, uniform, label);
            if (uniform) {
                t.eq(node->val, grid[y][x] != 0, label);
                t.require(!node->topLeft && !node->topRight && !node->bottomLeft &&
                              !node->bottomRight,
                          label + " children");
                return;
            }
            int half = side / 2;
            verify(node->topLeft, y, x, half);
            verify(node->topRight, y, x + half, half);
            verify(node->bottomLeft, y + half, x, half);
            verify(node->bottomRight, y + half, x + half, half);
        };
        verify(root, 0, 0, static_cast<int>(grid.size()));
        for (auto* node : seen)
            delete node;
    };
    check({{1, 1}, {0, 1}});
    check({{0}});
    check({{1}});
    check({{1, 1, 0, 0}, {1, 1, 0, 0}, {0, 0, 1, 0}, {0, 0, 0, 0}});
    check(Image(64, std::vector<int>(64, 1)));
    for (int trial = 0; trial < 120; ++trial) {
        int n = 1 << t.number(0, 6);
        Image grid;
        for (int row = 0; row < n; ++row)
            grid.push_back(t.numbers(n, 0, 1));
        check(grid);
    }
    return t.finish();
}
