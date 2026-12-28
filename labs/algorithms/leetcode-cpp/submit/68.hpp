#include <string>
#include <vector>

class Solution {
public:
    std::vector<std::string> fullJustify(std::vector<std::string>& words, int maxWidth) {

        std::vector<std::string> result;
        int n = static_cast<int>(words.size());
        int begin = 0;
        while (begin < n) {
            int end = begin;
            int letters = 0;
            while (end < n &&
                   letters + static_cast<int>(words[end].size()) + (end - begin) <=
                       maxWidth) {
                letters += static_cast<int>(words[end].size());
                ++end;
            }
            int gaps = end - begin - 1;
            int spaces = maxWidth - letters;
            bool alignLeft = end == n || gaps == 0;
            std::string line = words[begin];
            for (int gap = 0; gap < gaps; ++gap) {
                int width = 1;
                if (!alignLeft) {
                    width = spaces / gaps;
                    if (gap < spaces % gaps) ++width;
                }
                line.append(width, ' ');
                line += words[begin + gap + 1];
            }
            line.append(maxWidth - line.size(), ' ');
            result.push_back(line);
            begin = end;
        }
        return result;
    }
};
