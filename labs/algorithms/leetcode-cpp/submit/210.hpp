#include <queue>
#include <vector>

class Solution {
public:
    std::vector<int> findOrder(int numCourses,
                               std::vector<std::vector<int>>& prerequisites) {
        std::vector<std::vector<int>> following(numCourses);
        std::vector<int> needed(numCourses, 0);
        for (const auto& pair : prerequisites) {
            int course = pair[0];
            int first = pair[1];
            following[first].push_back(course);
            ++needed[course];
        }
        std::queue<int> ready;
        for (int i = 0; i < numCourses; ++i) {
            if (needed[i] == 0) ready.push(i);
        }
        std::vector<int> order;
        while (!ready.empty()) {
            int current = ready.front();
            ready.pop();
            order.push_back(current);
            for (int next : following[current]) {
                --needed[next];
                if (needed[next] == 0) ready.push(next);
            }
        }
        if (static_cast<int>(order.size()) != numCourses) return {};
        return order;
    }
};
