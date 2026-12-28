#include "../submit/20.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& s, bool expected) {
        t.eq(Solution().isValid(s), expected, show(s));
    };
    check("([]){}", true);
    check("[", false);
    check("]", false);
    check("([)]", false);
    check("()()", true);
    check("(()", false);
    check(std::string(5000, '{') + std::string(5000, '}'), true);
    for (int trial = 0; trial < 700; ++trial) {
        const std::string input = t.word(t.number(1, 14), "()[]{}");
        std::string reduced = input;
        while (true) {
            const auto before = reduced.size();
            for (const std::string pair : {"()", "[]", "{}"}) {
                auto pos = reduced.find(pair);
                if (pos != std::string::npos) reduced.erase(pos, 2);
            }
            if (reduced.size() == before) break;
        }
        check(input, reduced.empty());
    }
    return t.finish();
}
