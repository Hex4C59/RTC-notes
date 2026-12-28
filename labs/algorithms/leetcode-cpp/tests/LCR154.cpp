#include "../common/random_list.hpp"
#include "../submit/LCR154.hpp"
#include "../common/check.hpp"
#include <memory>
#include <unordered_set>

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, std::vector<int> targets) {
        int n = static_cast<int>(values.size());
        auto label = show(values) + " random=" + show(targets);
        std::vector<std::unique_ptr<Node>> storage;
        std::vector<Node*> old(n + 1, nullptr), fresh(n + 1, nullptr);
        std::unordered_set<Node*> used;
        for (int i = 0; i < n; ++i) {
            storage.push_back(std::make_unique<Node>(values[i]));
            old[i] = storage.back().get();
            used.insert(old[i]);
        }
        for (int i = 0; i < n; ++i) {
            old[i]->next = old[i + 1];
            old[i]->random = targets[i] < 0 ? nullptr : old.at(targets[i]);
        }
        auto* result = Solution().copyRandomList(old[0]);
        for (int i = 0; i < n; ++i) {
            t.require(result && used.insert(result).second,
                      label + " new address " + show(i));
            fresh[i] = result;
            storage.emplace_back(result);
            result = result->next;
        }
        t.require(result == nullptr, label + " end");
        for (int i = 0; i < n; ++i) {
            int to = targets[i] < 0 ? n : targets[i];
            t.require(old[i]->next == old[i + 1] && old[i]->random == old[to] &&
                          old[i]->val == values[i],
                      label + " unchanged " + show(i));
            t.require(fresh[i]->random == fresh[to] && fresh[i]->val == values[i],
                      label + " copy " + show(i));
        }
    };
    check({6, 6, 4}, {2, 0, 2});
    check({-10000, 10000}, {1, -1});
    check({}, {});
    check({5}, {-1});
    check({5}, {0});
    check({1, 2}, {1, 0});
    check(std::vector<int>(1000, 10000), std::vector<int>(1000, 999));
    for (int trial = 0; trial < 270; ++trial) {
        int n = t.number(0, 37);
        auto a = t.numbers(n, -4, 4);
        auto to = t.numbers(n, -1, n - 1);
        check(a, to);
    }
    return t.finish();
}
