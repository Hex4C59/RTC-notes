#include <queue>
#include <vector>

class Solution {
public:
    bool canFinish(int numCourses, std::vector<std::vector<int>>& prerequisites) {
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
        int completed = 0;
        while (!ready.empty()) {
            int current = ready.front();
            ready.pop();
            ++completed;
            for (int next : following[current]) {
                --needed[next];
                if (needed[next] == 0) ready.push(next);
            }
        }
        return completed == numCourses;
    }
};
