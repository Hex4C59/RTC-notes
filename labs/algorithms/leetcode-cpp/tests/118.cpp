#include "../submit/118.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    for (int count = 1; count <= 30; ++count) {
        auto result = Solution().generate(count);
        t.eq(static_cast<int>(result.size()), count, "row count");
        for (int row = 0; row < count; ++row) {
            std::vector<int> expected{1};
            long long value = 1;
            for (int col = 1; col <= row; ++col) {
                value = value * (row - col + 1) / col;
                expected.push_back(static_cast<int>(value));
            }
            t.eq(result[row], expected, "row=" + show(row) + " count=" + show(count));
        }
    }
    return t.finish();
}
