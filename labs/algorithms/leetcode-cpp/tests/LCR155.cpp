#include "../common/double_node.hpp"
#include "../submit/LCR155.hpp"
#include "../common/check.hpp"
#include <algorithm>
#include <memory>
#include <set>
#include <utility>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> values) {
        std::vector<std::unique_ptr<Node>> owned;
        std::vector<Node*> sorted;
        Node* root = nullptr;
        for (int value : values) {
            Node** place = &root;
            while (*place) {
                if (value < (*place)->val)
                    place = &(*place)->left;
                else
                    place = &(*place)->right;
            }
            owned.push_back(std::make_unique<Node>(value));
            *place = owned.back().get();
            sorted.push_back(*place);
        }
        std::sort(sorted.begin(), sorted.end(),
                  [](Node* a, Node* b) { return a->val < b->val; });
        auto label = show(values);
        std::sort(values.begin(), values.end());
        Node* first = Solution().treeToDoublyList(root);
        int size = static_cast<int>(sorted.size());
        if (size == 0) {
            t.require(first == nullptr, label);
            return;
        }
        Node* current = first;
        for (int i = 0; i < size; ++i) {
            t.require(current == sorted[i], label + " node " + show(i));
            t.eq(current->val, values[i], label);
            t.require(current->left == sorted[(i + size - 1) % size],
                      label + " previous " + show(i));
            current = current->right;
        }
        t.require(current == first, label + " closed forward");
        for (int i = size - 1; i >= 0; --i) {
            current = current->left;
            t.require(current == sorted[i], label + " reverse " + show(i));
        }
    };
    check({});
    check({9});
    check({0, -1000, 1000});
    check({5, 3, 2, 4, 8});
    for (int trial = 0; trial < 330; ++trial) {
        std::set<int> distinct;
        int count = t.number(1, 70);
        while (static_cast<int>(distinct.size()) < count)
            distinct.insert(t.number(-1000, 1000));
        std::vector<int> input(distinct.begin(), distinct.end());
        for (int i = 0; i < count; ++i)
            std::swap(input[i], input[t.number(i, count - 1)]);
        check(input);
    }
    std::vector<int> deep;
    for (int i = -1000; i < 1000; ++i)
        deep.push_back(i);
    check(deep);
    std::reverse(deep.begin(), deep.end());
    check(deep);
    return t.finish();
}
