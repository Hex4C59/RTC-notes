class Solution {
public:
    int cuttingBamboo(int bamboo_len) {
        if (bamboo_len <= 3) return bamboo_len - 1;
        constexpr long long modulus = 1000000007;
        long long product = 1;
        int remaining = bamboo_len;
        while (remaining > 4) {
            product = product * 3 % modulus;
            remaining -= 3;
        }
        return static_cast<int>(product * remaining % modulus);
    }
};
