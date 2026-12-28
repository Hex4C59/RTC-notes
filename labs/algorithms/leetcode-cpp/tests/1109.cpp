#include "../submit/1109.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    using Records = std::vector<std::vector<int>>;
    auto check = [&](Records input, int n, const std::vector<int>& expected) {
        auto label = show(n) + " " + show(input);
        t.eq(Solution().corpFlightBookings(input, n), expected, label);
    };
    check({{1, 3, 4}, {2, 4, 2}, {3, 3, 5}}, 4, {4, 6, 11, 2});
    check({{1, 1, 7}}, 1, {7});
    check({{2, 2, 5}}, 3, {0, 5, 0});
    check({{1, 2, 1}, {2, 2, 3}}, 2, {1, 4});
    check({{1, 1, 2}, {2, 2, 9}}, 3, {2, 9, 0});
    check(Records(20000, {1, 20000, 10000}), 20000, std::vector<int>(20000, 200000000));
    for (int trial = 0; trial < 370; ++trial) {
        int n = t.number(1, 30), count = t.number(1, 35);
        Records input;
        std::vector<int> expected(n, 0);
        for (int i = 0; i < count; ++i) {
            int first = t.number(1, n), last = t.number(first, n),
                seats = t.number(1, 10000);
            input.push_back({first, last, seats});
            for (int id = first; id <= last; ++id)
                expected[id - 1] += seats;
        }
        check(input, n, expected);
    }
    return t.finish();
}
