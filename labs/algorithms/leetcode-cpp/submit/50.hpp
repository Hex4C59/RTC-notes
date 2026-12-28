class Solution {
public:
    double myPow(double x, int n) {
        long long exponent = n;
        bool negative = x < 0 && n % 2 != 0;
        double factor = x < 0 ? -x : x;
        double offset = factor - 1.0;
        if (exponent < 0) {
            offset = -offset / factor;
            factor = 1.0 / factor;
            exponent = -exponent;
        }
        double result = 1.0;
        while (exponent > 0) {
            if (exponent % 2 == 1) result *= factor;
            exponent /= 2;
            if (exponent == 0) break;
            // Near one, keep the small offset: (1+d)^2 - 1 = d*(2+d).
            if (factor >= 0.5 && factor <= 1.5) {
                offset = offset * (2.0 + offset);
                factor = 1.0 + offset;
            } else {
                factor *= factor;
            }
        }
        return negative ? -result : result;
    }
};
