#include <vector>

class Solution {
public:
    std::vector<int> corpFlightBookings(std::vector<std::vector<int>>& bookings, int n) {
        std::vector<int> change(n + 1, 0);
        for (const auto& booking : bookings) {
            int first = booking[0];
            int last = booking[1];
            int seats = booking[2];
            change[first - 1] += seats;
            change[last] -= seats;
        }
        std::vector<int> answer(n);
        int active = 0;
        for (int index = 0; index < n; ++index) {
            active += change[index];
            answer[index] = active;
        }
        return answer;
    }
};
