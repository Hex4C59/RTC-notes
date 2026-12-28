#include "../common/list.hpp"
#include "../submit/LCR140.hpp"
#include "../common/check.hpp"
#include "../common/chains.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    auto check = [&](const std::vector<int>& values, int cnt) {
        Chain input(values);
        auto label = show(values) + " cnt=" + show(cnt);
        t.require(Solution().trainingPlan(input.head(), cnt) ==
                      input.nodes[values.size() - cnt],
                  label + " address");
        expectNodes(t, input.head(), input.nodes, values, label);
    };
    check({3, 5, 7, 2}, 2);
    check({0}, 1);
    check({4, 4, 4}, 1);
    check({4, 4, 4}, 3);
    for (int size = 1; size <= 100; ++size) {
        auto values = t.numbers(size, 0, 100);
        for (int cnt = 1; cnt <= size; ++cnt)
            check(values, cnt);
    }
    return t.finish();
}
