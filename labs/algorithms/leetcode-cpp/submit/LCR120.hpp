#include <vector>
#include <utility>

class Solution {
public:
    int findRepeatDocument(std::vector<int>& documents) {
        int n = static_cast<int>(documents.size());
        for (int index = 0; index < n; ++index) {
            while (documents[index] != index) {
                int id = documents[index];
                if (documents[id] == id) return id;
                std::swap(documents[index], documents[id]);
            }
        }
        return -1;
    }
};
