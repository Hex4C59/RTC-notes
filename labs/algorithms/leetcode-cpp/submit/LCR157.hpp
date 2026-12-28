#include <map>
#include <string>
#include <vector>

class Solution {

    void arrange(std::map<char, int>& counts, int left, std::string& order,
                 std::vector<std::string>& answers) {
        if (left == 0) {
            answers.push_back(order);
            return;
        }
        for (auto& [symbol, remaining] : counts) {
            if (remaining == 0) continue;
            --remaining;
            order.push_back(symbol);
            arrange(counts, left - 1, order, answers);
            order.pop_back();
            ++remaining;
        }
    }

public:
    std::vector<std::string> goodsOrder(std::string goods) {

        std::map<char, int> counts;
        for (char symbol : goods)
            ++counts[symbol];
        std::vector<std::string> answers;
        std::string order;
        arrange(counts, static_cast<int>(goods.size()), order, answers);
        return answers;
    }
};
