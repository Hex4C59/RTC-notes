#include "../submit/66.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, const std::vector<int>& expected) {
        const auto label = show(values);
        t.eq(Solution().plusOne(values), expected, label);
    };

    check({1, 9, 9}, {2, 0, 0});
    check({0}, {1});
    check({9}, {1, 0});
    check({5, 8}, {5, 9});
    std::vector<int> many(100, 9), out(101, 0);
    out[0] = 1;
    check(many, out);
    auto split = [](int value) {
        std::vector<int> digits;
        for (char ch : std::to_string(value))
            digits.push_back(ch - '0');
        return digits;
    };
    for (int trial = 0; trial < 500; ++trial) {
        int n = t.number(1, 999999999);
        check(split(n), split(n + 1));
    }
    return t.finish();
}
