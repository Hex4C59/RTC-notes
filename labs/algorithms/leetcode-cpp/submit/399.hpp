#include <queue>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

class Solution {
public:
    std::vector<double> calcEquation(std::vector<std::vector<std::string>>& equations,
                                     std::vector<double>& values,
                                     std::vector<std::vector<std::string>>& queries) {
        using Edge = std::pair<std::string, double>;
        std::unordered_map<std::string, std::vector<Edge>> graph;
        for (std::size_t i = 0; i < equations.size(); ++i) {
            const auto& a = equations[i][0];
            const auto& b = equations[i][1];
            graph[a].emplace_back(b, values[i]);
            graph[b].emplace_back(a, 1.0 / values[i]);
        }
        std::vector<double> answers;
        for (const auto& query : queries) {
            const auto& start = query[0];
            const auto& goal = query[1];
            if (graph.count(start) == 0 || graph.count(goal) == 0) {
                answers.push_back(-1.0);
                continue;
            }
            std::queue<std::string> pending;
            std::unordered_map<std::string, double> ratio;
            pending.push(start);
            ratio[start] = 1.0;
            while (!pending.empty() && ratio.count(goal) == 0) {
                auto current = pending.front();
                pending.pop();
                for (const auto& [next, weight] : graph.at(current)) {
                    if (ratio.count(next) != 0) continue;
                    ratio[next] = ratio.at(current) * weight;
                    pending.push(next);
                }
            }
            if (ratio.count(goal) != 0)
                answers.push_back(ratio.at(goal));
            else
                answers.push_back(-1.0);
        }
        return answers;
    }
};
