#include "../submit/399.hpp"
#include <iostream>

int main() {

    std::vector<std::vector<std::string>> equations{{"m", "n"}, {"n", "p"}};
    std::vector<double> values{4, 2};
    std::vector<std::vector<std::string>> queries{
        {"m", "p"}, {"p", "m"}, {"p", "p"}, {"x", "x"}};
    for (double value : Solution().calcEquation(equations, values, queries))
        std::cout << value << '\n';
}
