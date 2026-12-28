#include "../submit/LCR135.hpp"
#include "../common/check.hpp"
#include <limits>
#include <stdexcept>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    int bound = 1;
    for (int width = 1; width <= 6; ++width) {
        bound *= 10;
        auto values = Solution().countNumbers(width);
        t.eq(values.size(), static_cast<std::size_t>(bound - 1), "width=" + show(width));
        t.eq(values.front(), 1, "start");
        t.eq(values.back(), bound - 1, "end");
        bool consecutive = true;
        for (std::size_t i = 1; i < values.size(); ++i)
            if (values[i] != values[i - 1] + 1) consecutive = false;
        t.require(consecutive, "gaps at width " + show(width));
    }
    if (std::numeric_limits<int>::digits == 31) {
        bool caught = false;
        try {
            Solution().countNumbers(10);
        } catch (const std::overflow_error&) {
            caught = true;
        }
        t.require(caught, "local representability check for 32-bit int");
    }
    return t.finish();
}
