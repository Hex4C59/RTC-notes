#include <vector>

class Solution {

    int sortAndCount(std::vector<int>& values, std::vector<int>& buffer, int first,
                     int last) {
        if (last - first < 2) return 0;
        int middle = first + (last - first) / 2;
        int pairs = sortAndCount(values, buffer, first, middle);
        pairs += sortAndCount(values, buffer, middle, last);
        int left = first, right = middle, write = first;
        while (left < middle && right < last) {
            if (values[left] <= values[right]) {
                buffer[write] = values[left];
                ++write;
                ++left;
            } else {
                buffer[write] = values[right];
                ++write;
                ++right;
                pairs += middle - left;
            }
        }
        while (left < middle) {
            buffer[write] = values[left];
            ++write;
            ++left;
        }
        while (right < last) {
            buffer[write] = values[right];
            ++write;
            ++right;
        }
        for (int i = first; i < last; ++i)
            values[i] = buffer[i];
        return pairs;
    }

public:
    int reversePairs(std::vector<int>& record) {

        std::vector<int> buffer(record.size());
        return sortAndCount(record, buffer, 0, static_cast<int>(record.size()));
    }
};
