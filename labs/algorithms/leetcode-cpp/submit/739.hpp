#include <vector>

class Solution {
public:
    std::vector<int> dailyTemperatures(std::vector<int>& temperatures) {
        std::vector<int> answer(temperatures.size(), 0);
        std::vector<int> waiting;
        for (int today = 0; today < static_cast<int>(temperatures.size()); ++today) {
            while (!waiting.empty() && temperatures[waiting.back()] < temperatures[today]) {
                int day = waiting.back();
                waiting.pop_back();
                answer[day] = today - day;
            }
            waiting.push_back(today);
        }
        return answer;
    }
};
