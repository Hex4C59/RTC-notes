class Solution {
public:
    int mySqrt(int x) {

        long long left = 0;
        long long right = static_cast<long long>(x) + 1;
        while (left + 1 < right) {
            long long mid = left + (right - left) / 2;
            if (mid * mid <= x)
                left = mid;
            else
                right = mid;
        }
        return static_cast<int>(left);
    }
};
