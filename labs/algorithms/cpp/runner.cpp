#include <iostream>
#include <string>
#include <vector>
std::vector<int> solve(const std::string&, int, const std::vector<int>&);
int main() {
    std::string name;
    int k = 0, n = 0;
    while (std::cin >> name >> k >> n) {
        if (n < 0 || n > 100000) return 2;
        std::vector<int> a(n);
        for (int& x : a) if (!(std::cin >> x)) return 2;
        const auto result = solve(name, k, a);
        std::cout << result.size();
        for (int v : result) std::cout << ' ' << v;
        std::cout << '\n';
    }
}
