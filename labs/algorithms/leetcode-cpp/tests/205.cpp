#include "../submit/205.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string a, std::string b) {
        bool ok = true;
        for (std::size_t i = 0; i < a.size(); ++i)
            for (std::size_t j = 0; j < i; ++j)
                if ((a[i] == a[j]) != (b[i] == b[j])) ok = false;
        t.eq(Solution().isIsomorphic(a, b), ok, show(a) + " " + show(b));
    };
    check("egg", "add");
    check("a", "$");
    check("ab", "cc");
    check("aa", "bc");
    check("abca", "1.#1");
    check(std::string("\0A\0", 3), std::string(" X ", 3));
    t.require(Solution().isIsomorphic(std::string(50000, ' '), std::string(50000, '!')),
              "long repeated");
    for (int i = 0; i < 450; ++i) {
        int size = t.number(1, 30);
        auto a = t.word(size, "aAb !");
        auto b = t.word(size, "00123");
        check(a, b);
        check(a, a);
    }
    return t.finish();
}
