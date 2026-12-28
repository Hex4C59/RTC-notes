#include "../submit/LCR173.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);
    auto check = [&](std::vector<int> values, int expected) {
        const auto label = show(values);
        t.eq(Solution().takeAttendance(values), expected, label);
    };

    check({0}, 1);
    check({1}, 0);
    check({0, 1, 3, 4, 5, 6}, 2);
    check({1, 2, 3}, 0);
    auto skip = [&](int length, int missing) {
        std::vector<int> records;
        for (int id = 0; id <= length; ++id)
            if (id != missing) records.push_back(id);
        check(records, missing);
    };
    for (int length = 1; length <= 100; ++length) {
        for (int missing = 0; missing <= length; ++missing)
            skip(length, missing);
    }
    skip(10000, 10000);
    skip(10000, 0);
    skip(10000, 5000);
    return t.finish();
}
