#include "../submit/76.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string text, std::string goal) {
        for (std::size_t width = goal.size(); width <= text.size(); ++width) {
            std::string result;
            for (std::size_t i = 0; i + width <= text.size(); ++i) {
                auto spare = text.substr(i, width);
                bool ok = true;
                for (char c : goal) {
                    auto index = spare.find(c);
                    if (index == std::string::npos) {
                        ok = false;
                        break;
                    }
                    spare.erase(index, 1);
                }
                if (ok) {
                    if (!result.empty()) return;
                    result = text.substr(i, width);
                }
            }
            if (!result.empty()) {
                t.eq(Solution().minWindow(text, goal), result, text + " " + goal);
                return;
            }
        }
        t.eq(Solution().minWindow(text, goal), std::string(), text + " " + goal);
    };
    check("ABAAC", "AAC");
    check("A", "A");
    check("a", "aa");
    check("abB", "AB");
    check("aXbb", "ab");
    check("ADOBECODEBANC", "ABC");
    check("AA", "AA");
    auto longText = std::string(99999, 'a') + "b";
    t.eq(Solution().minWindow(longText, "ab"), std::string("ab"), "long repeated");
    t.eq(Solution().minWindow(longText, longText), longText, "all needed");
    for (int trial = 0; trial < 550; ++trial) {
        auto a = t.word(t.number(1, 14), "aAbB");
        auto b = t.word(t.number(1, 5), "aAbB");
        check(a, b);
    }
    return t.finish();
}
