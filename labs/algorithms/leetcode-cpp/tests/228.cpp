#include "../submit/228.hpp"
#include "../common/check.hpp"
#include <climits>
#include <set>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::vector<int> a, std::vector<std::string> expected) {
        t.eq(Solution().summaryRanges(a), expected, show(a));
    };
    check({-2, -1, 0, 3, 5, 6}, {"-2->0", "3", "5->6"});
    check({}, {});
    check({3}, {"3"});
    check({INT_MIN, INT_MAX}, {"-2147483648", "2147483647"});
    check({INT_MAX - 1, INT_MAX}, {"2147483646->2147483647"});
    for (int trial = 0; trial < 350; ++trial) {
        std::set<int> keys;
        for (int i = 0; i < 20; ++i)
            if (t.number(0, 1)) keys.insert(i - 10);
        std::vector<std::string> expected;
        for (int key : keys) {
            if (keys.count(key - 1)) continue;
            int end = key;
            while (keys.count(end + 1))
                ++end;
            auto word = std::to_string(key);
            if (key != end) word += "->" + std::to_string(end);
            expected.push_back(word);
        }
        check(std::vector<int>(keys.begin(), keys.end()), expected);
    }
    return t.finish();
}
