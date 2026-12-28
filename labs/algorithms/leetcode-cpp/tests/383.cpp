#include "../submit/383.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string need, std::string supply) {
        auto spare = supply;
        bool possible = true;
        for (char c : need) {
            auto position = spare.find(c);
            if (position == std::string::npos) {
                possible = false;
                break;
            }
            spare.erase(position, 1);
        }
        t.eq(Solution().canConstruct(need, supply), possible,
             show(need) + " " + show(supply));
    };
    check("aba", "abb");
    check("z", "z");
    check("a", "b");
    check("aa", "a");
    check("cab", "abc");
    t.eq(Solution().canConstruct(std::string(100000, 'a'), std::string(100000, 'a')), true,
         "full stock");
    for (int i = 0; i < 400; ++i) {
        auto need = t.word(t.number(1, 20), "abcde");
        auto store = t.word(t.number(1, 30), "abcde");
        check(need, store);
    }
    return t.finish();
}
