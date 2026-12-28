class Solution {
public:
    int fib(int n) {
        constexpr int modulus = 1000000007;
        if (n < 2) return n;
        int older = 0;
        int previous = 1;
        for (int index = 2; index <= n; ++index) {
            int current = (older + previous) % modulus;
            older = previous;
            previous = current;
        }
        return previous;
    }
};
