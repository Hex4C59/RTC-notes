#include "../submit/LCR189.hpp"
#include "../common/check.hpp"
#include <algorithm>

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](int target) {
        t.eq(Solution().mechanicalAccumulator(target), target * (target + 1) / 2,
             show(target));
    };
    for (int n = 1; n <= 10000; ++n)
        check(n);

    return t.finish();
}
