#include "../common/level_node.hpp"
#include "../submit/117.hpp"
#include "../common/check.hpp"
#include <queue>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](Node* root) {
        std::queue<Node*> q;
        if (root) q.push(root);
        std::vector<std::pair<Node*, Node>> saved;
        while (!q.empty()) {
            int count = static_cast<int>(q.size());
            for (int i = 0; i < count; ++i) {
                auto* head = q.front();
                q.pop();
                Node expected = *head;
                expected.next = (i + 1 == count) ? nullptr : q.front();
                saved.emplace_back(head, expected);
                if (head->left) q.push(head->left);
                if (head->right) q.push(head->right);
            }
        }
        t.require(Solution().connect(root) == root, "root identity");
        std::size_t index = 0;
        for (auto [item, expected] : saved) {
            t.require(item->next == expected.next && item->left == expected.left &&
                          item->right == expected.right && item->val == expected.val,
                      "BFS index " + show(index) + " size=" + show(saved.size()));
            ++index;
        }
    };
    Node a(4), b(7), left(2, nullptr, &a), right(3, &b, nullptr), root(1, &left, &right);
    check(&root);
    check(nullptr);
    Node one(4);
    check(&one);
    for (int trial = 0; trial < 220; ++trial) {
        int n = trial == 0 ? 6000 : t.number(1, 90);
        std::vector<Node> nodes(n);
        Node* start = nullptr;
        std::vector<Node**> links{&start};
        for (auto& item : nodes) {
            item.val = t.number(-100, 100);
            int which = t.number(0, static_cast<int>(links.size()) - 1);
            *links[which] = &item;
            links[which] = links.back();
            links.pop_back();
            links.push_back(&item.left);
            links.push_back(&item.right);
        }
        check(start);
    }
    return t.finish();
}
