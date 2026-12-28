class Solution {
public:
    int guessNumber(int n) {
        int low = 1;
        int high = n;
        while (low <= high) {
            int middle = low + (high - low) / 2;
            int reply = guess(middle);
            if (reply == 0) return middle;
            if (reply < 0)
                high = middle - 1;
            else
                low = middle + 1;
        }
        return -1;
    }
};
