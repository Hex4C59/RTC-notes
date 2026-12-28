#include "../submit/LCR122.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::string& path, const std::string& expected) {
        t.eq(Solution().pathEncryption(path), expected, show(path));
    };
    check("cv.cam.left", "cv cam left");
    check("", "");
    check("mic", "mic");
    check("a..b", "a  b");
    check(".", " ");
    check(".x.", " x ");
    check(std::string(10000, '.'), std::string(10000, ' '));
    for (int trial = 0; trial < 370; ++trial) {
        auto path = t.word(t.number(0, 100), "abc09._ .");
        auto expected = path;
        std::replace(expected.begin(), expected.end(), '.', ' ');
        check(path, expected);
    }
    return t.finish();
}
