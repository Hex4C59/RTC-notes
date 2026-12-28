#include "count.hpp"

int remaining(int made, int sent) {
    if (made < 0 || sent < 0 || sent > made) return -1;
    return made - sent;
}
