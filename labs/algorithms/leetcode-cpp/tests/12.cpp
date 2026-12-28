#include "../submit/12.hpp"
#include "../common/check.hpp"

int main(int argc, char** argv) {
    Checks t(argc, argv);

    const std::vector<std::string> ones{"",  "I",  "II",  "III",  "IV",
                                        "V", "VI", "VII", "VIII", "IX"};
    const std::vector<std::string> tens{"",  "X",  "XX",  "XXX",  "XL",
                                        "L", "LX", "LXX", "LXXX", "XC"};
    const std::vector<std::string> hundreds{"",  "C",  "CC",  "CCC",  "CD",
                                            "D", "DC", "DCC", "DCCC", "CM"};
    for (int value = 1; value <= 3999; ++value) {
        std::string symbol = std::string(value / 1000, 'M') + hundreds[value / 100 % 10] +
                             tens[value / 10 % 10] + ones[value % 10];

        t.eq(Solution().intToRoman(value), symbol, show(value));
    }
    return t.finish();
}
