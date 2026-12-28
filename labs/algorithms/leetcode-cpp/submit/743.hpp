#include <algorithm>
#include <functional>
#include <queue>
#include <utility>
#include <vector>

class Solution {
public:
    int networkDelayTime(std::vector<std::vector<int>>& times, int n, int k) {
        using Arrival = std::pair<int, int>;
        std::vector<std::vector<std::pair<int, int>>> edges(n + 1);
        for (const auto& edge : times) {
            edges[edge[0]].push_back({edge[1], edge[2]});
        }
        const int infinity = 1000000;
        std::vector<int> earliest(n + 1, infinity);
        earliest[k] = 0;
        std::priority_queue<Arrival, std::vector<Arrival>, std::greater<Arrival>> pending;
        pending.push({0, k});
        while (!pending.empty()) {
            auto [time, node] = pending.top();
            pending.pop();
            if (time != earliest[node]) continue;
            for (const auto& [next, delay] : edges[node]) {
                int candidate = time + delay;
                if (candidate < earliest[next]) {
                    earliest[next] = candidate;
                    pending.push({candidate, next});
                }
            }
        }
        int finish = 0;
        for (int node = 1; node <= n; ++node) {
            if (earliest[node] == infinity) return -1;
            finish = std::max(finish, earliest[node]);
        }
        return finish;
    }
};
