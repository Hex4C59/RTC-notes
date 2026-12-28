#include "../submit/71.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](std::string path, std::string expected) {
        t.eq(Solution().simplifyPath(path), expected, show(path));
    };
    check("/a//b/.././c/", "/a/c");
    check("/", "/");
    check("/../../z", "/z");
    check("/.../.a//", "/.../.a");
    check(std::string(3000, '/'), "/");
    check("/" + std::string(2999, 'z'), "/" + std::string(2999, 'z'));
    std::vector<std::string> tokens{"", "..", ".", "a", "b", "...", "g.h", "123_4", ".."};
    for (int trial = 0; trial < 360; ++trial) {
        std::string path, expected;
        int count = t.number(1, 40);
        for (int i = 0; i < count; ++i) {
            auto component = tokens[t.number(0, static_cast<int>(tokens.size()) - 1)];
            path += "/" + component;
            if (component == "..") {
                if (!expected.empty()) expected.erase(expected.rfind('/'));
            } else if (component != "" && component != ".")
                expected += "/" + component;
        }
        check(path, expected.empty() ? "/" : expected);
    }
    return t.finish();
}
