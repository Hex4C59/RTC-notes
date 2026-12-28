class Solution {
public:
    int trainWays(int num) {
        constexpr int modulus = 1000000007;
        if (num == 0) return 1;
        int twoBack = 1;
        int oneBack = 1;
        for (int position = 2; position <= num; ++position) {
            int current = (twoBack + oneBack) % modulus;
            twoBack = oneBack;
            oneBack = current;
        }
        return oneBack;
    }
};
