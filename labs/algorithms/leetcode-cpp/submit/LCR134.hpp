#include <cmath>
#include <limits>

class Solution {
public:
    double myPow(double x, int n) {
        long long exponent = n;
        if (exponent < 0) {
            x = 1.0 / x;
            exponent = -exponent;
        }
        double result = 1.0;
        while (exponent > 0) {
            if (exponent & 1LL) result *= x;
            x *= x;
            exponent >>= 1;
        }
        return result;
    }
};
