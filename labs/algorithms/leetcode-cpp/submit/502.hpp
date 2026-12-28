#include <algorithm>
#include <queue>
#include <utility>
#include <vector>

class Solution {
public:
    int findMaximizedCapital(int k, int w, std::vector<int>& profits,
                             std::vector<int>& capital) {
        std::vector<std::pair<int, int>> projects;
        int n = static_cast<int>(profits.size());
        for (int i = 0; i < n; ++i) {
            projects.emplace_back(capital[i], profits[i]);
        }
        std::sort(projects.begin(), projects.end());
        std::priority_queue<int> available;
        int next = 0;
        for (int round = 0; round < k; ++round) {
            while (next < n && projects[next].first <= w) {
                available.push(projects[next].second);
                ++next;
            }
            if (available.empty()) break;
            w += available.top();
            available.pop();
        }
        return w;
    }
};
