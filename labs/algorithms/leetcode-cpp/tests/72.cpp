#include "../submit/72.hpp"
#include "../common/check.hpp"
#include <queue>
#include <map>
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& a, const std::string& b, int expected) {
        t.eq(Solution().minDistance(a, b), expected, show(a) + " to " + show(b));
    };
    check("cat", "cut", 1);
    check("", "", 0);
    check("abc", "", 3);
    check("", "ab", 2);
    check("ab", "a", 1);
    check("a", "ab", 1);
    check("ab", "ba", 2);
    check("aa", "aa", 0);
    check("abc", "b", 2);
    check("horse", "ros", 3);
    check(std::string(500, 'a'), std::string(500, 'b'), 500);
    for (int trial = 0; trial < 205; ++trial) {
        auto start = t.word(t.number(0, 4), "ab");
        auto goal = t.word(t.number(0, 4), "ab");
        // One edge is one edit of the whole word. An optimal script can delete
        // unused letters before inserting new ones, never exceeding the larger length.
        std::queue<std::string> todo;
        std::map<std::string, int> depth;
        todo.push(start);
        depth[start] = 0;
        while (!todo.empty() && !depth.count(goal)) {
            auto word = todo.front();
            todo.pop();
            auto visit = [&](const std::string& next) {
                if (depth.emplace(next, depth.at(word) + 1).second) todo.push(next);
            };
            for (std::size_t i = 0; i <= word.size(); ++i) {
                if (i < word.size()) visit(word.substr(0, i) + word.substr(i + 1));
                for (char ch : std::string("ab")) {
                    if (i < word.size()) visit(word.substr(0, i) + ch + word.substr(i + 1));
                    if (word.size() < std::max(start.size(), goal.size()))
                        visit(word.substr(0, i) + ch + word.substr(i));
                }
            }
        }
        check(start, goal, depth.at(goal));
    }
    return t.finish();
}
