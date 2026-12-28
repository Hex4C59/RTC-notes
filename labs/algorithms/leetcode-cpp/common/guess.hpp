#include <stdexcept>

namespace local_game {
inline int upper = 1;
inline int chosen = 1;
inline int calls = 0;
inline void reset(int n, int pick) {
    if (pick < 1 || pick > n) throw std::invalid_argument("pick outside game");
    upper = n;
    chosen = pick;
    calls = 0;
}
}

inline int guess(int num) {
    if (num < 1 || num > local_game::upper) throw std::out_of_range("guess outside game");
    if (++local_game::calls > 64) throw std::runtime_error("too many guesses");
    if (num > local_game::chosen) return -1;
    if (num < local_game::chosen) return 1;
    return 0;
}
