#include <deque>
#include <vector>

class Solution {
public:
    std::vector<int> maxAltitude(std::vector<int>& heights, int limit) {
        std::deque<int> peaks;
        std::vector<int> maxima;
        for (int right = 0; right < static_cast<int>(heights.size()); ++right) {
            if (right >= limit) {
                int leaving = heights[right - limit];
                if (peaks.front() == leaving) peaks.pop_front();
            }
            int height = heights[right];
            while (!peaks.empty() && peaks.back() < height)
                peaks.pop_back();
            peaks.push_back(height);
            if (right + 1 >= limit) maxima.push_back(peaks.front());
        }
        return maxima;
    }
};
