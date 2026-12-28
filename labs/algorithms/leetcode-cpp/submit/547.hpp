#include <numeric>
#include <utility>
#include <vector>

class Solution {

    int findRoot(std::vector<int>& parent, int city) {
        while (city != parent[city]) {
            parent[city] = parent[parent[city]];
            city = parent[city];
        }
        return city;
    }

public:
    int findCircleNum(std::vector<std::vector<int>>& isConnected) {

        int n = static_cast<int>(isConnected.size());
        std::vector<int> parent(n);
        std::iota(parent.begin(), parent.end(), 0);
        std::vector<int> size(n, 1);
        int groups = n;
        for (int a = 0; a < n; ++a) {
            for (int b = a + 1; b < n; ++b) {
                if (isConnected[a][b] == 0) continue;
                int rootA = findRoot(parent, a);
                int rootB = findRoot(parent, b);
                if (rootA == rootB) continue;
                if (size[rootA] < size[rootB]) std::swap(rootA, rootB);
                parent[rootB] = rootA;
                size[rootA] += size[rootB];
                --groups;
            }
        }
        return groups;
    }
};
